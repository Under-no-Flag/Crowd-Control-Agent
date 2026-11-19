"""Fixed-size sensitivity study for a near-threshold development result."""
import argparse
import csv
import subprocess
import sys
from pathlib import Path

from experiment_paper_b_baselines import load,native_cell
from paper_b_pilot import ROOT,dump


def run(out):
    cfg=load(ROOT/"config/paper_b_baseline_boundary_repeats.json")
    spec=load(out/"registration.json")
    layer=cfg["layer"]
    base=load(out/"presets"/f"{layer}_work.json")
    assert list(base["world_requests_per_s"])==cfg["worlds"]
    assert base["evaluation_s"]==cfg["window_s"] and base["queue_limit_per_direction_people"]==cfg["queue_limit"]
    folder=out/"boundary_repeats"
    folder.mkdir(exist_ok=False)
    dump(folder/"registration.json",cfg)
    base["admission_capacity_per_s"]={a:spec["controls"][a] for a in cfg["actions"]}
    reference=load(out/"work"/layer/"summary.json")[0]["full_history_sha256"]
    rows=[]
    for seed in cfg["postcutoff_order_seeds"]:
        base["postcutoff_order_seed"]=seed
        path=folder/"presets"/f"{seed}.json"
        dump(path,base)
        d=folder/str(seed)
        subprocess.run([sys.executable,ROOT/"scripts/run_paper_b_service_allocation.py",d,"--config",path],check=True)
        summary=load(d/"summary.json")
        assert all(r["full_history_sha256"]==reference for r in summary)
        for w in cfg["worlds"]:
            cells=[native_cell(d/w/a,base,a,spec) for a in cfg["actions"]]
            peaks=[max(cell["g"])+cfg["queue_limit"] for cell in cells]
            rows.append(dict(seed=seed,world=w,baseline_peak=peaks[0],candidate_peak=peaks[1],
                 candidate_exceeded=int(peaks[1]>cfg["queue_limit"]),delta_J=cells[1]["J"]-cells[0]["J"]))
    with (folder/"paired_results.csv").open("x",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    run(p.parse_args().out.resolve())
