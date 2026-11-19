"""Verify partitioned occupancy and quantify redistribution without publishing hotspot coordinates."""
import argparse
from collections import Counter
from pathlib import Path
import sqlite3

from check_paper_b_baseline_t07 import frames
from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT,dump


def measure(branch,cut,horizon):
    start,stop=cut+1,cut+horizon
    changes=Counter()
    with sqlite3.connect((branch/"behavior.mmdb").resolve().as_uri()+"?mode=ro",uri=True) as db:
        objects={oid:name for oid,name in db.execute("select ObjectID,ObjectName from ObjectDB where ObjectName in ('MainPlatform','LowerPromenade')")}
        assert set(objects.values())=={"MainPlatform","LowerPromenade"}
        sql="select FirstFrame,LastFrame,CurrentFloor from CurrentFloorStatesRTree where LastFrame>=? and FirstFrame<=?"
        for first,last,floor in db.execute(sql,(start,stop)):
            area=objects.get(floor,"other")
            changes[max(start,int(first)),area]+=1
            changes[min(stop,int(last))+1,area]-=1
        population=dict(db.execute("select FrameNumber,PopulationCount from Population where FrameNumber between ? and ?",(start,stop)))
    live={r["second"]:r for r in frames(branch)}
    areas=("MainPlatform","LowerPromenade","other")
    n=Counter()
    trajectory=[]
    for t in range(start,stop+1):
        for area in areas:
            n[area]+=changes[t,area]
        assert min(n.values())>=0 and sum(n.values())==live[t]["active"]==population[t]
        assert (n[areas[0]],n[areas[1]])==(live[t]["upper"],live[t]["lower"])
        trajectory.append([n[area] for area in areas])
    return trajectory


def audit(out):
    cfg=load(out/"registration.json")
    source=load(ROOT/cfg["source_panel"]/"registration.json") if "source_panel" in cfg else cfg
    horizons=[*source["secondary_windows_s"],source["horizon_s"]]
    per_window={h:[] for h in horizons}
    histories=[row["id"] if isinstance(row,dict) else row for row in cfg["histories"]]
    for name in histories:
        d=out/name
        branches=[Path(p).parent for p in load(d/"manifest.json")["branches"]]
        cut=load(d/"effective_config.json")["cutoff_s"]
        traces=[measure(b,cut,max(horizons)) for b in branches]
        for alternative in traces[1:]:
            for h in horizons:
                differences=[sum(row[i]-u[i] for row,u in zip(alternative[:h],traces[0][:h])) for i in range(3)]
                assert sum(differences)==sum(sum(r)-sum(u) for r,u in zip(alternative[:h],traces[0][:h]))
                per_window[h].append(dict(total=sum(differences),largest=max(map(abs,differences)),
                                          opposite=min(differences)<0<max(differences)))
    summary={}
    for h,cases in per_window.items():
        values=[r["largest"]/h for r in cases]
        summary[h]=dict(pairs=len(cases),opposite_signs=sum(r["opposite"] for r in cases),
                        unchanged_site_total=sum(r["total"]==0 for r in cases),
                        max_abs_mean_regional_change_range_people=[min(values),max(values)])
    dump(out/"partition_summary.json",dict(windows=summary,endpoint="Cumulative occupancy difference in three disjoint native floor categories; no safety threshold assigned."))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path)
    audit(p.parse_args().output.resolve())
