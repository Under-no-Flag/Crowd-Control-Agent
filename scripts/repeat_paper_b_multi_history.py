"""Measure micro-order uncertainty without changing the already published event history."""
import argparse
from pathlib import Path

from check_paper_b_baseline_t07 import sha
from decide_paper_b_multi_history import verify
from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT,dump
from run_paper_b_advance_commitments import native
from run_paper_b_multi_history import environment


REG=ROOT/"config/paper_b_multi_history_precision.json"


def run(out,phase,shard):
    verify(out)
    spec,root,parent,protocol=environment(out)
    extra=load(REG)
    assert (ROOT/extra["panel"]).resolve()==out.resolve()
    seal=dict(registration=sha(REG),parent=sha(out/"decisions_seal.json"),runner=sha(Path(__file__)))
    path=out/"repeat_seal.json"
    if phase=="freeze":
        if path.exists() or (out/"audit.json").exists():
            raise FileExistsError("Repeat design must be sealed once, before the main score")
        dump(path,seal)
        return
    assert load(path)==seal
    tasks={h["id"]:h for h in load(out/"private_design.json")}
    for i,(h,order) in enumerate(zip(extra["micro_repeats"],extra["repeat_orders"],strict=True)):
        if i%2!=shard:
            continue
        task=tasks[h]
        p=load(out/"public"/(h+".json"))
        lo,hi=p["booked"][0],p["total"]-p["booked"][1]
        cfg=dict(load(ROOT/protocol["base"]),seed=task["seed"],postcutoff_order_seed=order,
                 history_requests_per_side_s=0,history_rates_per_side=[v for v in task["rates"] for _ in range(10)],
                 world_requests_per_s={"low":[lo,p["total"]-lo],"high":[hi,p["total"]-hi]},
                 remaining_dwell_s=dict(zip(("low","high"),task["delays"])))
        assert order!=task["order"]
        signature=native(root/"repeat"/h,cfg)
        assert signature==p["history"]


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase",choices=["freeze","run"])
    p.add_argument("out",type=Path)
    p.add_argument("--shard",type=int,choices=[0,1],default=0)
    a=p.parse_args()
    run(a.out.resolve(),a.phase,a.shard)
