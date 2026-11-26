"""Verified native responses for a multi-site Paper B comparison."""
import csv
from dataclasses import asdict
import sqlite3
import sys
from types import SimpleNamespace

from crowd_control_agent.analysis.series import longest
from crowd_control_agent.analysis.streets import score_archive
from crowd_control_agent.contracts import Branch, ExtendedInitialState, ObservationBundle
from crowd_control_agent.provenance import digest, freeze, read, sha
from .bund import BundRunner
from .massmotion import run_native_job
from .streets import run_stage


def rows(path):
    with path.open(newline="", encoding="utf8") as stream:
        return list(csv.DictReader(stream))


def camera_history(path, case, period):
    last = case["cut"] - case["lag"]
    samples = []
    for r in rows(path):
        t = int(r["second"])
        if 0 < t <= last and (last-t) % period == 0:
            samples.extend([t, t+case["lag"], sensor, int(r[sensor])] for sensor in case["visible"])
    if not samples or samples[-1][0] != last:
        raise ValueError("Incomplete public prefix")
    return samples


def station(root, case, cfg, branch, out, period, charge):
    from run_paper_b_station_receivers import audit
    s = root/"scripts"
    cfg = {**cfg, "history_seed": case["history_seed"], "native_seed":case["engine_seed"]}
    options = dict(folder=str(out), model=str(root/"models/anonymous_station/station.mm"), scripts=str(s),
                   config=cfg, unified=True, seed=branch.seed, west_probability=int(branch.scenario[4:])/100,
                   action=branch.control)
    worker = s/"paper_b_station_native_sdk.py"
    run_native_job(out, dict(options, mode="run"), ["station.mmdb","playback.mm","frames.csv","run_native.json"],
                   worker, "STATION_JOB", charge)
    with sqlite3.connect((out/"station.mmdb").as_uri()+"?mode=ro",uri=True) as con:
        intervals = [[int(a),int(b),int(c),int(n.startswith("East"))] for a,b,c,n in con.execute(
            "select F.AgentID,F.FirstFrame,F.LastFrame,O.ObjectName from CurrentFloorStatesRTree F "
            "join ObjectDB O on O.ObjectID=F.CurrentFloor where O.ObjectName in ('WestTicketHall','EastTicketHall')")]
    freeze(out/"camera_intervals.json", intervals)
    times = list(range(case["cut"]-case["lag"],0,-period))
    receipt = run_native_job(out, dict(options, mode="sensors", public_check_seconds=times),
                             ["sensors_native.json"], worker, "STATION_JOB")
    if receipt["different"]:
        raise ValueError("Stored station observations disagree with archived positions")
    v = audit(out,cfg,branch.control)
    return dict(cost=v["approach_person_s"], exit=v["completed"], peak=v["peak"]+v["stair_peak"],
                arrived=v["created"], final=v["final_completed"], demand=v["pulse_sha256"],
                database=v["db_sha256"], receipt_history=v["public_sha256"], deployment=v["decision"],
                crossings=v["lane_entries"]), out/"frames.csv"


def gorge(root, case, cfg, branch, out, period, charge):
    from score_paper_b_scenic_gorge import one
    s = root/"scripts"
    arrival, dwell = branch.scenario.split("_")
    options = dict(folder=str(out), model=str(root/"models/scenic_gorge/gorge.mm"), scripts=str(s), config=cfg,
                   seed=branch.seed, engine_seed=case["engine_seed"], history_seed=case["history_seed"],
                   arrival=arrival, dwell=dwell, control=branch.control, measure_return=True)
    worker = s/"paper_b_scenic_gorge_native_sdk.py"
    run_native_job(out,dict(options,mode="run"),["gorge.mmdb","playback.mm","frames.csv","visitors.csv","population.csv"],
                   worker, "GORGE_JOB", charge)
    rec = run_native_job(out,dict(options,mode="audit"),["archive_counts.csv","return_samples.csv"],worker,"GORGE_JOB")
    v = one(out,cfg,branch.control)
    cam = out/"archive_counts.csv"
    thresholds = [("plaza_gate",40),("west_mouth",40),("east_mouth",40)]
    trace = rows(cam)[case["cut"]:]
    approach = [longest(int(r[n])>=limit for r in trace) for n,limit in thresholds]
    foot = rec["return_route"]["foot_longest_ge_deck_plaza"]
    return dict(cost=-v["completed_at_300s"], exit=v["completed_at_300s"],
                streak=[v["longest_same_cell_ge_primary_s"],*foot,*approach],
                arrived=v["created"], final=v["completed_by_horizon"], demand=v["demand_sha256"],
                database=v["db_sha256"], receipt_history=v["public_sha256"], closes=v["gate_closures"],
                bridge_return=v["return_bridge_crossings"], ridge_return=v["complete_ridge_returns"]),out/"frames.csv"


def street(root, case, cfg, branch, out, period, charge):
    scene = case["scene"]
    cfg = dict(cfg, post_per_origin=case["attendance"])
    job = dict(seed=branch.seed, arrival=branch.scenario, control=branch.control,
               engine_seed=case["engine_seed"],history_seed=case["history_seed"])
    model = root/"models/festival_streets"/(scene+".mm")
    run_stage(root,model,cfg,scene,"run",out,before_launch=charge,**job)
    run_stage(root,model,cfg,scene,"audit",out,run_files_sha256=sha(out/"run_files.json"),**job)
    v=score_archive(out,cfg,(scene,branch.seed,branch.scenario,branch.control),allow_unfinished=True)
    streak = [v[k] for k in sorted(v) if k.endswith("_longest_same_cell_s")]
    if v["new_entries_later_while_closed"]:
        raise ValueError("A pedestrian crossed a closed door")
    return dict(cost=-v["completed_at_service_check"],exit=v["completed_at_service_check"],streak=streak,
                arrived=v["total_visitors"],final=v["successful_exits"],demand=v["demand_sha256"],
                database=v["database_sha256"],receipt_history=v["public_sha256"],
                trip_p90=[v["first_trip_p90_s"],v["second_trip_p90_s"]]),out/"archive_counts.csv"


def bund(root, case, cfg, branch, out, period, charge):
    cfg = dict(cfg,history_seed=case["history_seed"])
    if case["history_seed"]!=case["engine_seed"]:
        raise ValueError("Bund native engine uses the registered history seed")
    runner = BundRunner(SimpleNamespace(workspace=root,native_config=cfg))
    # Extract the causal sensor packet from the same raw archive as the other adapters.
    empty = ExtendedInitialState((),(),ObservationBundle(()))
    v = runner.run(branch,empty,out,charge)
    receipt=read(out/"audit_receipt.json")
    return dict(cost=v.blocked_person_s,exit=v.completed_at_check,streak=[v.longest_core_s,v.longest_origin_s,
                v.longest_receiving_s],arrived=receipt["births"],final=v.completed_at_check,demand=v.demand_sha256,
                database=v.database_sha256,receipt_history=receipt["history_sha256"],peak_cell=v.peak_cell_people,
                viewing=v.viewing_person_s,terminal=v.incomplete_at_check),out/"archive_counts.csv"


ADAPTERS = {"station":station, "gorge":gorge, "quays":street, "terraces":street, "bund_waterfront":bund}


def acquire(workspace, case, world, control, seed, directory, period, charge):
    branch=Branch(world,control,seed)
    # The retained station/gorge archive readers use the original SDK module names.
    legacy=str(workspace/"scripts")
    if legacy not in sys.path:
        sys.path.insert(0,legacy)
    data,path=ADAPTERS[case["scene"]](workspace,case,read(workspace/case["model"]),branch,directory,period,charge)
    packet=camera_history(path,case,period)
    freeze(directory/"public.json",packet)
    data.update(branch=asdict(branch),public=digest(packet))
    freeze(directory/"outcome.json",data)
    return data
