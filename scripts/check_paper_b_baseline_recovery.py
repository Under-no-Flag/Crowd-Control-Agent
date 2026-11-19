"""Measure the fixed-horizon and recovery outcomes on a population-compatible cohort."""
import argparse
import csv
import subprocess
import sys
from pathlib import Path

from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT,dump


def run(out):
    reg=load(ROOT/"config/paper_b_baseline_recovery.json")
    spec=load(out/"registration.json")
    folder=out/"recovery"
    folder.mkdir(exist_ok=False)
    dump(folder/"registration.json",reg)
    rows=[]
    world=reg["world"]
    for split,seed in zip(("work","evaluation"),reg["postcutoff_order_seeds"]):
        cfg=load(out/"presets"/f"L2_{split}.json")
        assert cfg.get("postcutoff_order_seed")==seed
        cfg.update(evaluation_s=reg["horizon_s"],world_requests_per_s={world:cfg["world_requests_per_s"][world]})
        # All prospective external arrivals can also leave; subtract only unique internal requests.
        floor=cfg["grid_rows"]*cfg["grid_columns"]-2*cfg["history_requests_per_side_s"]*(cfg["cutoff_s"]-1)-sum(
            cfg["world_requests_per_s"][world])*cfg["internal_request_window_s"]
        assert floor>reg["minimum_active_exclusive"]
        path=folder/"presets"/f"{split}.json"
        dump(path,cfg)
        d=folder/split
        subprocess.run([sys.executable,ROOT/"scripts/run_paper_b_service_allocation.py",d,"--config",path],check=True)
        for a in spec["action_order"]:
            def read(base):
                with (base/world/a/"frames.csv").open() as f:
                    return list(csv.DictReader(f))
            frames=read(d)
            short=read(out/split/"L2")
            assert frames[:len(short)]==short
            series=frames[1:]
            def pending(r):
                return sum(int(r["requests_"+s])-int(r["completed_"+s]) for s in ("a","b"))
            total=sum(int(series[-1]["requests_"+s]) for s in ("a","b"))
            count=0
            recovery=None
            for i,r in enumerate(series,1):
                all_requested=sum(int(r["requests_"+s]) for s in ("a","b"))==total
                count=count+1 if all_requested and pending(r)==0 else 0
                if count==reg["continuous_clear_s"]:
                    recovery=i-count+1
                    break
            for t in reg["read_at_s"]:
                prefix=series[:t]
                rows.append(dict(split=split,action=a,horizon_s=t,outstanding=pending(prefix[-1]),
                        loss_person_s=sum(pending(r) for r in prefix),minimum_active=min(int(r["active"]) for r in prefix),
                        first_clear_confirmed_by_horizon_s=recovery if recovery is not None and recovery+reg["continuous_clear_s"]-1<=t else None))
    with (folder/"recovery_results.csv").open("x",newline="") as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path)
    run(p.parse_args().output.resolve())
