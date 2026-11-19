"""Charge measured native history probes and action cells to the same simulation-time cap."""
import argparse
from pathlib import Path
from statistics import mean

from check_paper_b_baseline_t07 import sha
from decide_paper_b_multi_history import choose,outcome_reader,verify
from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT,dump
from run_paper_b_advance_commitments import native
from run_paper_b_multi_history import environment
from score_paper_b_advance_commitments import check_replays


def freeze(out):
    spec,root,parent,reg=environment(out)
    verify(out)
    if (out/"inclusive_cost_seal.json").exists() or (out/"audit.json").exists():
        raise FileExistsError("Cost comparison must be frozen before scoring")
    templates={p.stem:load(p) for p in (out/"templates").glob("*.json")}
    cfg=load(Path(templates["original"]["path"])/"effective_config.json")
    cfg.update(evaluation_s=1,internal_request_window_s=0,external_arrival_window_s=0,world_requests_per_s={"probe":[0,0]},
               remaining_dwell_s={"probe":0},admission_capacity_per_s={"baseline":[4,4]})
    original=root/"screening"/"original"
    assert native(original,cfg)==templates["original"]["public"]
    probes={"original":original}
    for k in ("slow","fast"):
        ref=load((ROOT/spec["centres"][k])/"effective_config.json")
        probes[k]=ROOT/"artifacts/paper_b_baselines/screening_cost_20261119_v1"/f"r{ref['history_requests_per_side_s']}_s{ref['seed']}"
    fees={}
    for k,p in probes.items():
        assert check_replays(p)[1]==templates[k]["public"]
        proc=load(p/"probe/baseline/process.json")
        report=load(p/"probe/baseline/native.json")
        assert proc["exit_code"]==0 and report["final_second"]==82 and report["min_active"]>5000
        fees[k]=dict(path=str(p),elapsed=proc["elapsed_s"],seconds=report["final_second"],minimum=report["min_active"])
    read=outcome_reader(templates,reg)
    rows=[]
    for r in load(out/"admissions.json"):
        packet=load(out/"public"/(r["history"]+".json"))
        fee_histories=["original"] if r["arm"]=="single_strict" else list(templates)
        fee=sum(fees[k]["seconds"] for k in fee_histories)
        seconds=reg["window_s"]+reg["cutoff_s"]
        allowance=spec["primary_budget"]*seconds
        effective_cap=(allowance-fee)//seconds
        for method in ("stratified","live_first","boundary"):
            d=choose(method,r["work_histories"],r["splits"],reg["actions"],packet["booked"],effective_cap,read,261350+int(r["history"][1:]))
            spent=fee+seconds*len(d["queries"])
            assert spent<=allowance
            rows.append(dict(history=r["history"],arm=r["arm"],method=method,allowance=allowance,spent=spent,
                   probes_paid=fee,cell_cap=effective_cap,serial_elapsed=sum(fees[k]["elapsed"] for k in fee_histories)+d["elapsed"],
                   **d))
    dump(out/"probe_fees.json",fees)
    dump(out/"inclusive_cost_decisions.json",rows)
    dump(out/"inclusive_cost_seal.json",dict(decisions=sha(out/"inclusive_cost_decisions.json"),fees=sha(out/"probe_fees.json"),
            parent=sha(out/"decisions_seal.json"),code=sha(Path(__file__))))


def score(out):
    sig=load(out/"inclusive_cost_seal.json")
    assert sig==dict(decisions=sha(out/"inclusive_cost_decisions.json"),fees=sha(out/"probe_fees.json"),
                     parent=sha(out/"decisions_seal.json"),code=sha(Path(__file__)))
    spec,root,parent,reg=environment(out)
    truths=load(out/"reference_cells.json")
    data=load(out/"inclusive_cost_decisions.json")
    scores=[]
    for arm in spec["arms"]:
        for method in ("stratified","live_first","boundary"):
            rs=[r for r in data if r["arm"]==arm and r["method"]==method]
            outcomes=[]
            for r in rs:
                t=list(truths[r["history"]].values())
                a=r["action"] or "baseline"
                delta=[v[a]["J"]-v["baseline"]["J"] for v in t]
                bad=[max(v[a]["peaks"])>reg["queue_limit"] for v in t]
                outcomes.append((mean(delta),mean(bad),mean(y or d>reg["material_person_s"] for y,d in zip(bad,delta))))
            direct=[v[2] for r,v in zip(rs,outcomes) if r["action"]]
            scores.append(dict(arm=arm,method=method,direct=len(direct),risk=mean(direct) if direct else None,
                   loss=mean(v[0] for v in outcomes),violation=mean(v[1] for v in outcomes),
                   mean_charge=mean(r["spent"] for r in rs),mean_serial_elapsed=mean(r["serial_elapsed"] for r in rs)))
    dump(out/"inclusive_cost_scores.json",scores)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase",choices=["freeze","score"])
    p.add_argument("out",type=Path)
    a=p.parse_args()
    {"freeze":freeze,"score":score}[a.phase](a.out.resolve())
