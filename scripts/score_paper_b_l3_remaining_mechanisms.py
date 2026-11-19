"""Read native databases and score the T07–T09 single-mechanism counterfactuals."""
import argparse
import csv
import sqlite3
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

from check_paper_b_baseline_t07 import frames
from evaluate_paper_b_l3_shared_service import sdk
from experiment_paper_b_bund_o3_transfer import gate, summarize
from package_paper_b_scene_bank import check_database
from paper_b_pilot import ROOT
from run_paper_b_bund_direction import load, sha
from run_paper_b_l3_shared_service import unchanged
from summarize_paper_b_bund_direction import command, restore_camera_rounding
from verify_paper_b_bund_service_archive import reconstruct
from verify_paper_b_observation_contract import verify


def audited_cell(branch, model, horizon):
    report = load(branch/"run_report.json")
    assert report["native_done"] and report["success"] and not report["issues"]
    assert report["observed_gate_violations"]==0 and load(branch/"process_report.json")["exit_code"]==0
    minimum = check_database(branch/"behavior.mmdb",1,report["final_second"])
    assert minimum==report["minimum_active"]>5000
    samples = frames(branch)
    cut = model["cutoff_s"]
    assert all(r["active"]+r["exited"]==model["initial_per_level"]*2 for r in samples)
    assert report["requests"] == [model["initial_per_level"]]*2
    for direction in ("up","down"):
        entries = sum(n for phase,ch,side,n in report["physical_entries"]
                      if phase=="control" and ch==model["study_channel"] and side==direction)
        permitted = branch.name in ("two_way",direction+"_only")
        assert bool(entries) == permitted
    data = reconstruct(branch,model,horizon)
    end = next(r for r in samples if r["second"]==cut+horizon)
    return dict(**data, minimum=minimum, pending=end["unfinished_first_trips"], exits=end["exited"],
                cut=cut, report=report, frames=samples, history_hash=sha(branch/"trajectories.csv"))


def receiving_waits(branch, cut, horizon):
    """Count archive-observed waiting on the opposite level after first transfer."""
    path = branch/"behavior.mmdb"
    stop = cut+horizon
    with sqlite3.connect(path.resolve().as_uri()+"?mode=ro", uri=True) as db:
        levels = {r[0] for r in db.execute("select ObjectID from ObjectDB where ObjectName in ('MainPlatform','LowerPromenade')")}
        origins = dict(db.execute("select AgentID,CurrentFloor from CurrentFloorStatesRTree where FirstFrame=0"))
        states = db.execute("select ActivityState,count(*) from ActivityStatesRTree "
                            "where FirstFrame<=1 and LastFrame>=1 group by ActivityState").fetchall()
        waiting = max(states,key=lambda r:r[1])[0]
        assert waiting==6 and set(origins.values())==levels
        intervals=defaultdict(list)
        for person,start,end in db.execute("select AgentID,FirstFrame,LastFrame from ActivityStatesRTree "
                                           "where ActivityState=? and LastFrame>? and FirstFrame<=?",(waiting,cut,stop)):
            intervals[person].append((int(start),int(end)))
        lengths=Counter()
        people=set()
        person_seconds=0
        for person,start,end,floor in db.execute("select AgentID,FirstFrame,LastFrame,CurrentFloor from CurrentFloorStatesRTree "
                                                  "where LastFrame>? and FirstFrame<=?",(cut,stop)):
            if floor not in levels or floor==origins[person]:
                continue
            for a,b in intervals.get(person,()):
                first=max(int(start),a,cut+1)
                last=min(int(end),b,stop)
                if first<=last:
                    people.add(person)
                    person_seconds+=last-first+1
                    if first==a and last==b:
                        lengths[b-a+1]+=1
    return dict(people=len(people),person_seconds=person_seconds,complete_durations=dict(sorted(lengths.items())))


def deferred_response(reference, alternative, model):
    """Independently identify the eligible requests and compare initial waiting end times."""
    action = alternative.name
    if action=="two_way":
        return dict(rerouted=0, archive_exact_delay=0, observed_shift_histogram={})
    side = 0 if action=="down_only" else 1
    visitors = load(alternative.parents[1]/"geometry/visitors.json")
    arch=[]
    for branch in (reference,alternative):
        with sqlite3.connect((branch/"behavior.mmdb").resolve().as_uri()+"?mode=ro", uri=True) as db:
            ids = [int(r[0]) for r in db.execute("select AgentID from CurrentFloorStatesRTree where FirstFrame=0 order by AgentID")]
            initial_wait = {int(a):int(t) for a,t in db.execute("select AgentID,min(LastFrame) from ActivityStatesRTree "
                                                                "where ActivityState=6 and FirstFrame<=1 group by AgentID")}
        arch.append((ids,initial_wait))
    assert arch[0][0]==arch[1][0] and len(arch[0][0])==len(visitors)
    warm = model["warmup_requests"]["duration_s"]*model["warmup_requests"]["per_level_per_s"]
    rate = model["world_first_rates_up_down"]["reference"][side]
    start = side*model["initial_per_level"]+warm
    count = rate*model["control_s"]
    ids = [arch[0][0][i] for i in range(start,start+count) if visitors[i][2][0]==model["study_channel"]]
    shift = Counter(arch[1][1][i]-arch[0][1][i] for i in ids)
    delay = load(ROOT/"config/paper_b_l3_blind_and_delivery.json")["response_delay_s"]
    return dict(rerouted=len(ids),archive_exact_delay=shift[delay],observed_shift_histogram=dict(sorted(shift.items())))


def compare_history(variant, alt, reference, out, seed):
    ref_raw = sha(reference/"reference/two_way/trajectories.csv")
    if variant != "blind":
        return dict(exact=True, intended=True, same_private_source=True, ref_public=ref_raw)
    dwell = load(ROOT/"config/paper_b_l3_dwell_action_cross.json")
    observations = ROOT/load(ROOT/dwell["histories"])["panel"]/"native/test"/seed/"reference/two_way"
    assert sha(observations/"trajectories.csv")==ref_raw
    paths = [observations/"observation_bundle.json", alt/"reference/two_way/observation_bundle.json"]
    assert all(verify(p)["passed"] for p in paths)
    first,second = (load(p) for p in paths)
    assert first["camera_configuration_sha256"]==second["camera_configuration_sha256"]
    assert first["static_scene_sha256"]==second["static_scene_sha256"]
    assert first["state_time"]==second["state_time"] and first["history_s"]==second["history_s"]
    spec = load(ROOT/"config/paper_b_bund_o3_transfer.json")
    a,b = (summarize(p,spec["block_s"],spec["blocks"]) for p in (first,second))
    approximate = [gate(a,b,spec),gate(b,a,spec)]
    exact = first==second
    info = dict(exact=exact, intended=True, same_private_source=False, ref_public=sha(paths[0]),
                alt_public=sha(paths[1]), available_records=[len(p["records"]) for p in (first,second)],
                original_gate_both_directions=all(x["accepted"] for x in approximate), residuals=approximate)
    unchanged(out/"public"/(seed+".json"),info)
    unchanged(out/"blind_footprints"/(seed+".json"),blind_positions(reference,alt,first["state_time"]))
    return info


def blind_positions(reference, alternate, cutoff):
    from run_paper_b_l3_blind_and_delivery import blind_mask

    moves = load(alternate/"moves.json")
    model = load(alternate/"effective_config.json")
    cameras = load(ROOT/model["camera_config"])["cameras"]
    values = []
    for base in (reference,alternate):
        branch = base/"reference/two_way"
        with sqlite3.connect((branch/"behavior.mmdb").resolve().as_uri()+"?mode=ro",uri=True) as db:
            ids = [int(r[0]) for r in db.execute("select AgentID from CurrentFloorStatesRTree where FirstFrame=0 order by AgentID")]
        altered = {ids[m["index"]] for m in moves}
        with (branch/"trajectories.csv").open(newline="") as stream:
            tracked = [(int(r["agent_id"]),int(r["time_s"]),[float(r[k]) for k in ("x_m","y_m","z_m")])
                       for r in csv.DictReader(stream) if int(r["agent_id"]) in altered]
        assert {r[0] for r in tracked}==altered
        points = np.array([r[2] for r in tracked])
        coverage = blind_mask(cameras,points)
        values.append(dict(total_samples=len(tracked),invisible=int(coverage.sum()),
                           at_cut={person:position for person,t,position in tracked if t==cutoff}))
    first,second = values
    prev,after = [v.pop("at_cut") for v in values]
    assert set(prev)==set(after) and len(prev)==len(moves)
    separations = [float(np.linalg.norm(np.array(prev[k])-after[k])) for k in prev]
    assert min(separations)>0
    return dict(visitors=len(prev),cutoff_displacement_m=[min(separations),max(separations)],
                original=first,relocated=second)


def score_event(variant, source, out, seed, baseline, horizon, switch, band):
    reference = source/"native"/seed/"ready"
    alt = out/"native"/seed if variant=="demand" else out/"native"/variant/seed
    old = load(reference/"effective_config.json")
    model = load(alt/"effective_config.json")
    assert old.pop("remaining_dwell_at_cutoff_s")=={"reference":0}
    if variant=="demand":
        assert {k for k in model if old[k]!=model[k]}=={"world_first_rates_up_down"}
    else:
        assert old==model
    actions = model["controls"]
    manifest = load(alt/"manifest.json")
    assert all(sha(ROOT/name)==digest for name,digest in manifest["input_hashes"].items())
    assert (out/"seal.json").stat().st_mtime_ns <= (alt/"manifest.json").stat().st_mtime_ns
    paths = [alt/"reference"/a for a in actions]
    restore_camera_rounding(alt,paths,model)
    sdk("verify_paper_b_replays_sdk.py",alt,"PAPER_B_EXPERIMENT","reopen.log")
    replay = load(alt/"replay_sdk_verification.json")
    assert replay["success"] and len(replay["projects"])==3
    if variant=="blind":
        command(["G:/Blender/blender.exe","--background","--python-exit-code","1","--python",
                 ROOT/"scripts/paper_b_visibility_blender.py","--","--experiment",alt],alt/"visibility.log")
        visibility=load(alt/"visibility/report.json")
        assert visibility["status"]=="complete" and len({r["observation_sha256"] for r in visibility["branches"]})==1
    prereq = compare_history(variant,alt,reference,out,seed)
    rows=[]
    for path in paths:
        action = path.name
        ref = baseline[seed,action]
        previous = reference/"reference"/action
        reserve = load(previous/"run_report.json")
        cell = audited_cell(path,model,horizon)
        observed = cell["report"]
        assert ref["db_sha256"] == sha(previous/"behavior.mmdb")
        historical = frames(previous)
        sample = cell["frames"]
        cut = cell["cut"]
        if variant=="blind":
            assert observed["history_sha256"]!=reserve["history_sha256"]
            assert cell["history_hash"]!=sha(previous/"trajectories.csv")
        else:
            assert observed["history_sha256"]==reserve["history_sha256"]
            assert cell["history_hash"]==sha(previous/"trajectories.csv")==prereq["ref_public"]
            assert [r for r in sample if r["second"]<=cut]==[r for r in historical if r["second"]<=cut]
        request_lists = [[(r["up_requests"],r["down_requests"]) for r in v] for v in (historical,sample)]
        assert len(request_lists[0])==len(request_lists[1])
        assert request_lists[0][-1]==request_lists[1][-1]
        assert [sum(r) for r in request_lists[0]]==[sum(r) for r in request_lists[1]]
        assert (request_lists[0]!=request_lists[1])==(variant=="demand")
        if variant=="response":
            assert observed["deferred_requests"]==sum(observed["rerouted"])==sum(reserve["rerouted"])
            assert bool(observed["deferred_requests"])==(action!=actions[0])
            if action==actions[0]:
                assert sample==historical
            response=deferred_response(previous,path,model)
            assert response["rerouted"]==observed["deferred_requests"]
        else:
            response=None
        if variant=="receiving":
            assert observed["receiving_assigned"] == 2*model["request_block_s"]*sum(model["world_first_rates_up_down"]["reference"])
        waits = {key:receiving_waits(b,cut,horizon) for key,b in (("prior",previous),("alternate",path))} if variant=="receiving" else None
        rows.append(dict(variant=variant,seed=seed,action=action,minimum=cell["minimum"],pending=cell["pending"],
                         reissued=observed["deferred_requests"],receiving_assigned=observed.get("receiving_assigned",0),
                         prior_burden=ref["burden"],alt_burden=cell["burden"],alt_exits=cell["exits"],
                         alt_net=cell["burden"]+2*switch*(action!=actions[0]),prior_net=ref["net"],
                         prior_database=ref["db_sha256"],alternate_database=cell["db_sha256"],
                         exact_public=prereq["exact"],receiving_wait_observed=waits,response_wait_observed=response))
    base = rows[0]
    for row in rows:
        row["prior_effect"] = row["prior_net"]-base["prior_net"]
        row["alt_effect"] = row["alt_net"]-base["alt_net"]
        row["interaction"] = row["alt_effect"]-row["prior_effect"]
        row["sign_flip"] = row["prior_effect"]*row["alt_effect"]<0
        row["material_class_change"] = any(pred(row["prior_effect"])!=pred(row["alt_effect"])
                                           for pred in (lambda v:v>band, lambda v:v< -band))
        row["service_acceptable_before"] = row["prior_effect"] <= band
        row["service_acceptable_after"] = row["alt_effect"] <= band
    print(variant,seed,prereq["exact"],flush=True)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase",choices=["demand","mechanisms"])
    phase = parser.parse_args().phase
    from run_paper_b_l3_demand_action_cross import CONFIG as demand_config
    from run_paper_b_l3_blind_and_delivery import CONFIG as mechanism_config
    config = demand_config if phase=="demand" else mechanism_config
    spec=load(config)
    source,out=(ROOT/spec[k] for k in ("parent","output"))
    variants=["demand"] if phase=="demand" else ["blind","response","receiving"]
    registered=load(out/"seal.json")
    assert registered["config" if phase=="mechanisms" else "design"]==sha(config)
    keys=[(v,seed) for v in variants for seed in registered["models"]]
    signed=out/"verification.json"
    if signed.is_file():
        artifact=load(signed)
        if (artifact["code"]==sha(Path(__file__)) and artifact["design"]==sha(out/"seal.json")
                and artifact["native"]==3*len(keys)
                and all(sha(out/name)==digest for name,digest in artifact["files"].items())):
            print(f"Verified sealed {phase} results for {artifact['native']} native branches",flush=True)
            return
    dwell_config=load(ROOT/"config/paper_b_l3_dwell_action_cross.json")
    baseline={(r["seed"],r["action"]):r for r in load(source/"cells.json") if r["state"]=="ready"}
    with ThreadPoolExecutor(max_workers=2) as pool:
        tasks=[pool.submit(score_event,v,source,out,seed,baseline,dwell_config["horizon"],
                           dwell_config["switch_cost"],dwell_config["material"]) for v,seed in keys]
        cells=[row for t in tasks for row in t.result()]
    summary=[]
    for variant in variants:
        full=[r for r in cells if r["variant"]==variant]
        action=[r for r in full if r["action"]!="two_way" and r["exact_public"]]
        overall=[v for r in action for v in (r["prior_effect"],r["alt_effect"])]
        summary.append(dict(variant=variant,events=len({r["seed"] for r in full}),native_new=len(full),
                            minimum=min(r["minimum"] for r in full),exact_history_events=len({r["seed"] for r in action}),
                            comparable_actions=len(action),sign_flips=sum(r["sign_flip"] for r in action),
                            material_class_changes=sum(r["material_class_change"] for r in action),
                            changed_acceptable_sets=len({r["seed"] for r in action
                                                         if r["service_acceptable_before"]!=r["service_acceptable_after"]}),
                            service_effect_range=[min(overall),max(overall)] if overall else None,
                            interaction_range=[min(r["interaction"] for r in action),max(r["interaction"] for r in action)] if action else None))
    unchanged(out/"cells.json",cells)
    unchanged(out/"summary.json",summary)
    evidence = ["cells.json","summary.json"]
    if phase=="mechanisms":
        evidence.extend(f"{folder}/{seed}.json" for folder in ("public","blind_footprints") for seed in registered["models"])
    unchanged(out/"verification.json",dict(code=sha(Path(__file__)),design=sha(out/"seal.json"),
              files={name:sha(out/name) for name in evidence}, native=len(cells)))


if __name__=="__main__":
    main()
