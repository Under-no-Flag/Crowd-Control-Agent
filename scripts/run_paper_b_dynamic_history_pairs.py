"""Extend two archived dynamic histories with a matched fixed-policy demand twin."""
import argparse
import os
import subprocess
import sys
from pathlib import Path

from check_paper_b_baseline_t07 import frames, sha
from experiment_paper_b_baselines import load
from package_paper_b_scene_bank import check_database
from paper_b_pilot import CONSOLE, ROOT, dump
from summarize_paper_b_bund_direction import command, restore_camera_rounding
from verify_paper_b_observation_contract import verify


def build(out, protocol):
    out.mkdir(parents=True, exist_ok=False)
    dump(out/"registration.json", protocol)
    for name in protocol["histories"]:
        archived = ROOT/protocol["archive"]/name
        cfg = load(archived/"effective_config.json")
        assert list(cfg["world_first_rates_up_down"].values()) == [protocol["reference_first_rates"]]
        assert cfg["controls"] == [protocol["control"]]
        cfg["world_first_rates_up_down"] = {"alternative": protocol["alternative_first_rates"]}
        preset = out/"presets"/(name+".json")
        dump(preset, cfg)
        subprocess.run([sys.executable, ROOT/"scripts/run_paper_b_bund_direction.py",
                        out/name, "--config", preset], check=True)
        branch = out/name/"alternative"/protocol["control"]
        restore_camera_rounding(out/name, [branch], cfg)
        command([CONSOLE, "--project", CONSOLE.parent/"Examples/Journey_Simple.mm", "--scriptfile",
                 ROOT/"scripts/verify_paper_b_replays_sdk.py"], out/name/"replay.log",
                dict(os.environ, BUND_REPO=str(ROOT), PAPER_B_EXPERIMENT=str(out/name)))


def audit(out, protocol):
    results = []
    archived_root = ROOT/protocol["archive"]
    history_hashes = {v["history"]: v["public_sha256"] for v in load(archived_root/"audit.json")}
    for name in protocol["histories"]:
        control = protocol["control"]
        folders = [archived_root/name, out/name]
        branches = [folders[0]/"reference"/control, folders[1]/"alternative"/control]
        configs = [load(f/"effective_config.json") for f in folders]
        assert {k for k in configs[0] if configs[0][k]!=configs[1][k]} == {"world_first_rates_up_down"}
        public = branches[0]/"observation_bundle.json"
        assert sha(public) == history_hashes[name] and verify(public)["passed"]
        vis = load(folders[0]/"visibility/report.json")
        assert sha(ROOT/configs[0]["camera_config"]) == vis["camera_sha256"]
        assert sha(Path(vis["scene"])) == vis["scene_sha256"]
        assert sha(branches[0]/"trajectories.csv") == sha(branches[1]/"trajectories.csv")
        reports = [load(b/"run_report.json") for b in branches]
        assert reports[0]["history_sha256"] == reports[1]["history_sha256"]
        rows = [frames(b) for b in branches]
        cut = configs[0]["cutoff_s"]
        population = configs[0]["initial_per_level"]*2
        minima = []
        for f,b,c,r,series in zip(folders,branches,configs,reports,rows):
            assert load(f/"native_closeout.json")["success"] and load(f/"replay_sdk_verification.json")["success"]
            assert r["success"] and load(b/"process_report.json")["exit_code"] == 0
            assert [v["second"] for v in series] == list(range(cut-c["history_s"],cut+c["horizon_s"]+1))
            assert all(v["active"]+v["exited"] == population for v in series)
            assert all(v["up_requests"]+v["down_requests"]-v["up_arrivals"]-v["down_arrivals"] ==
                       v["unfinished_first_trips"] for v in series)
            assert r["requests"] == [population//2]*2 and r["rerouted"] == [0,0]
            minima.append(check_database(b/"behavior.mmdb",1,r["final_second"]))
        assert all(a==b for a,b in zip(*rows) if a["second"]<=cut)
        assert all(a["up_requests"]+a["down_requests"] == b["up_requests"]+b["down_requests"] for a,b in zip(*rows))
        assert any(a["up_requests"]!=b["up_requests"] for a,b in zip(*rows))
        outcomes = []
        for horizon in [*protocol["secondary_horizons_s"],protocol["primary_horizon_s"]]:
            windows = [[v for v in series if cut<v["second"]<=cut+horizon] for series in rows]
            assert all(len(w)==horizon for w in windows)
            burdens = [sum(v["unfinished_first_trips"] for v in w) for w in windows]
            completed = [w[-1]["up_arrivals"]+w[-1]["down_arrivals"] for w in windows]
            outcomes.append(dict(seconds=horizon,burden_person_s=burdens,burden_change=burdens[1]-burdens[0],
                                 cumulative_completions=completed,completion_change=completed[1]-completed[0]))
        results.append(dict(history=name,public_sha256=history_hashes[name],minimum_active=minima,outcomes=outcomes,
                            database_sha256=[sha(b/"behavior.mmdb") for b in branches]))
    dump(out/"pair_audit.json", results)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase",choices=["run","audit"])
    p.add_argument("out",type=Path)
    args = p.parse_args()
    out = args.out.resolve()
    if args.phase == "run":
        build(out,load(ROOT/"config/paper_b_dynamic_history_pairs.json"))
    else:
        audit(out,load(out/"registration.json"))
