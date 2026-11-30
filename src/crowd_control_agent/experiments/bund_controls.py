"""Paired operating windows and two adjacent physical gates in the Bund model."""
from copy import deepcopy
from concurrent.futures import ThreadPoolExecutor
import csv
from datetime import timedelta
from itertools import product
from types import SimpleNamespace
import sqlite3
import uuid
import xml.etree.ElementTree as ET

from crowd_control_agent.contracts import Branch, ExtendedInitialState, ObservationBundle
from crowd_control_agent.provenance import digest, exclusive, freeze, read, sha
from crowd_control_agent.simulation.bund import BundRunner
from crowd_control_agent.simulation.massmotion import INSTALL, run_native_job


def paired_gate_model(source, target, start, stop, *, restrict):
    """Add timed native directional operations for stair 6; preserve its geometry."""
    tree = ET.parse(source)
    objects = tree.find("Objects")
    stair = objects.find("Stair06")
    if stair.find("Attributes/AttrCEActorGateEnabled/Data").get("v") != "1":
        raise ValueError("The registered neighbouring stair has no gate")
    guid = stair.find("GlobalID").get("v")
    gate = ET.parse(INSTALL/"Examples/PlatformCapacityManagement.mm").find("Objects/GateAccessBegin")
    clock = next(el for el in ET.parse(INSTALL/"Examples/TransitHub.mm").iter("AttrEventTriggerRange")
                 if el.find("Data/TriggerStart/TimeReference/TimeType") is not None
                 and el.find("Data/TriggerStart/TimeReference/TimeType").get("v")=="TimeSimulationStart"
                 and el.find("Data/TimeRangeType").get("v")=="TriggerRangeBounded")
    next_id = 1 + max(int(el.find("ID").get("v")) for el in objects if el.find("ID") is not None)
    command,code=("CommandClose",1) if restrict else ("CommandOpen",0)
    for offset,(name,t,command,code) in enumerate([("SixRestrictUp",start,command,code),
                                                  ("SixRestoreUp",stop,"CommandOpen",0)]):
        event = deepcopy(gate)
        event.tag = name
        event.find("Name").set("v",name)
        event.find("GlobalID").set("v",str(uuid.uuid5(uuid.NAMESPACE_DNS,"research.bund.sim."+name)))
        event.find("ID").set("v",str(next_id+offset))
        attrs = event.find("Attributes")
        attrs.find("AttrGateEventGates/Data").set("v","["+guid+"]")
        # Gate histories in the 11.0.12 database assign AlphaToOmega to Stair06's Ball end.
        for key,label,number in [("Direction","DirectionAlphaToOmega",0),("Command",command,code)]:
            data = attrs.find("AttrGateEvent"+key+"/Data")
            data.find("EnumString").set("v",label)
            data.find("EnumValue").set("v",str(number))
        time_range = deepcopy(clock)
        data = time_range.find("Data")
        trigger = data.find("TriggerStart")
        trigger.find("TimeReference/TimeInSeconds").set("v",str(timedelta(seconds=t)).zfill(8))
        # Each change is issued once. Both edges of the bounded trigger have the same clock.
        data.remove(data.find("TriggerEnd"))
        finish = deepcopy(trigger)
        finish.tag = "TriggerEnd"
        data.append(finish)
        attrs.remove(attrs.find("AttrEventTriggerRange"))
        attrs.append(time_range)
        objects.append(event)
    target.parent.mkdir(parents=True,exist_ok=True)
    tree.write(target,encoding="utf-8",xml_declaration=True)


def neighbour_states(database):
    with sqlite3.connect(database.resolve().as_uri()+"?mode=ro",uri=True) as db:
        return {side:[tuple(map(int,row)) for row in db.execute(
            "select FirstFrame,LastFrame,GateState from "+side+"GateStatesRTree join ObjectDB using(ObjectID) "
            "where ObjectName='Stair06' order by FirstFrame")] for side in ("Ball","Box")}


def verify_neighbour(directory, cfg, split):
    start, duration, end = cfg.get("control_at_s",cfg["issue_s"]), cfg["control_s"], cfg["end_s"]
    for side, intervals in neighbour_states(directory/"waterfront.mmdb").items():
        states={t:code for first,last,code in intervals for t in range(first,min(last+1,end))}
        if any(states.get(t)!=(0 if split and side=="Ball" and start<=t<start+duration else 2) for t in range(end)):
            raise ValueError(f"Stair 6 {side} actual state differs from the scheduled operation")
    totals={"up":0,"down":0,"after_reopening":0}
    with (directory/"crossings.csv").open() as stream:
        for row in csv.DictReader(stream):
            if row["channel"]!="6":
                continue
            frame=int(row["second"])-1
            if start<=frame<start+duration:
                totals[row["side"]]+=1
            elif frame>=start+duration:
                totals["after_reopening"]+=1
    if split and totals["up"]:
        raise ValueError("Observed a prohibited upward entry into stair 6")
    return totals


def operate(root,storage,spec,world,action,order,phase):
    cfg=read(root/spec["base_model"])
    cfg.update(history_seed=spec["history_seed"],end_s=max(spec["horizons"]),
               meter_open_s=action["open_s"],control_s=action["duration_s"])
    split=action["gate6"]=="down_only"
    cfg["model"]=str(storage/("paired.mm" if split else "both.mm"))
    runner=BundRunner(SimpleNamespace(workspace=root,native_config=cfg))
    runner.worker=root/"src/crowd_control_agent/experiments/bund_event_worker.py"
    directory=storage/phase/world/action["id"]
    seal=directory/"checked.json"
    if seal.is_file():
        old=read(seal)
        if all(sha(directory/k)==v for k,v in old.items()):
            return read(directory/"outcome.json")
        raise ValueError("Changed sealed operating branch")
    b=Branch(world,action["gate7"],order)
    initial=ExtendedInitialState((),(),ObservationBundle(()))
    run=runner.run(b,initial,directory,None)
    rec=read(directory/"audit_receipt.json")
    j=dict(mode="panorama",config=cfg,layout=str(root/cfg["layout"]),horizons=spec["horizons"],
           audit=sha(directory/"audit_files.json"),**spec["camera"])
    panorama=run_native_job(directory,j,["panorama.csv"],root/"src/crowd_control_agent/experiments/bund_panorama_worker.py",
                            "BUND_PANORAMA_JOB")
    n=verify_neighbour(directory,cfg,split)
    windows={}
    with (directory/"archive_counts.csv").open() as stream:
        rows=list(csv.DictReader(stream))
    for end in spec["horizons"]:
        active=rows[cfg["issue_s"]:end]
        windows[str(end)]=dict(blocked=sum(int(r["blocked"]) for r in active),exit=int(active[-1]["exits"]),
              still_present=int(active[-1]["live"]),last_blocked=int(active[-1]["blocked"]),
              streak=panorama["windows"][str(end)],peak=max(int(r["peak_cell"]) for r in active))
    last=windows[str(max(spec["horizons"]))]
    if last["blocked"]!=run.blocked_person_s or last["exit"]!=run.completed_at_check or any(
        last["streak"][area]!=rec["longest"].get(area,0) for area in last["streak"]):
        raise ValueError("Cumulative service or local spatial exposure differs between the two readers")
    outcome=dict(world=world,action=action["id"],order=order,periods=windows,stair6=n,actual7=rec["study_entries_during_control"],
                 demand=run.demand_sha256,history=rec["history_sha256"],photos=sha(directory/"panorama.csv"),
                 database=run.database_sha256,births=rec["births"])
    freeze(directory/"outcome.json",outcome)
    freeze(seal,{f:sha(directory/f) for f in ("waterfront.mmdb","outcome.json","run_files.json","audit_files.json",
                                              "panorama_files.json","panorama.csv")})
    return outcome


def assess(spec, panel):
    arms=[a["id"] for a in spec["actions"]]
    changes={a:[] for a in arms}
    for w in spec["worlds"]:
        subset={r["action"]:r for r in panel if r["world"]==w}
        if set(subset)!=set(arms) or len({r["demand"] for r in subset.values()})!=1:
            raise ValueError("Unpaired boundary or missing intervention")
        for a,r in subset.items():
            for t,x in r["periods"].items():
                b=subset["usual"]["periods"][t]
                d=x["blocked"]-b["blocked"]
                g=x["exit"]-b["exit"]
                changes[a].append(dict(world=w,horizon=int(t),extra_blocked=d,extra_exits=g,
                    passed=d<=0 and g>=0 and max(x["streak"].values())<10))
    if len({r["history"] for r in panel})!=1 or len({r["photos"] for r in panel})!=1:
        raise ValueError("Physical history or released local and regional readings changed")
    alternatives=[a for a in arms[1:] if all(x["passed"] for x in changes[a])]
    chosen=min(alternatives,key=lambda a:max(x["extra_blocked"] for x in changes[a]),default="usual")
    return {"chosen":chosen,"alternatives":alternatives,"pairs":changes}


def command(args):
    root=args.workspace.resolve()
    if args.config or any(getattr(args,x) for x in ("initializer","assessment","policy","bank_dir")):
        raise ValueError("The registered operating panel fixes its models and comparators")
    spec=read(root/"config/experiments/protocols/bund_operations.json")
    storage=(args.out or root/"artifacts/unified").resolve()/spec["id"]
    if args.stage=="plan":
        return {"protocol":spec,"branches_per_phase":len(spec["worlds"])*len(spec["actions"]),"storage":str(storage)}
    if args.stage not in ("run","evaluate"):
        raise ValueError("Choose plan, run or evaluate for the operating panel")
    cfg=read(root/spec["base_model"])
    workers=args.workers or 2
    if workers<1:
        raise ValueError("Positive worker count required")
    with exclusive(storage):
        split,=[a for a in spec["actions"] if a["gate6"]=="down_only"]
        for name,restricted in [("paired.mm",True),("both.mm",False)]:
            if not (storage/name).exists():
                paired_gate_model(root/cfg["model"],storage/name,cfg["issue_s"],cfg["issue_s"]+split["duration_s"],
                                  restrict=restricted)
        sources=[root/"src/crowd_control_agent/experiments"/f for f in
                 ("bund_controls.py","bund_event_worker.py","bund_panorama_worker.py")]
        sources += [root/"src/crowd_control_agent"/f for f in ("simulation/bund.py","simulation/bund_native.py",
                    "simulation/bund_visits.py","analysis/bund_replay.py","analysis/bund_queue.py")]
        freeze(storage/"registration.json",dict(protocol=spec,models={n:sha(storage/n) for n in ("paired.mm","both.mm")},
            base=sha(root/cfg["model"]),
            native_config=cfg,layout=sha(root/cfg["layout"]),engine=sha(INSTALL/"MassMotionConsole.exe"),
            sources={f.relative_to(root).as_posix():sha(f) for f in sources}))
        phase="design" if args.stage=="run" else "evaluation"
        if phase=="design":
            order=spec["design_order"]
        else:
            if not (storage/"decision.json").is_file():
                raise ValueError("Seal the operating decision before accessing the held-out order")
            ref=read(args.reference)
            if digest(ref)!=spec["reference_order_digest"] or ref["order"]==spec["design_order"]:
                raise ValueError("Unexpected held-out order")
            freeze(storage/"reference_registration.json",dict(decision=sha(storage/"decision.json"),reference=ref))
            order=ref["order"]
        with ThreadPoolExecutor(workers) as pool:
            panel=list(pool.map(lambda wa:operate(root,storage,spec,*wa,order,phase),product(spec["worlds"],spec["actions"])))
        evaluated=assess(spec,panel)
        if phase=="design":
            freeze(storage/"decision.json",{"registration":sha(storage/"registration.json"),**evaluated,
                                            "databases":[r["database"] for r in panel],"rows":panel})
        else:
            seal=read(storage/"decision.json")
            freeze(storage/"scores.json",dict(decision=sha(storage/"decision.json"),applied=seal["chosen"],
                 consequences=evaluated["pairs"][seal["chosen"]],oracle=evaluated,rows=panel))
        return {"phase":phase,"storage":str(storage),"branches":len(panel)}
