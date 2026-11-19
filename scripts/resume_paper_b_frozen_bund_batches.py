"""Resume the two interrupted November 18 panels from their signed specifications."""
import argparse
import os
from datetime import datetime
from pathlib import Path

from calibrate_paper_b_o3_replications import score as score_histories
from check_paper_b_baseline_t07 import sha
from experiment_paper_b_baselines import load
from experiment_paper_b_bund_prospective import batch
from experiment_paper_b_bund_restore_update import score as score_update, seal_check
from package_paper_b_scene_bank import check_database
from paper_b_pilot import ROOT, CONSOLE, dump
from summarize_paper_b_bund_direction import command, restore_camera_rounding
from verify_paper_b_observation_contract import verify


def resume_native(base, panel, jobs):
    archive = base / "interrupted_bund_attempts" / datetime.now().strftime("%Y%m%dT%H%M%S%f")
    pending = []
    for experiment, path in jobs:
        branch = path.parent
        assert branch.is_relative_to(panel) and load(path)["output_dir"] == str(branch)
        frozen = load(experiment / "manifest.json")["input_hashes"]
        assert all(sha(ROOT / key) == digest for key, digest in frozen.items())
        if (branch / "process_report.json").exists():
            assert load(branch / "process_report.json")["exit_code"] == 0
            assert load(branch / "run_report.json")["success"]
            continue
        # An interrupted SQLite database and its journal must stay together.
        destination = archive / branch.relative_to(base)
        prior = [p for p in branch.iterdir() if p != path]
        if prior:
            destination.mkdir(parents=True, exist_ok=False)
            for p in prior:
                assert p.is_file()
                p.rename(destination / p.name)
        pending.append((experiment, path))
    print(f"{panel.name}: reusing {len(jobs)-len(pending)}, running {len(pending)}", flush=True)
    batch(pending)


def history(base):
    out = base / "o3_replications_20261118_v1"
    reg = load(out / "registration.json")
    seal = load(out / "seal.json")
    assert seal == dict(scales=sha(out / "scales.json"), registration=sha(out / "registration.json"),
                        code=sha(ROOT / "scripts/calibrate_paper_b_o3_replications.py"))
    jobs = []
    for row in reg["histories"]:
        if row["split"] != "validation":
            continue
        exp = out / row["id"]
        config = load(ROOT / reg["source"] / row["family"] / "effective_config.json")
        config.update(seed=row["seed"], history_only=True)
        assert config == load(exp / "effective_config.json")
        jobs.append((exp, exp / "reference/two_way/run_config.json"))
    resume_native(base, out, jobs)
    projection = out / "projection_validation"
    dump(projection / "manifest.json", dict(branches=[str(p) for _, p in jobs]))
    command(["G:/Blender/blender.exe", "--background", "--threads", "3", "--python-exit-code", "1",
             "--python", ROOT / "scripts/paper_b_visibility_blender.py", "--", "--experiment", projection],
            projection / "projection.log")
    vis = load(projection / "visibility/report.json")
    assert vis["status"] == "complete" and sha(Path(vis["scene"])) == vis["scene_sha256"]
    assert vis["camera_sha256"] == sha(ROOT / "config/bund_reference.json")
    outputs = {}
    for exp, path in jobs:
        branch = path.parent
        cfg = load(exp / "effective_config.json")
        report = load(branch / "run_report.json")
        assert report["success"] and not report["issues"] and report["final_second"] == cfg["cutoff_s"]
        assert report["rerouted"] == [0, 0] and load(branch / "process_report.json")["exit_code"] == 0
        n = check_database(branch / "behavior.mmdb", 1, cfg["cutoff_s"])
        restore_camera_rounding(exp, [branch], cfg)
        command([CONSOLE, "--project", CONSOLE.parent / "Examples/Journey_Simple.mm", "--scriptfile",
                 ROOT / "scripts/verify_paper_b_replays_sdk.py"], exp / "reopen.log",
                dict(os.environ, BUND_REPO=str(ROOT), PAPER_B_EXPERIMENT=str(exp)))
        assert load(exp / "replay_sdk_verification.json")["success"]
        public = branch / "observation_bundle.json"
        assert verify(public)["passed"]
        outputs[exp.name] = dict(public_sha256=sha(public), minimum=min(n, report["minimum_active"]),
                                 terminal=report["final_second"])
    dump(out / "validation_verified.json", outputs)
    score_histories(out)


def update(base):
    out = base / "bund_restore_update_20261118_v1"
    seal_check(out)
    jobs = []
    for h in load(out / "registration.json")["histories"]:
        exp = out / h
        jobs.extend((exp, Path(p)) for p in load(exp / "manifest.json")["branches"][1:])
    resume_native(base, out, jobs)
    score_update(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", choices=["history", "update"])
    args = parser.parse_args()
    {"history": history, "update": update}[args.panel](ROOT / "artifacts/paper_b_baselines")
