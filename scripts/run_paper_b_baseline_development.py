"""Run registered development matrices and isolate post-decision scoring branches."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

from paper_b_pilot import ROOT, dump


def main(out):
    registration = ROOT/"config/paper_b_baseline_development.json"
    cfg = json.loads(registration.read_text(encoding="utf8"))
    out.mkdir(parents=True,exist_ok=False)
    dump(out/"registration.json",cfg)
    for split, seed in cfg["allocation_order_seeds"].items():
        for layer in cfg["layers"]:
            source = ROOT/cfg["scene_bank"]/layer/"effective_config.json"
            run = json.loads(source.read_text(encoding="utf8"))
            assert run["evaluation_s"] == cfg["decision_window_s"]
            assert run["queue_limit_per_direction_people"] == cfg["max_queue_per_side_people"]
            run.update(admission_capacity_per_s=cfg["controls"],status="paired_baseline_development",
                       primary=cfg["service_loss"], secondary="per-side maximum physical service queue")
            if seed is not None:
                run["postcutoff_order_seed"] = seed
            spec = out/"presets"/f"{layer}_{split}.json"
            dump(spec,run)
            subprocess.run([sys.executable,ROOT/"scripts/run_paper_b_service_allocation.py",
                            out/split/layer,"--config",spec],check=True)


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path)
    main(p.parse_args().output.resolve())
