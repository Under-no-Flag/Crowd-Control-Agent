"""Freeze and run T08 directional-demand timing twins on audited L3 histories."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from paper_b_pilot import ROOT
from run_paper_b_bund_direction import load, prepare, run_one, sha
from run_paper_b_l3_shared_service import unchanged


CONFIG = ROOT / "config/paper_b_l3_demand_action_cross.json"


def context():
    cfg = load(CONFIG)
    source, out = (ROOT/cfg[k] for k in ("parent", "output"))
    parent = load(source/"verification.json")
    assert all(sha(source/f) == digest for f, digest in parent["files"].items())
    assert load(source/"readback.json")["verification"] == sha(source/"verification.json")
    baseline = [r for r in load(source/"cells.json") if r["state"] == "ready"]
    assert len(baseline) == 18 and len({(r["seed"],r["action"]) for r in baseline}) == 18
    return cfg, source, out, baseline


def registered_design(cfg, source, out, baseline):
    assert sum(cfg["baseline_rates"]) == sum(cfg["alternate_rates"]) and cfg["baseline_rates"] != cfg["alternate_rates"]
    models = {}
    inputs = [CONFIG, Path(__file__), ROOT/"scripts/run_paper_b_bund_direction.py",
              ROOT/"scripts/paper_b_bund_direction_sdk.py", source/"verification.json", source/"readback.json"]
    seeds = sorted({r["seed"] for r in baseline})
    for seed in seeds:
        ready = source/"native"/seed/"ready"
        original = ready/"effective_config.json"
        inputs.extend([original, ready/"bound.json"])
        model = load(original)
        assert model.pop("remaining_dwell_at_cutoff_s") == {"reference": 0}
        assert model["world_first_rates_up_down"] == {"reference": cfg["baseline_rates"]}
        assert model["seed"] == int(seed) and model["controls"] == cfg["actions"]
        models[seed] = dict(model, world_first_rates_up_down={"reference": cfg["alternate_rates"]})
    return models, dict(design=sha(CONFIG), models=models, inputs={str(p.relative_to(ROOT)):sha(p) for p in inputs},
                        native_new=len(baseline), reused=len(baseline))


def branches(out, seed, model):
    run = out/"native"/seed
    preset = out/"presets"/(seed+".json")
    unchanged(preset,model)
    if not (run/"manifest.json").is_file():
        prepare(run,preset)
    manifest = load(run/"manifest.json")
    assert model == manifest["effective_protocol"] == load(run/"effective_config.json")
    assert all(sha(ROOT/name)==v for name,v in manifest["input_hashes"].items())
    return run, [Path(p) for p in manifest["branches"]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["freeze","run"])
    phase = parser.parse_args().phase
    cfg, source, out, baseline = context()
    models, signed = registered_design(cfg, source, out, baseline)
    seal = out/"seal.json"
    if phase == "freeze":
        assert not (out/"native").exists()
        unchanged(seal,signed)
        return
    assert load(seal)==signed
    jobs = []
    for seed, model in models.items():
        directory, paths = branches(out,seed,model)
        assert seal.stat().st_mtime_ns <= (directory/"manifest.json").stat().st_mtime_ns
        for path in paths:
            report = path.parent/"process_report.json"
            if report.is_file():
                assert load(report)["exit_code"] == 0 and load(path.parent/"run_report.json")["success"]
            else:
                jobs.append((directory,path))
    with ThreadPoolExecutor(max_workers=4) as pool:
        for task in [pool.submit(run_one,*job) for job in jobs]:
            task.result()


if __name__ == "__main__":
    main()
