"""Score sealed recommendations on four previously observed histories with new native action outcomes."""
import argparse
import csv
import os
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path
from statistics import mean

from experiment_paper_b_baselines import digest,load,native_cell
from paper_b_baseline_decisions import decide
from paper_b_pilot import ROOT,CONSOLE,dump
from probe_paper_b_history_transfer import features
from summarize_paper_b_bund_direction import command


def publish(out):
    cfg=load(ROOT/"config/paper_b_transfer_action_pairs.json")
    out.mkdir(parents=True,exist_ok=False)
    archive=ROOT/cfg["source"]
    public=out/"public"
    public.mkdir()
    for row in cfg["histories"]:
        src=archive/"history_transfer"/f"r{row['rate']}_s{row['seed']}"/"public_positions.csv.gz"
        shutil.copyfile(src,public/(row["id"]+".csv.gz"))
    dump(out/"evaluation_design.json",dict(histories=cfg.pop("histories"),order=cfg.pop("evaluation_order_seed")))
    dump(out/"registration.json",cfg)
    shutil.copyfile(archive/"history_transfer/frozen_tolerances.json",public/"calibration.json")


def predict(out):
    cfg=load(out/"registration.json")
    archive=ROOT/cfg["source"]
    spec=load(archive/"registration.json")
    cal=load(out/"public/calibration.json")
    actions=spec["action_order"]
    cells={}
    for rate,folder in cfg["priors"].items():
        d=archive/folder
        run=load(d/"effective_config.json")
        for w in cfg["worlds"]:
            cells[rate,w]={a:native_cell(d/w/a,run,a,spec) for a in actions}
    predictions=[]
    for packet in sorted((out/"public").glob("*.csv.gz")):
        feat=features(packet)
        distance={rate:max(abs(x-y)/t for x,y,t in zip(feat,centre,cal["widths"])) for rate,centre in cal["centres"].items()}
        rule=actions[0] if abs(feat[1]-feat[2])<=0.2*(feat[1]+feat[2]) else actions[1 if feat[1]>feat[2] else 2]
        for arm in cfg["arms"]:
            rates=[rate for rate in cfg["priors"] if arm=="coarse" or distance[rate]<=1]
            pool=[(r,w) for r in rates for w in cfg["worlds"]]
            regions=[0] if arm=="target_only" else [0,1]
            for method in cfg["methods"]:
                for budget in cfg["world_budgets"]:
                    if method=="mean" and len(pool)>budget:
                        result=dict(state="undecided",action=None,branch_queries=0,queries=[])
                    elif not pool and method not in ("maintain","rule"):
                        result=dict(state="empty",action=None,branch_queries=0,queries=[])
                    elif method=="point":
                        first=min(rates,key=distance.get)
                        result=decide([(first,cfg["worlds"][0])],actions,cells.__getitem__,method,regions,budget,rule)
                    else:
                        result=decide(pool,actions,cells.__getitem__,method,regions,budget,rule)
                    predictions.append(dict(history=packet.name.split(".")[0],arm=arm,method=method,budget=budget,
                                            admitted=rates,features=feat,**result))
    path=out/"predictions.json"
    if path.exists():
        raise FileExistsError(path)
    dump(path,predictions)
    dump(out/"seal.json",dict(predictions=digest(path),registration=digest(out/"registration.json"),
                              evaluator_design=digest(out/"evaluation_design.json"),code=digest(Path(__file__)),
                              public={p.name:digest(p) for p in (out/"public").iterdir()}))


def seal_check(out):
    s=load(out/"seal.json")
    for k,p in [("predictions","predictions.json"),("registration","registration.json"),("evaluator_design","evaluation_design.json")]:
        assert s[k]==digest(out/p)
    assert s["code"]==digest(Path(__file__))
    assert all(digest(out/"public"/k)==v for k,v in s["public"].items())


def simulate(out):
    seal_check(out)
    cfg=load(out/"registration.json")
    design=load(out/"evaluation_design.json")
    archive=ROOT/cfg["source"]
    for row in design["histories"]:
        run=load(archive/cfg["priors"][str(row["rate"])]/"effective_config.json")
        run.update(seed=row["seed"],postcutoff_order_seed=design["order"])
        d=out/"evaluation"/row["id"]
        preset=out/"presets"/(row["id"]+".json")
        dump(preset,run)
        subprocess.run([sys.executable,ROOT/"scripts/run_paper_b_service_allocation.py",d,"--config",preset],check=True)
        command([CONSOLE,"--project",CONSOLE.parent/"Examples/Journey_Simple.mm","--scriptfile",
                 ROOT/"scripts/verify_paper_b_service_replays_sdk.py"],d/"replay.log",dict(os.environ,PAPER_B_ALLOCATION_AUDIT=str(d)))


def score(out):
    seal_check(out)
    cfg=load(out/"registration.json")
    archive=ROOT/cfg["source"]
    spec=load(archive/"registration.json")
    t={}
    for row in load(out/"evaluation_design.json")["histories"]:
        name=row["id"]
        d=out/"evaluation"/name
        probe=archive/"history_transfer"/f"r{row['rate']}_s{row['seed']}"
        old=load(probe/"replay_verification.json")["branches"][0]["public_archive_sha256"]
        replay=load(d/"replay_verification.json")
        assert replay["success"] and len(replay["branches"])==len(cfg["worlds"])*len(spec["controls"])
        assert {r["public_archive_sha256"] for r in replay["branches"]}=={old}
        old_full=load(probe/"summary.json")[0]["full_history_sha256"]
        t[name]={}
        for w in cfg["worlds"]:
            t[name][w]={}
            issued=None
            for a,capacity in spec["controls"].items():
                branch=d/w/a
                assert load(branch/"native.json")["full_history_sha256"]==old_full
                assert load(branch/"process.json")["exit_code"]==0
                with (branch/"frames.csv").open() as f:
                    frames=[{k:int(v) for k,v in r.items()} for r in csv.DictReader(f)][1:]
                assert len(frames)==spec["decision_window_s"] and all([r["service_limit_a"],r["service_limit_b"]]==capacity for r in frames)
                requests=[(r["requests_a"],r["requests_b"]) for r in frames]
                assert issued is None or issued==requests
                issued=requests
                burden=sum(r["q_a"]+r["q_b"]+r["walking"]+r["approaching"] for r in frames)
                assert burden==sum(r["requests_a"]+r["requests_b"]-r["completed_a"]-r["completed_b"] for r in frames)
                with sqlite3.connect((branch/"result.mmdb").as_uri()+"?mode=ro",uri=True) as db:
                    assert db.execute("pragma quick_check").fetchone()==("ok",)
                    minimum,n=db.execute("select min(PopulationCount),count(*) from Population").fetchone()
                    assert minimum>5000 and n==frames[-1]["second"]
                peak=max(max(r["q_a"],r["q_b"]) for r in frames)
                t[name][w][a]=dict(J=burden,peak=peak,minimum=minimum)
    scored=[]
    for r in load(out/"predictions.json"):
        table=t[r["history"]]
        action=r["action"] or spec["default_action"]
        delta=[v[action]["J"]-v[spec["default_action"]]["J"] for v in table.values()]
        violations=[v[action]["peak"]>spec["max_queue_per_side_people"] for v in table.values()]
        harmful=mean(v or d>spec["material_loss_person_s"] for v,d in zip(violations,delta))
        scored.append(dict(history=r["history"],arm=r["arm"],method=r["method"],budget=r["budget"],
                           state=r["state"],action=r["action"],executed=action,queries=r["branch_queries"],
                           harm_direct=harmful if r["action"] else None,violation=mean(violations),delta_J=mean(delta)))
    dump(out/"new_evaluator_cells.json",t)
    dump(out/"scores.json",scored)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase",choices=["publish","predict","simulate","score"])
    p.add_argument("output",type=Path)
    args=p.parse_args()
    {"publish":publish,"predict":predict,"simulate":simulate,"score":score}[args.phase](args.output.resolve())
