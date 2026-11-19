"""Run and independently reconstruct a paired, policy-specific native feedback experiment."""
import argparse
import csv
import os
import sqlite3
import subprocess
import sys
from pathlib import Path
from statistics import mean

from experiment_paper_b_baselines import load
from paper_b_pilot import CONSOLE,ROOT,dump
from paper_b_queue_feedback import choose
from summarize_paper_b_bund_direction import command


def run(out):
    reg=load(ROOT/"config/paper_b_delayed_native_feedback.json")
    out.mkdir(parents=True,exist_ok=False)
    dump(out/"registration.json",reg)
    for h in reg["histories"]:
        cfg=load(ROOT/reg["base"])
        protocol=reg["protocol"]
        cfg.update(seed=h["seed"],history_requests_per_side_s=h["warmup"],remaining_dwell_s={},
                   postcutoff_order_seed=reg["paired_future_seed"],world_requests_per_s=reg["worlds"],
                   admission_capacity_per_s={p:protocol["actions"]["baseline"] for p in protocol["policies"]},
                   delayed_feedback=protocol,observation=reg["public_sensor"],primary=reg["score"])
        preset=out/"presets"/(h["id"]+".json")
        dump(preset,cfg)
        d=out/h["id"]
        subprocess.run([sys.executable,ROOT/"scripts/run_paper_b_service_allocation.py",d,"--config",preset],check=True)
        command([CONSOLE,"--project",CONSOLE.parent/"Examples/Journey_Simple.mm","--scriptfile",
                 ROOT/"scripts/verify_paper_b_service_replays_sdk.py"],d/"reopen.log",dict(os.environ,PAPER_B_ALLOCATION_AUDIT=str(d)))


def audit(out):
    reg=load(out/"registration.json")
    protocol=reg["protocol"]
    scores=[]
    for h in reg["histories"]:
        d=out/h["id"]
        check=load(d/"replay_verification.json")
        assert check["success"] and len({r["public_archive_sha256"] for r in check["branches"]})==1
        assert len(check["branches"])==len(reg["worlds"])*len(protocol["policies"])
        assert len({r["full_history_sha256"] for r in load(d/"summary.json")})==1
        cfg=load(d/"effective_config.json")
        cut=cfg["cutoff_s"]
        stop=cut+cfg["evaluation_s"]
        for world in reg["worlds"]:
            common_requests=None
            policy_paths={}
            for p,method in protocol["policies"].items():
                b=d/world/p
                with (b/"frames.csv").open() as f:
                    rows={int(row["second"]):{k:int(v) for k,v in row.items()} for row in csv.DictReader(f)}
                future=[rows[t] for t in range(cut+1,stop+1)]
                requests=[(r["requests_a"],r["requests_b"]) for r in future]
                assert common_requests is None or common_requests==requests
                common_requests=requests
                trace=load(b/"feedback.json")
                samples=trace["samples"]
                assert [r["observed_at"] for r in samples]==list(range(cut-protocol["period_s"],stop+1,protocol["period_s"]))
                for sample in samples:
                    at=sample["observed_at"]
                    assert sample["available_at"]==at+protocol["report_lag_s"]
                    if at>=cut:
                        assert sample["queue"]==[rows[at]["q_a"],rows[at]["q_b"]]
                        assert sample["admitted"]==[rows[at]["admitted_a"],rows[at]["admitted_b"]]
                plan={}; active="baseline"; executed={}
                logged={r["issue"]:r for r in trace["decisions"]}
                eligible=list(range(cut+protocol["report_lag_s"],stop-protocol["action_lag_s"],protocol["period_s"]))
                assert list(logged)==eligible
                switches=0
                for t in range(cut,stop):
                    applied=plan.pop(t,active)
                    switches+=int(applied!=active)
                    active=applied
                    if t in logged:
                        released=[s for s in samples if s["available_at"]<=t]
                        decision=choose(protocol,method,released,t,t+protocol["action_lag_s"],executed,active)
                        assert decision==logged[t]
                        plan[decision["effective"]]=decision["action"]
                    executed[t]=active
                    assert active==trace["executed"][str(t)]
                    assert protocol["actions"][active]==[rows[t+1]["service_limit_a"],rows[t+1]["service_limit_b"]]
                peak=max(max(r["q_a"],r["q_b"]) for r in future)
                burden=sum(r["approaching"]+r["q_a"]+r["q_b"]+r["walking"] for r in future)
                assert burden==sum(r["requests_a"]+r["requests_b"]-r["completed_a"]-r["completed_b"] for r in future)
                with sqlite3.connect((b/"result.mmdb").as_uri()+"?mode=ro",uri=True) as db:
                    minimum,n=db.execute("select min(PopulationCount),count(*) from Population").fetchone()
                    states=dict(db.execute("select EndState,count(*) from AgentInfo group by EndState"))
                assert n==stop and states[0]==future[-1]["active"] and states[1]==future[-1]["completed_a"]+future[-1]["completed_b"]
                minimum=min(minimum,*(r["active"] for r in future))
                assert minimum>5000
                policy_paths[p]=[s["queue"] for s in samples]
                scores.append(dict(history=h["id"],world=world,policy=p,peak=peak,violation=int(peak>protocol["queue_limit"]),
                                burden=burden,switches=switches,loss=burden+protocol["switch_cost_person_s"]*switches,
                                decisions=len(logged),cells=sum(r["model_cells"] for r in logged.values()),minimum=minimum,
                                own_queue_differs_from_fixed=policy_paths[p]!=policy_paths["baseline"]))
            assert policy_paths["rolling_robust"]==policy_paths["rolling_boundary"]
            assert (d/world/"rolling_robust/frames.csv").read_bytes()==(d/world/"rolling_boundary/frames.csv").read_bytes()
    dump(out/"scores.json",scores)
    agg=[]
    for p in protocol["policies"]:
        rows=[r for r in scores if r["policy"]==p]
        fixed={(r["history"],r["world"]):r for r in scores if r["policy"]=="baseline"}
        delta=[r["loss"]-fixed[r["history"],r["world"]]["loss"] for r in rows]
        agg.append(dict(policy=p,world_history_pairs=len(rows),violations=sum(r["violation"] for r in rows),
                        mean_loss=mean(r["loss"] for r in rows),paired_delta_loss=mean(delta),
                        total_switches=sum(r["switches"] for r in rows),total_cells=sum(r["cells"] for r in rows),
                        own_feedback_changed=sum(r["own_queue_differs_from_fixed"] for r in rows)))
    dump(out/"aggregate.json",agg)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase",choices=["run","audit"])
    p.add_argument("out",type=Path)
    args=p.parse_args()
    (run if args.phase=="run" else audit)(args.out.resolve())
