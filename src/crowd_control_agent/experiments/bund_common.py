"""Screen fixed reopening and count-contingent directions on registered Bund worlds."""
import csv
import hashlib
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from pathlib import Path
from xml.etree import ElementTree as ET
import uuid

from crowd_control_agent.provenance import digest, exclusive, freeze, read, sha
from .bund_controls import neighbour_states, paired_gate_model, verify_neighbour
from .bund_lane_access import measure_branch
from .bund_window import paired_result


POLICIES = {"access": ["extend","trigger"], "repair": ["early"]}


def reopening_model(source, target, open_at, horizon):
    """Keep both entries shut until the registered opening. Leave other routes available."""
    paired_gate_model(source,target,open_at,horizon,restrict=False)
    tree = ET.parse(target)
    objects = tree.find("Objects")
    default = objects.find("Stair06/Attributes/AttrCEActorGateDefaultState/Data")
    default.find("EnumString").set("v","CommandClose")
    default.find("EnumValue").set("v","1")
    event = deepcopy(objects.find("SixRestrictUp"))
    name = "SixOpenOtherEnd"
    event.tag = name
    event.find("Name").set("v",name)
    event.find("GlobalID").set("v",str(uuid.uuid5(uuid.NAMESPACE_URL,"bund-repair/"+name)))
    event.find("ID").set("v",str(1+max(int(o.find("ID").get("v")) for o in objects if o.find("ID") is not None)))
    direction = event.find("Attributes/AttrGateEventDirection/Data")
    direction.find("EnumString").set("v","DirectionOmegaToAlpha")
    direction.find("EnumValue").set("v","1")
    objects.append(event)
    tree.write(target,encoding="utf-8",xml_declaration=True)


def verify_reopen(folder, open_at, end):
    for intervals in neighbour_states(folder/"waterfront.mmdb").values():
        states = {t:v for first,last,v in intervals for t in range(first,min(last+1,end))}
        if any(states.get(t)!=(0 if t<open_at else 2) for t in range(end)):
            raise ValueError("Stair06 native gate clock differs")
    with (folder/"crossings.csv").open(newline="") as fh:
        entries = [int(r["second"])-1 for r in csv.DictReader(fh) if r["channel"]=="6"]
    if not entries or min(entries)<open_at:
        raise ValueError("Expected actual entries exclusively after reopening")
    return {"open_s":open_at,"entries":len(entries),"first_entry_frame":min(entries)}


def packet(folder, review, sensor):
    times = [review-sensor["lag_s"]-i*sensor["period_s"] for i in reversed(range(sensor["samples"]))]
    with (folder/"archive_counts.csv").open(newline="") as fh:
        counts = {int(r["second"]):int(r[sensor["name"]]) for r in csv.DictReader(fh) if int(r["second"]) in times}
    values = [counts[t] for t in times]
    return dict(observed_s=times,available_s=[t+sensor["lag_s"] for t in times],counts=values,
                high=sum(values)>=len(values)*sensor["mean_minimum"])


def frame_prefix(folder, end):
    h = hashlib.sha256()
    with sqlite3.connect((folder/"waterfront.mmdb").resolve().as_uri()+"?mode=ro",uri=True) as db:
        frames = db.execute("select FrameNumber,FrameBlob from Frames where FrameNumber<? order by FrameNumber",(end,))
        count = 0
        for frame,blob in frames:
            if frame!=count:
                raise ValueError("Missing prefix frame")
            h.update(blob)
            count+=1
        if count!=end:
            raise ValueError("Truncated prefix")
    return h.hexdigest()


def prepare(root,out,spec,parent):
    inputs = [spec["parent"],spec["reference"],parent["base"],parent["sites"]]
    base = read(root/parent["base"])
    inputs += [base["model"],base["layout"]]
    package = "src/crowd_control_agent/"
    inputs += [package+n+".py" for n in (
        "experiments/bund_common","experiments/bund_lane_access","experiments/bund_controls","experiments/bund_window",
        "experiments/bund_event_worker","simulation/bund","simulation/bund_native","simulation/bund_visits",
        "analysis/bund_replay","analysis/bund_queue","evaluation/benchmark","orchestration/native_capacity")]
    design = dict(spec=spec,inputs={name:sha(root/name) for name in inputs},policies=POLICIES,
                  stop="first failure per policy/history/order; eight passes and some strict useful action to qualify")
    models=out/"models"
    path=out/"design.json"
    if not path.exists():
        models.mkdir(exist_ok=True)
        for tag,start,stop in [("usual",120,420),("short",120,210),("long",120,420),("late",230,420)]:
            paired_gate_model(root/base["model"],models/(tag+".mm"),start,stop,restrict=tag!="usual")
        for tag,t in [("early",spec["repair"]["clearance_s"]),("routine",spec["repair"]["routine_reopen_s"])]:
            reopening_model(root/base["model"],models/(tag+".mm"),t,600)
    design["models"] = {k:sha(models/(k+".mm")) for k in ("usual","short","long","late","early","routine")}
    freeze(path,design)


def branch(root,out,spec,parent,group,directory,history,order,state,tag):
    cfg=read(root/parent["base"])
    site=read(root/parent["sites"])["sites"]["bund_waterfront"]
    share,dwell,multiplier=state
    start=spec["trigger"]["review"] if tag=="late" else cfg["issue_s"]
    stop=spec["extend"]["review"] if tag=="short" else spec["extend"]["stop"]
    cfg.update(history_seed=history,simulation_threads=spec.get("simulation_threads",16),end_s=site["end_s"],south_od=site["south_od"],
               local_exits=site["north_exits"],activity_portals=site["activity_portals"],
               control_at_s=start,control_s=stop-start,shifted_lower_fractions=[share,1-share])
    if group=="access":
        cfg["arrival_probability"]=parent["load"]
        cfg["origins"]["lower"]=parent["new_lower_origin"]
    else:
        cfg.update(arrival_probability=spec["repair"]["arrival_probability"],arrivals_until_s=spec["repair"]["arrivals_until_s"])
    cfg["future_arrival_probability"]=cfg["arrival_probability"]*multiplier
    cfg["view_durations_s"]["long"]=[18,dwell]
    cfg["model"]=str(out/"models"/(tag+".mm"))
    control="up_only" if tag in ("short","long","late") else "two_way"
    folder=directory/tag
    # Reuse a prior development trajectory only for an identical effective job and model.
    if group=="access" and (history,order)==tuple(spec["development"]) and tag in ("usual","short","long"):
        bank="bund_access_90_20261130_v1" if tag=="short" else parent["id"]
        world=spec["worlds"].index(state)
        archive=out.parent/bank/"development/access/h11r0"/f"w{world:02}"/("two_way" if tag=="usual" else "split")
        if (archive/"measurement.json").exists():
            job=read(archive/"run_job.json")
            expected=dict(cfg,model=job["config"]["model"])
            if (expected!=job["config"] or job["seed"]!=order or job["control"]!=control or
                    sha(job["model"])!=sha(cfg["model"])):
                raise ValueError("Archived trajectory input differs")
            folder=archive
    if folder==directory/tag:
        row=measure_branch(root,cfg,site,folder,order,control)
        if group=="repair":
            open_at=spec["repair"]["clearance_s" if tag=="early" else "routine_reopen_s"]
            row["six_entries"]=verify_reopen(folder,open_at,cfg["end_s"])
        else:
            row["six_entries"]=verify_neighbour(folder,cfg,control=="up_only")
        freeze(folder/"measurement.json",row)
    else:
        for mode in ("run","audit"):
            if any(sha(folder/k)!=v for k,v in read(folder/(mode+"_files.json")).items()):
                raise ValueError("Changed reused native archive")
        row=read(folder/"measurement.json")
        audit=read(folder/"audit_receipt.json")
        if row["database"]!=sha(folder/"waterfront.mmdb") or row["physical_history"]!=audit["history_sha256"]:
            raise ValueError("Reused measurement does not match archive")
    return row,folder


def screen(root,out,spec,parent,group,directory,history,order,candidates):
    active=list(candidates)
    measured={k:[] for k in active}
    prefix=None
    for i,state in enumerate(spec["worlds"]):
        cache={}
        world=directory/f"w{i:02}"
        def get(tag):
            if tag not in cache:
                cache[tag]=branch(root,out,spec,parent,group,world,history,order,state,tag)
            return cache[tag]
        base,base_dir=get("routine" if group=="repair" else "usual")
        if prefix is not None and prefix!=base["physical_history"]:
            raise ValueError("Incompatible initial histories")
        prefix=base["physical_history"]
        for policy in active.copy():
            receipt={}
            tag="early"
            if group=="access":
                review=spec[policy]["review"]
                _,source=get("short" if policy=="extend" else "usual")
                signal=packet(source,review,spec["sensor"])
                if policy=="extend":
                    tag="long" if signal["high"] else "short"
                else:
                    tag="late" if signal["high"] else "usual"
                receipt=dict(review=review,signal=signal,signal_source=str(source))
            trial,folder=get(tag)
            if group=="access":
                prefix_hash=frame_prefix(folder,review)
                if prefix_hash!=frame_prefix(source,review):
                    raise ValueError("Selected continuation changed the native pre-review trajectory")
                receipt["review_prefix"]=prefix_hash
            result=paired_result(trial,base)
            measured[policy].append(dict(world=i,branch=tag,baseline_folder=str(base_dir),trial_folder=str(folder),
                                         base_peak=max(base["entrance_peaks"].values(),default=0),**receipt,**result))
            if not result["passes"]:
                active.remove(policy)
        freeze(world/"pairs.json",{p:v[-1] for p,v in measured.items() if v and v[-1]["world"]==i})
        if not active:
            break
    useful=[p for p in active if any(r["exits_change"]>0 or r["cost_change"]<0 or not r["baseline_spatial_pass"]
                                    for r in measured[p])]
    summary=dict(history=history,order=order,measured=measured,common=active,useful_common=useful)
    freeze(directory/"summary.json",summary)
    return useful


def command(args,spec):
    if args.stage not in ("plan","run","evaluate","report") or args.workers not in (None,1) or any(
            (args.config,args.policy,args.assessment,args.initializer,args.bank_dir)):
        raise ValueError("Use registered common-control protocol")
    root=args.workspace.resolve()
    out=(args.out or root/"artifacts/unified").resolve()/spec["id"]
    parent=read(root/spec["parent"])
    if args.stage=="report":
        return {str(f.relative_to(out)):read(f)["useful_common"] for f in out.glob("*/*/*/summary.json")}
    with exclusive(out/"registration"):
        prepare(root,out,spec,parent)
    if args.stage=="plan":
        return str(out/"design.json")
    jobs=[]
    for group,policies in POLICIES.items():
        dev=out/"development"/group/"h11r0"
        if args.stage=="run":
            jobs.append((group,dev,*spec["development"],policies))
        else:
            ref=read(root/spec["reference"])
            if read(args.reference)!=ref:
                raise ValueError("Unexpected independent schedule")
            active=read(dev/"summary.json")["useful_common"]
            if active:
                for i,(seed,first) in enumerate(ref["histories"],1):
                    for rep in range(ref["repeats"]):
                        jobs.append((group,out/"independent"/group/f"h{i:02}r{rep}",seed,first+rep,active))
    with exclusive(out/args.stage), ThreadPoolExecutor(1) as pool:
        pending=[pool.submit(screen,root,out,spec,parent,*job) for job in jobs]
        return {str(j[1]):f.result() for j,f in zip(jobs,pending)}
