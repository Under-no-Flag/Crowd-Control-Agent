"""Compare rolling updates with freezing the first recommendation at the same actuation clock."""
import argparse
import csv
import os
import subprocess
import sys
from pathlib import Path
from statistics import mean

from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT,CONSOLE,dump
from summarize_paper_b_bund_direction import command


def run(out):
    spec=load(ROOT/"config/paper_b_native_fixed_comparators.json")
    source=ROOT/spec["source"]
    reg=load(source/"registration.json")
    out.mkdir(parents=True,exist_ok=False)
    dump(out/"registration.json",spec)
    for h in reg["histories"]:
        name=h["id"]
        cfg=load(source/name/"effective_config.json")
        cfg["delayed_feedback"]["policies"]=spec["policies"]
        cfg["admission_capacity_per_s"]={p:cfg["delayed_feedback"]["actions"]["baseline"] for p in spec["policies"]}
        preset=out/"presets"/(name+".json")
        dump(preset,cfg)
        d=out/name
        subprocess.run([sys.executable,ROOT/"scripts/run_paper_b_service_allocation.py",d,"--config",preset],check=True)
        command([CONSOLE,"--project",CONSOLE.parent/"Examples/Journey_Simple.mm","--scriptfile",
                 ROOT/"scripts/verify_paper_b_service_replays_sdk.py"],d/"reopen.log",dict(os.environ,PAPER_B_ALLOCATION_AUDIT=str(d)))


def score(out):
    spec=load(out/"registration.json")
    source=ROOT/spec["source"]
    reg=load(source/"registration.json")
    main=load(source/"scores.json")
    protocol=reg["protocol"]
    fixed={"baseline":"baseline","fixed_a":"assist_a","fixed_b":"assist_b"}
    rows=[]
    native=[]
    for h in reg["histories"]:
        name=h["id"]
        d=out/name
        replay=load(d/"replay_verification.json")
        assert replay["success"] and len(replay["branches"])==len(fixed)*len(reg["worlds"])
        old=load(source/name/"replay_verification.json")
        assert {r["public_archive_sha256"] for r in replay["branches"]}=={old["branches"][0]["public_archive_sha256"]}
        cut=load(d/"effective_config.json")["cutoff_s"]
        effective=cut+protocol["report_lag_s"]+protocol["action_lag_s"]
        for w in reg["worlds"]:
            base=d/w/"baseline/frames.csv"
            assert base.read_bytes()==(source/name/w/"baseline/frames.csv").read_bytes()
            with base.open() as f: requests=[(r["requests_a"],r["requests_b"]) for r in csv.DictReader(f)][1:]
            outcomes={}
            for policy,act in fixed.items():
                b=d/w/policy
                with (b/"frames.csv").open() as f:
                    data=[{k:int(v) for k,v in r.items()} for r in csv.DictReader(f)][1:]
                assert requests==[(str(r["requests_a"]),str(r["requests_b"])) for r in data]
                for r in data:
                    actual=[r["service_limit_a"],r["service_limit_b"]]
                    assert actual==protocol["actions"]["baseline" if r["second"]<=effective else act]
                peak=max(max(r["q_a"],r["q_b"]) for r in data)
                burden=sum(r["approaching"]+r["walking"]+r["q_a"]+r["q_b"] for r in data)
                loss=burden+protocol["switch_cost_person_s"]*int(act!="baseline")
                outcomes[act]=dict(loss=loss,peak=peak,feasible=peak<=protocol["queue_limit"])
                minimum=load(b/"native.json")["min_active"]
                assert minimum>5000 and load(b/"process.json")["exit_code"]==0
                native.append(dict(history=name,world=w,action=act,minimum=minimum,**outcomes[act]))
            feasible=[v["loss"] for v in outcomes.values() if v["feasible"]]
            for r in [r for r in main if r["history"]==name and r["world"]==w]:
                trace=load(source/name/w/r["policy"]/"feedback.json")
                first=trace["decisions"][0]
                assert first["effective"]==effective
                committed=outcomes[first["action"]]
                rows.append(dict(history=name,world=w,policy=r["policy"],first_action=first["action"],
                                 committed_feasible=committed["feasible"],rolling_feasible=not r["violation"],
                                 rolling_minus_committed=r["loss"]-committed["loss"],
                                 rolling_minus_best_fixed=r["loss"]-min(v["loss"] for v in outcomes.values()),
                                 rolling_minus_best_feasible_fixed=r["loss"]-min(feasible) if feasible else None))
    dump(out/"fixed_cells.json",native)
    dump(out/"comparison.json",rows)
    summary=[]
    for p in reg["protocol"]["policies"]:
        subset=[r for r in rows if r["policy"]==p]
        summary.append(dict(policy=p,pairs=len(subset),rolling_minus_commit=mean(r["rolling_minus_committed"] for r in subset),
                            rolling_minus_best_feasible_fixed=mean(r["rolling_minus_best_feasible_fixed"] for r in subset),
                            beats_best_feasible_fixed=sum(r["rolling_minus_best_feasible_fixed"]<0 for r in subset)))
    dump(out/"summary.json",summary)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase",choices=["run","score"])
    p.add_argument("output",type=Path)
    a=p.parse_args()
    (run if a.phase=="run" else score)(a.output.resolve())
