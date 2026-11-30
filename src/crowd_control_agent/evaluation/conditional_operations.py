"""Native commissioning of paired future repeats, the inspection clock and gate deployment."""
import csv
from contextlib import closing
import sqlite3

from crowd_control_agent.evaluation.benchmark import comparison
from crowd_control_agent.provenance import digest, freeze, read


def prefix(folder,site,stop):
    filename = "archive_counts.csv" if site=="bund_waterfront" else "frames.csv"
    with (folder/filename).open(newline="") as stream:
        return digest([row for row in csv.DictReader(stream) if int(row["second"])<=stop])


def gorge_gate(folder,at,restricted,fps,end):
    with closing(sqlite3.connect((folder/"gorge.mmdb").as_uri()+"?mode=ro",uri=True)) as db:
        states = []
        for side in ("Ball","Box"):
            series = dict()
            for first,last,state in db.execute("SELECT FirstFrame,LastFrame,GateState FROM "+side+
                    "GateStatesRTree JOIN ObjectDB USING(ObjectID) WHERE ObjectName='TimberBridge'"):
                series.update(dict.fromkeys(range(int(first),min(end*fps,int(last)+1)),int(state)))
            states.append(series)
    for frame in range(end*fps):
        actual = sorted(side.get(frame,-1) for side in states)
        if actual!=([0,2] if restricted and frame>=at*fps else [2,2]):
            raise ValueError(f"Timber bridge gate disagrees with scheduled clock at frame {frame}: {actual}")
    return {"verified_frames":end*fps,"starts_s":at if restricted else None}


def qualify(bank,site):
    h = next(i for i in range(1,1+bank.histories("development",site))
             if bank.task("development",site,i)["group"]==1)
    task = bank.task("development",site,h)
    state = task["states"][-1]
    base = bank.base["sites"][site]["controls"][0]
    action = {"station":"open_west","gorge":"loop_meter","bund_waterfront":"split"}[site]
    t = bank.templates[site]["cut"]
    delay = bank.design["delay_s"]
    results,rosters,past = [],[],[]
    for rep in (0,1):
        b,ref = bank.branch("development",site,h,state,base,rep)
        rosters.append(b["demand"])
        past.append(b["public"])
        for wait in ((0,delay) if rep==0 else (0,)):
            r,folder = bank.branch("development",site,h,state,action,rep,wait)
            compared = comparison(site,r,b)
            if prefix(folder,site,t+wait)!=prefix(ref,site,t+wait):
                raise ValueError(f"{site} action altered the pre-deployment trajectory")
            if wait and read(folder/"inspection.json")!=read(ref/"inspection.json"):
                raise ValueError("Delayed inspection was contaminated by control")
            if site=="station":
                d = r["deployment"]
                if not d or d["ordered_at"]!=t+wait or d["opens_at"]!=t+wait+8:
                    raise ValueError("Station deployment has the wrong clock")
                operation = d
                compared["passes"] &= read(folder/"capacity.json")["passes"]
            elif site=="gorge":
                cfg = read(folder/"run_job.json")["config"]
                operation = gorge_gate(folder,t+wait,True,cfg["fps"],cfg["duration_s"])
            else:
                operation = {"stair6":r["stair6"],"ramp7":r["ramp7"],"start_s":t+wait}
            results.append(dict(replicate=rep,wait_s=wait,usual=b["database"],alternative=r["database"],
                                prefix=prefix(ref,site,t+wait),operation=operation,comparison=compared))
    if len(set(rosters))!=2 or len(set(past))!=1:
        raise ValueError("Replicates failed to preserve the past or vary the future")
    record = dict(site=site,history=h,replicate_demand=rosters,public=past[0],checks=results)
    freeze(bank.store/"qualification"/(site+".json"),record)
    return record
