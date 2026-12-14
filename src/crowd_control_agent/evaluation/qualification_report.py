"""Verify the finite native comparisons declared in the qualification protocol."""
from collections import Counter
from contextlib import closing
import sqlite3
from statistics import mean

from ..provenance import read,sha,write
from crowd_control_agent.csv_output import csv_rows


def every(values):
    values=list(values)
    if False in values: return False
    return None if None in values else True


def station_gate_check(record):
    for i,side in enumerate(("West","East")):
        for end in ("Ball","Box"):
            actual={t:round(v) for a,b,v in record["gate_states"][side+end] for t in range(round(a),round(b)+1)}
            active=set()
            changes=dict(record["switches"])
            for t in range(300):
                if t in changes: active=set(changes[t])
                if actual.get(t)!=(2 if i in active else 0):
                    raise ValueError("Actual reserve entrance does not match deployment")


def nonbinding_stairs(folder):
    """If a path already obeys both point quotas, an admission cap leaves that path feasible."""
    counts=Counter()
    with closing(sqlite3.connect((folder/"station.mmdb").as_uri()+"?mode=ro",uri=True)) as db:
        for side,frame in db.execute("""SELECT o.ObjectName,f.FirstFrame FROM CurrentFloorStatesRTree f
              JOIN ObjectDB o ON o.ObjectID=f.CurrentFloor WHERE o.ObjectName IN ('EastStair','WestStair')"""):
            t=int(frame)
            if 30<=t<150: counts[side,t]+=1
    return all(n<=((t-30+1)*130)//60-((t-30)*130)//60 for (_,t),n in counts.items())


def assess(states,actions,design,delta,epsilon):
    if design not in ("0","III") or not states or actions[0]!="u0" or len(actions)!=len(set(actions)):
        raise ValueError("Invalid finite comparison")
    if design=="III" and (len(states)<2 or len(actions)!=3):
        raise ValueError("A rank reversal requires two states and two alternatives")
    by_state=[]
    for i,samples in states.items():
        baseline=samples["u0"]
        if not baseline or len({r["order"] for r in baseline})!=len(baseline):
            raise ValueError("Missing or duplicate baseline order")
        means={}
        safe={}
        for a in actions:
            rows=samples[a]
            if len(rows)!=len(baseline) or [(r["order"],r["roster"]) for r in rows]!=[(r["order"],r["roster"]) for r in baseline]:
                raise ValueError("Unpaired scenario or missing replicate")
            means[a]=mean(r["cost"] for r in rows)
            safe[a]=every(every((r["redlines_clear"],r["service_ok"])) for r in rows)
        by_state.append(dict(index=i,means=means,delta={a:means[a]-means["u0"] for a in actions},safe=safe))
    if design=="0":
        conditions=[s["safe"]["u0"] for s in by_state]
        for a in actions[1:]:
            robust=every(s["safe"][a] for s in by_state)
            if robust is False or all(s["delta"][a]>=-delta for s in by_state): conditions.append(True)
            else: conditions.append(None if robust is None else False)
        passing=every(conditions)
        exact=every([s["safe"]["u0"] for s in by_state]+[
            True if s["safe"][a] is False or s["delta"][a]>=0 else (False if s["safe"][a] else None)
            for s in by_state for a in actions[1:]])
        return dict(passes=passing,exact_minimum=exact,states=by_state)
    a,b=actions[1:]
    diff=[s["means"][a]-s["means"][b] for s in by_state]
    clear=every(s["safe"][action] for s in by_state for action in (a,b))
    acceptable=every([clear,all(s["delta"][a]<=epsilon and s["delta"][b]<=epsilon for s in by_state)])
    crosses=min(diff)<0<max(diff)
    return dict(passes=every((acceptable,crosses)),both_clear=clear,both_acceptable=acceptable,
                crosses=crosses,pair=actions[1:],pair_cost_differences=diff,states=by_state)


def command(args,spec):
    if args.stage!="report" or any((args.config,args.reference,args.policy,args.initializer,args.assessment,args.bank_dir,args.workers)):
        raise ValueError("Use report with the finite qualification protocol")
    root=args.workspace.resolve()
    parent=(args.out or root/"artifacts/unified").resolve()
    details=[]
    summaries={}
    for c in spec["comparisons"]:
        tag=c["id"]
        site=c["task"].split("/")[1]
        base=parent/spec["stores"][site]/c["task"]/f"forecast_{c['scale']:g}"
        states={}
        for i in c["indices"]:
            data={}
            for a in c["actions"]:
                data[a]=[]
                for order in c["orders"]:
                    inherited=site=="station" and a=="u4" and c.get("use_nonbinding_stair_cap")
                    folder=base/f"w{i:02}"/str(order)/("u0" if inherited else a)
                    r=read(folder/"measurement.json")
                    if r["index"]!=i or r["order"]!=order or r["action"]!=("u0" if inherited else a) or r["task"]!=c["task"]:
                        raise ValueError("Mismatched measurement")
                    db={"gorge":"gorge","station":"station","bund_waterfront":"waterfront"}[site]+".mmdb"
                    if sha(folder/db)!=r["database_sha256"] or read(folder/"run_files.json")[db]!=r["database_sha256"]:
                        raise ValueError("Database hash differs")
                    if site=="station":
                        station_gate_check(r)
                        if inherited and not nonbinding_stairs(folder):
                            raise ValueError("Stair cap binds and needs a separate physical branch")
                    cost=r["queue_cost"] if site=="station" else r["cost"]
                    service_ok=(not r["uncleared_900"] if site=="gorge" else
                                (a=="u0" or r["completed"]>=.98*data["u0"][len(data[a])]["completed"])
                                if site=="station" else True)
                    redlines=r["all_redlines_clear"]
                    if site=="station" and not redlines and not r["physical_failure"]: redlines=None
                    row=dict(id=tag,site=site,task=c["task"],index=i,order=order,action=a,cost=cost,
                             redlines_clear=redlines,service_ok=service_ok,completed=r.get("completed",
                             r.get("completed_visits",r.get("completed_by_420"))),roster=r["roster_sha256"],
                             evidence="nonbinding_cap" if inherited else "native",database=r["database_sha256"])
                    data[a].append(row)
                    details.append(row)
            states[i]=data
        summaries[tag]=assess(states,c["actions"],c["design"],spec["delta"],spec["epsilon_loss"])
    out=root/"doc/record/assets"
    csv_rows(out/(spec["id"]+"_逐分支.csv"),details)
    write(out/(spec["id"]+"_判定.json"),summaries)
    return {k:v["passes"] for k,v in summaries.items()}
