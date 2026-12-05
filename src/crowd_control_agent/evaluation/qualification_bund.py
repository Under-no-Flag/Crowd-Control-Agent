"""Finite waterfront continuations anchored to a physically realized decision-time stock."""
from collections import defaultdict
from contextlib import closing
import csv
import json
import sqlite3
import xml.etree.ElementTree as ET
from types import SimpleNamespace
from zipfile import ZipFile

import numpy as np

from ..analysis.decision_exposure import FRAME, exposure, other_channels
from ..contracts import Branch
from ..experiments.bund_controls import neighbour_states, paired_gate_model
from ..experiments.scenario_cell import arrivals
from ..observations.scenario_flows import counts as flows
from ..orchestration.native_capacity import queued_worker,THREADS
from ..provenance import digest,exclusive,freeze,read,sha
from ..simulation.bund import BundRunner,archive_states
from ..simulation.bund_visits import visits
from ..simulation.comparison import camera_history
from ..simulation.massmotion import run_native_job


def anchored_visitors(prefix, cfg, packet, world, order):
    cut=packet["issue_s"]
    original=read(prefix/"run_job.json")
    before=visits(original["config"],original["world"],original["seed"])
    active={}
    with (prefix/"events.csv").open(newline="") as stream:
        for r in csv.DictReader(stream):
            if int(r["second"])>cut:
                continue
            key=int(r["visit"])
            if r["event"]=="view":
                active[key]=int(r["second"])
            elif r["event"]=="leave_view":
                del active[key]
    for i,start in active.items():
        age=cut-start
        u=before[i]["residual_u"]
        # Invert the existing SDK worker's discrete conditional-total-duration draw:
        # each ongoing visitor gets 1..upper seconds remaining, irrespective of past age.
        upper=world["remaining_dwell_upper_s"]
        rem=min(upper,1+int(u*upper))
        lo,hi=max(1,age+1),cfg["view_durations_s"]["long"][1]
        if not lo<=age+rem<=hi:
            raise ValueError("Residual duration lies outside worker support")
        before[i]["residual_u"]=(age+rem-lo+0.5)/(hi-lo+1)
    reservoir_cfg={**cfg,"future_arrival_probability":1.,"balanced_lower_fraction":.5}
    future=(row for row in visits(reservoir_cfg,"balanced_long",order) if row["at"]>=cut)
    roster=list(before)
    local_index=0
    for t,n in arrivals("bund_waterfront",packet,world,order):
        for _ in range(n):
            row=next(future)
            row["at"]=t
            if packet.get("network_change")=="bund_routine" and row["origin"]!="street":
                # Matched local transfer pressure immediately after the repair permission.
                # The same cumulative number and arrival times feed both directional worlds.
                share=world["lower_up_fraction"]
                lower=round((local_index+1)*share)>round(local_index*share)
                local_index+=1
                origin="Low" if lower else "High"
                opposite="High" if lower else "Low"
                spot=packet["repair_points"]["BC_Channel06"+origin]
                row.update(origin="lower" if lower else "upper",floor=spot["floor"],
                           xyz=[spot["position"][0]+(row["duration_u"]-.5)*2,spot["position"][1],
                                spot["position"][2]+(row["residual_u"]-.5)*2],
                           view=None,final="BC_Channel06"+opposite)
            roster.append(row)
    return roster


def snapshot(prefix, cfg, packet, layout):
    frame=packet["issue_s"]-1
    camera=layout["portals"]["BC_Channel07High"]["position"]
    with closing(sqlite3.connect((prefix/"waterfront.mmdb").as_uri()+"?mode=ro",uri=True)) as db:
        upper={int(r[0]) for r in db.execute("""SELECT f.AgentID FROM CurrentFloorStatesRTree f
            JOIN ObjectDB o ON f.CurrentFloor=o.ObjectID WHERE ? BETWEEN f.FirstFrame AND f.LastFrame
            AND o.ObjectName='MainPlatform'""",(frame,))}
        people=np.frombuffer(db.execute("SELECT FrameBlob FROM Frames WHERE FrameNumber=?",(frame,)).fetchone()[0],dtype=FRAME)
        blind=sum(int(p["id"]) in upper and (float(p["x"])-camera[0])**2+(float(p["z"])-camera[2])**2>cfg["sensor_radius_m"]**2 for p in people)
    return dict(upper_platform=len(upper),outside_upper_camera=blind)


def command(args,spec):
    if args.stage not in ("run","plan") or not args.config or any((args.reference,args.initializer,args.policy,args.assessment,args.bank_dir)) or args.workers not in (None,1):
        raise ValueError("Expected a finite Bund selection and one native worker")
    root=args.workspace.resolve()
    parent=(args.out or root/"artifacts/unified").resolve()
    s=read(args.config)
    if set(s)!={"task","indices","actions","orders","forecast_scale"} or not 0<s["forecast_scale"]<=2:
        raise ValueError("Invalid waterfront selection")
    task=s["task"]
    asset=root/(spec["archive_prefix"]+"公开场景.zip")
    if sha(asset)!=read(root/(spec["archive_prefix"]+"登记.json"))["public_sha256"]:
        raise ValueError("Changed public bank")
    with ZipFile(asset) as z:
        packet=json.loads(z.read(task+".json"))
    repair=packet.get("network_change")=="bund_routine"
    if packet["site"]!="bund_waterfront" or not (task.startswith(("test/","calibration/")) or repair):
        raise ValueError("Expected a registered waterfront history")
    prefix=parent/"paper_b_scenarios_20261203_v1/native"/packet["history_id"]
    registered=read(prefix/"prefix.json")
    if sha(prefix/"waterfront.mmdb")!=registered["receipt"]["database_sha256"] or registered["samples"]!=packet["observations"]["clean"]:
        raise ValueError("Changed parent history")
    cfg=read(prefix/"run_job.json")["config"]
    model=root/cfg["model"]
    normal=sha(model)
    layout=read(root/cfg["layout"])
    cut,end=packet["issue_s"],packet["evaluation_end_s"]
    stock=snapshot(prefix,cfg,packet,layout)
    packet={**packet,"forecast":{**packet["forecast"],"count":round(s["forecast_scale"]*packet["forecast"]["count"])}}
    actions={a["id"]:a for a in packet["actions"]}
    if repair:
        packet["repair_points"]=layout["portals"]
        actions={a:{"id":a} for a in ("u0","early","first_up","first_down")}
    if any(a not in actions for a in s["actions"]) or any(type(i)!=int or not 0<=i<96 for i in s["indices"]) or any(
            not 126040000<=v<=126041999 for v in s["orders"]):
        raise ValueError("Unknown finite candidate, measure or order")
    if args.stage=="plan":
        return dict(stock=stock,forecast=packet["forecast"],branches=len(s["actions"])*len(s["indices"])*len(s["orders"]))
    store=parent/spec["id"]/task
    results=[]
    with exclusive(store/"lock"),queued_worker(THREADS):
        for i in s["indices"]:
            world=packet["candidates"][i]
            for order in s["orders"]:
                for aid in s["actions"]:
                    a=actions[aid]
                    cfg.update(end_s=end,arrivals_until_s=280,simulation_threads=THREADS,
                               control_s=a.get("duration_s",end-cut),meter_cycle_s=a.get("cycle_s",12),
                               meter_open_s=a.get("open_s",6))
                    cfg["view_durations_s"]["long"]=[1,200]
                    branch=Branch("balanced_long",{"u0":"two_way","u1":"metered","u2":"metered","u3":"up_only",
                                                   "u4":"down_only","u5":"up_only","early":"two_way",
                                                   "first_up":"down_only","first_down":"up_only"}[aid],order)
                    runner=BundRunner(SimpleNamespace(native_config=cfg,workspace=root))
                    if repair:
                        models=parent/"paper_b_scenarios_20261203_v1/models"
                        tag={"u0":"bund_routine","early":"bund_early","first_down":"bund_early_directional",
                             "first_up":"bund_early"}[aid]
                        source=models/(tag+".mm")
                        if sha(source)!=read(models/"identity.json")[tag]: raise ValueError("Different registered repair model")
                        if aid=="first_up":
                            derived=store/"models"/"first_up.mm"
                            derived.parent.mkdir(parents=True,exist_ok=True)
                            tree=ET.parse(source)
                            trigger=tree.find("Objects/SixOpenOtherEnd/Attributes/AttrEventTriggerRange/Data")
                            for edge in ("TriggerStart","TriggerEnd"):
                                trigger.find(edge+"/TimeReference/TimeInSeconds").set("v","00:03:30")
                            if not derived.exists(): tree.write(derived,encoding="utf-8",xml_declaration=True)
                            source=derived
                        cfg.update(model=str(source),control_s=90)
                        runner.worker=root/"src/crowd_control_agent/experiments/bund_event_worker.py"
                    elif aid=="u5":
                        derived=store/"models"/"stair6.mm"
                        derived.parent.mkdir(parents=True,exist_ok=True)
                        if not derived.exists():
                            paired_gate_model(model,derived,cut,end,restrict=True)
                        runner.worker=root/"src/crowd_control_agent/experiments/bund_event_worker.py"
                        cfg["model"]=str(derived)
                    else:
                        cfg["model"]=str(model)
                    folder=store/f"forecast_{s['forecast_scale']:g}"/f"w{i:02}"/str(order)/aid
                    roster=anchored_visitors(prefix,cfg,packet,world,order)
                    freeze(folder/"basis.json",dict(parent=registered["receipt"]["database_sha256"],native_model=normal,
                           model=sha(cfg["model"]),worker=sha(runner.worker),release=sha(asset),initial_stock=stock,
                           seed=order,roster=digest(roster),residual_upper=world["remaining_dwell_upper_s"]))
                    for mode,products in runner.products.items():
                        if mode=="audit":
                            freeze(folder/"archive_states.json",archive_states(folder))
                        job={**runner.job(mode,branch,folder),"visitors":roster}
                        native=run_native_job(folder,job,products,runner.worker,"BUND_WATERFRONT_JOB")
                    case=dict(cut=cut,lag=2,visible=["lower_landing","upper_landing"])
                    clean=camera_history(folder/"archive_counts.csv",case,2)
                    if clean!=packet["observations"]["clean"] or flows(folder,"bund_waterfront",{r[0] for r in clean},2,2)!=packet["observations"]["directional_flow"]:
                        raise ValueError("Waterfront continuation changed the observed prefix")
                    if repair:
                        for side,intervals in neighbour_states(folder/"waterfront.mmdb").items():
                            gate={t:value for first,last,value in intervals for t in range(first,last+1)}
                            opening=(300 if aid=="u0" else 210 if (side,aid) in (("Ball","first_down"),("Box","first_up")) else cut)
                            if any(gate.get(t)!=(2 if t>=opening else 0) for t in range(end)):
                                raise ValueError("Repair gate opened outside its permission or directional window")
                    elif aid=="u5":
                        states=neighbour_states(folder/"waterfront.mmdb")
                        for side,intervals in states.items():
                            gate={t:value for first,last,value in intervals for t in range(first,last+1)}
                            if any(gate.get(t)!=(0 if side=="Ball" and t>=cut else 2) for t in range(end)):
                                raise ValueError("Unexpected actual stair 6 access")
                    details=exposure(folder,"bund_waterfront",read(folder/"run_files.json")["waterfront.mmdb"],{},
                                     {"slow_mps":.35}, {"bund_waterfront":[cut,end]},other_channels(layout))
                    peak=max((n for k,n in native["entrance_queue_peaks"].items() if k.split("_")[0] in ("5","6","7")), default=0)
                    streak=native["longest"].get("upper",0)
                    result=dict(task=task,index=i,action=aid,order=order,forecast=packet["forecast"]["count"],stock=stock,
                                residual_upper=world["remaining_dwell_upper_s"],queue_peak=peak,upper_grid_streak=streak,
                                all_redlines_clear=peak<=45 and streak<10,cost=details["queue_s"]+details["excess_s"]+60*details["terminal"],
                                completed_visits=details["completed_visits"],roster_sha256=digest(roster),
                                database_sha256=read(folder/"run_files.json")["waterfront.mmdb"])
                    freeze(folder/"measurement.json",result)
                    results.append(result)
    return results
