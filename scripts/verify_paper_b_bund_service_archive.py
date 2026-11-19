"""Reconstruct issued requests and first level transfers from schedules and the native result database."""
import argparse
import sqlite3
from collections import Counter
from pathlib import Path

from check_paper_b_baseline_t07 import frames,sha
from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT,dump


def requested(cfg,second):
    warm=cfg["warmup_requests"]
    warm_count=min(max(0,second-1),warm["duration_s"])*warm["per_level_per_s"]
    offset=max(0,second-cfg["cutoff_s"])
    width=cfg["request_block_s"]
    rates=cfg["world_first_rates_up_down"]["reference"]
    return [warm_count+min(offset,width)*r+min(max(0,offset-width),width)*other
            for r,other in zip(rates,reversed(rates))]


def reconstruct(branch,cfg,horizon):
    dbfile=branch/"behavior.mmdb"
    with sqlite3.connect(dbfile.resolve().as_uri()+"?mode=ro",uri=True) as db:
        levels=dict(db.execute("select ObjectName,ObjectID from ObjectDB where ObjectName in ('MainPlatform','LowerPromenade')"))
        origin=dict(db.execute("select AgentID,CurrentFloor from CurrentFloorStatesRTree where FirstFrame=0"))
        assert set(origin.values())==set(levels.values())
        assert list(Counter(origin.values()).values())==[cfg["initial_per_level"]]*2
        done=set()
        crossed=Counter()
        for person,t,floor in db.execute("select AgentID,FirstFrame,CurrentFloor from CurrentFloorStatesRTree order by FirstFrame"):
            if floor in levels.values() and floor!=origin[person] and person not in done:
                done.add(person)
                crossed[int(t),origin[person]]+=1
        cut=cfg["cutoff_s"]
        stop=cut+horizon
        # A floor change at archived clock t appears in the online summary for second t.
        assert db.execute("select max(FrameNumber) from Population").fetchone()[0]>=stop
    live={r["second"]:r for r in frames(branch)}
    counts=[0,0]
    burden=0
    for t in range(stop+1):
        for i,level in enumerate(("LowerPromenade","MainPlatform")):
            counts[i]+=crossed[t,levels[level]]
        if t<cut: continue
        n=requested(cfg,t)
        assert n==[live[t]["up_requests"],live[t]["down_requests"]]
        assert counts==[live[t]["up_arrivals"],live[t]["down_arrivals"]]
        pending=sum(n)-sum(counts)
        assert pending==live[t]["unfinished_first_trips"]
        if t>cut: burden+=pending
    return dict(burden=burden,completed=sum(counts),checked_seconds=horizon+1,db_sha256=sha(dbfile))


def verify(out):
    cfg=load(out/"registration.json")
    if "source_panel" in cfg:
        pair=load(ROOT/cfg["source_panel"]/"registration.json")
        folders=[out/h["id"] for h in cfg["histories"]]
        scored=load(out/"score.json")
        predictions=load(out/"predictions.json")
    else:
        pair=cfg
        folders=[out/h for h in cfg["histories"]]
        scored=load(out/"service_pairs.json")
        predictions=None
    results={}
    for d in folders:
        run=load(d/"effective_config.json")
        records={}
        for spec in load(d/"manifest.json")["branches"]:
            b=Path(spec).parent
            records[b.name]=reconstruct(b,run,pair["horizon_s"])
        loss={k:r["burden"] for k,r in records.items()}
        for row in (r for r in scored if r["history"]==d.name):
            if predictions:
                a=predictions[d.name]["actions"][row["method"]] or pair["controls"][0]
                assert row["service_delta"]==loss[a]-loss[pair["controls"][0]]
                assert row["service_regret"]==loss[a]-min(loss.values())
            elif row["horizon_s"]==pair["horizon_s"]:
                assert row["delta_pending_person_s"]==loss[row["action"]]-loss[pair["controls"][0]]
        results[d.name]=records
    dump(out/"independent_archive_score.json",results)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    verify(p.parse_args().out.resolve())
