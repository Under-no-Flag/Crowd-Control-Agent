"""Reuse an archived paired factorial design to separate intended supply from verified delivery."""
import argparse
import csv
import sqlite3
from pathlib import Path
from statistics import mean

from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT,dump
from check_paper_b_baseline_t07 import sha


def run(out):
    archive=ROOT/"artifacts/paper_b_stage1/transfer6600_20261118_v1"
    cfg=load(archive/"effective_config.json")
    out.mkdir(parents=True,exist_ok=False)
    dump(out/"registration.json",dict(source=archive.relative_to(ROOT).as_posix(),split="retrospective_development",
            horizons=[140,240],limit=cfg["queue_limit_per_direction_people"],primary="full versus half delivery: paired change in intervention-minus-baseline service loss, plus feasibility change"))
    raw=load(archive/"summary.json")
    assert len(raw)==20 and len({r["full_history_sha256"] for r in raw})==1
    assert load(archive/"replay_verification.json")["success"]
    cells={}
    for r in raw:
        world,a=r["world"],r["measure"]
        b=archive/world/a
        assert r["success"] and load(b/"process.json")["exit_code"]==0
        with (b/"frames.csv").open() as f:
            full=[{k:int(v) for k,v in row.items()} for row in csv.DictReader(f)]
        with (archive/world/"baseline/frames.csv").open() as f:
            base=[{k:int(v) for k,v in row.items()} for row in csv.DictReader(f)]
        with sqlite3.connect((b/"result.mmdb").resolve().as_uri()+"?mode=ro",uri=True) as db:
            minimum,n=db.execute("select min(PopulationCount),count(*) from Population").fetchone()
            states=dict(db.execute("select EndState,count(*) from AgentInfo group by EndState"))
        minimum=min(minimum,r["min_active"],states[0])
        assert minimum>5000 and n==cfg["cutoff_s"]+cfg["evaluation_s"]
        assert states[0]==full[-1]["active"] and len(full)==len(base)==cfg["evaluation_s"]+1
        for index,(prev,row,ref) in enumerate(zip(full,full[1:],base[1:])):
            assert (row["requests_a"],row["requests_b"])==(ref["requests_a"],ref["requests_b"])
            target=list(cfg["admission_capacity_per_s"][a])
            if a==cfg["queue_feedback_measure"] and prev["q_a"]!=prev["q_b"]:
                shift=cfg["transferable_slots_per_s"]*(1 if prev["q_a"]>prev["q_b"] else -1)
                target=[target[0]+shift,target[1]-shift]
            if index%cfg["extra_service_interval_by_world"][world]:
                target=cfg["admission_capacity_per_s"]["baseline"]
            assert target==[row["service_limit_a"],row["service_limit_b"]]
            assert row["q_a"]+row["q_b"]+row["walking"]+row["approaching"]==row["requests_a"]+row["requests_b"]-row["completed_a"]-row["completed_b"]
        for horizon in (140,240):
            rows=full[1:horizon+1]
            cells[world,a,horizon]=dict(peak=max(max(v["q_a"],v["q_b"]) for v in rows),
                    J=sum(sum(v[k] for k in ("approaching","walking","q_a","q_b")) for v in rows),
                    min_population=minimum,frame_hash=sha(b/"frames.csv"))
    comparisons=[]
    for side in ("a","b"):
        w1,w2=side+"_full",side+"_half"
        assert cfg["world_requests_per_s"][w1]==cfg["world_requests_per_s"][w2]
        assert sha(archive/w1/"baseline/frames.csv")==sha(archive/w2/"baseline/frames.csv")
        for a in cfg["admission_capacity_per_s"]:
            for hz in (140,240):
                both=[cells[w,a,hz] for w in (w1,w2)]
                shifts=[cells[w,a,hz]["J"]-cells[w,"baseline",hz]["J"] for w in (w1,w2)]
                comparisons.append(dict(demand=side,action=a,horizon=hz,delta_J_full=shifts[0],delta_J_half=shifts[1],
                                        delivery_effect_on_benefit=shifts[1]-shifts[0],full_peak=both[0]["peak"],half_peak=both[1]["peak"],
                                        full_ok=both[0]["peak"]<=cfg["queue_limit_per_direction_people"],half_ok=both[1]["peak"]<=cfg["queue_limit_per_direction_people"]))
    dump(out/"paired_results.json",comparisons)
    report=[]
    for hz in (140,240):
        pairs=[r for r in comparisons if r["horizon"]==hz and r["action"]!="baseline"]
        report.append(dict(horizon=hz,nonbaseline_comparisons=len(pairs),full_ok=sum(r["full_ok"] for r in pairs),
                 half_ok=sum(r["half_ok"] for r in pairs),changed_feasibility=sum(r["full_ok"]!=r["half_ok"] for r in pairs),
                 mean_change_in_delta_J=mean(r["delivery_effect_on_benefit"] for r in pairs),
                 lost_when_delivery_halved=sum(r["full_ok"] and not r["half_ok"] for r in pairs)))
    dump(out/"summary.json",dict(reused_native_runs=20,new_runs=0,minimum=min(r["min_population"] for r in cells.values()),summary=report))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path)
    run(p.parse_args().output.resolve())
