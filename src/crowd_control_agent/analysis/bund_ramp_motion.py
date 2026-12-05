"""Post-score inspection of occupancy and movement inside the three-piece Bund ramp."""
from collections import Counter
import csv
import json
import math
import os
from pathlib import Path
from statistics import median
import traceback


MID = "BC_Ramp07_2"


def terminal(folder, end=600):
    with (folder/"events.csv").open(newline="") as fh:
        alive=set()
        for row in csv.DictReader(fh):
            if int(row["second"])>end:
                break
            aid=int(row["id"])
            if row["event"]=="birth":
                alive.add(aid)
            elif row["event"]=="exit":
                alive.remove(aid)
    latest={aid:(frame,name) for aid,frame,name in json.loads((folder/"archive_states.json").read_bytes())["floors"]
            if frame<end and aid in alive}
    if set(latest)!=alive:
        raise ValueError("Missing terminal movement surface")
    counts=Counter(name for _,name in latest.values())
    return latest,dict(incomplete=len(alive),mid=counts[MID],
                       ramp=sum(n for name,n in counts.items() if name.startswith("BC_Ramp07")))


def probe(job):
    import massmotion_11_0 as mm
    folder=Path(job["branch"])
    start,end=job["start_frame"],job["end_frame_exclusive"]
    latest,count=terminal(folder,end)
    ids={aid for aid,(since,floor) in latest.items() if floor==MID and since<=start}
    db=mm.Database.open(str(folder/"waterfront.mmdb"))
    previous={}
    distance={aid:0. for aid in ids}
    for frame in range(start,end):
        positions={}
        for a in db.get_frame_data(frame):
            aid=a.get_agent_id()
            if aid in ids:
                p=a.get_position()
                positions[aid]=(p.get_x(),p.get_z())
        if positions.keys()!=ids:
            raise ValueError("Incomplete ramp cohort in native frame")
        for aid,xy in previous.items():
            x,z=positions[aid]
            distance[aid]+=math.hypot(x-xy[0],z-xy[1])
        previous=positions
    del db
    return dict(terminal=count,continuous_mid=len(ids),frame_count=end-start,intervals=end-start-1,
                under_one_m=sum(value<1 for value in distance.values()),
                median_horizontal_path_m=median(distance.values()) if ids else None)


def command(args,spec):
    from crowd_control_agent.orchestration.native_capacity import THREADS, queued_worker
    from crowd_control_agent.provenance import freeze,read,sha
    from crowd_control_agent.simulation.massmotion import run_native_job
    out=(args.out or args.workspace/"artifacts/unified").resolve()/spec["id"]
    release=read(out/"release.json")
    loads={}
    sample={}
    worst=None
    def inspect(folder,label):
        job=dict(mode="probe",branch=str(folder),start_frame=540,end_frame_exclusive=600,
                 database_sha256=sha(folder/"waterfront.mmdb"))
        dest=out/"ramp_diagnosis"/label
        with queued_worker(THREADS):
            run_native_job(dest,job,["movement.json"],Path(__file__),"BUND_RAMP_PROBE")
        return read(dest/"movement.json")
    for case,screen in release["screens"].items():
        if "early" not in screen:
            continue
        summary=read(out/case/"summary.json")
        pairs=[]
        for row in summary["measured"]["early"]:
            result={}
            for mode,key in (("routine","baseline_folder"),("early","trial_folder")):
                folder=Path(row[key])
                result[mode]=terminal(folder)[1]
                if case=="independent/repair/h01r0" and row["world"]==1:
                    sample[mode]=inspect(folder,mode)
            pairs.append(dict(world=row["world"],**result))
            if case.startswith("independent/") and (worst is None or result["early"]["mid"]>worst[0]):
                worst=(result["early"]["mid"],case,row)
        loads[case]=pairs
    worst_motion={}
    if worst is not None:
        _,case,row=worst
        worst_motion=dict(case=case,world=row["world"])
        for mode,key in (("routine","baseline_folder"),("early","trial_folder")):
            worst_motion[mode]=inspect(Path(row[key]),"worst_"+mode)
    final=dict(release_sha256=sha(out/"release.json"),terminal=loads,selected_motion=sample,
               max_early_terminal_motion=worst_motion)
    freeze(out/"ramp_diagnosis/results.json",final)
    return {"result":str(out/"ramp_diagnosis/results.json"),"selected_motion":sample}


if __name__=="__main__":
    path=Path(os.environ["BUND_RAMP_PROBE"])
    try:
        result=probe(json.loads(path.read_bytes()))
        (path.parent/"movement.json").write_text(json.dumps(result),"utf8")
        receipt={"success":True}
    except Exception:
        receipt={"success":False,"error":traceback.format_exc()}
    (path.parent/"probe_receipt.json").write_text(json.dumps(receipt),"utf8")
