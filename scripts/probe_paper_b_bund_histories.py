"""Build additional Bund baseline histories and audit the actual public data delivered."""
import argparse
import csv
import os
import subprocess
import sys
from pathlib import Path

from experiment_paper_b_baselines import load,digest
from package_paper_b_scene_bank import check_database
from paper_b_pilot import ROOT,CONSOLE,dump
from summarize_paper_b_bund_direction import command,restore_camera_rounding
from verify_paper_b_observation_contract import verify


def run(out):
    folder=out/"bund_histories"
    folder.mkdir(exist_ok=False)
    reg=load(ROOT/"config/paper_b_baseline_bund_histories.json")
    dump(folder/"registration.json",reg)
    results=[]
    for row in reg["histories"]:
        cfg=load(ROOT/"config/paper_b_scene_bank_bund.json")
        cfg.update(seed=row["seed"],warmup_requests=dict(duration_s=row["warmup_s"],per_level_per_s=row["per_level_per_s"]),
             request_block_s=row["block_s"],horizon_s=2*row["block_s"]+10,history_s=reg["history_s"],
             controls=reg["controls"],world_first_rates_up_down={"reference":[10,10]})
        name=row["id"]
        path=folder/"presets"/f"{name}.json"
        d=folder/name
        dump(path,cfg)
        subprocess.run([sys.executable,ROOT/"scripts/run_paper_b_bund_direction.py",d,"--config",path],check=True)
        command(["G:/Blender/blender.exe","--background","--threads","4","--python-exit-code","1","--python",
                 ROOT/"scripts/paper_b_visibility_blender.py","--","--experiment",d],d/"visibility.log")
        branch=d/"reference/two_way"
        restore_camera_rounding(d,[branch],cfg)
        command([CONSOLE,"--project",CONSOLE.parent/"Examples/Journey_Simple.mm","--scriptfile",
                 ROOT/"scripts/verify_paper_b_replays_sdk.py"],d/"replay_check.log",
                 dict(os.environ,BUND_REPO=str(ROOT),PAPER_B_EXPERIMENT=str(d)))
        assert load(d/"replay_sdk_verification.json")["success"]
        public=branch/"observation_bundle.json"
        audit=verify(public)
        assert audit["passed"]
        t0=cfg["cutoff_s"]
        with (branch/"frames.csv").open() as f:
            frames={int(r["second"]):r for r in csv.DictReader(f)}
        windows=[]
        data=load(public)["records"]
        for seconds in (20,60):
            records=[r for r in data if t0-seconds<=r["observed_at"]<=t0]
            counts=[int(frames[t0][k])-int(frames[t0-seconds][k]) for k in ("up_arrivals","down_arrivals")]
            moving=sum(1 for r in records if r["velocity_mps"] and sum(v*v for v in r["velocity_mps"])>0.01)
            windows.append(dict(seconds=seconds,samples=len(records),active_cameras=len({r["camera_id"] for r in records}),
                                moving_samples=moving,actual_bidirectional_completions=counts))
        minimum=check_database(branch/"behavior.mmdb",t0,t0+cfg["horizon_s"])
        results.append(dict(history=name,public_sha256=digest(public),windows=windows,minimum_active=minimum,
                     qualifies=all(min(w["actual_bidirectional_completions"])>0 and w["moving_samples"]>0 for w in windows)))
        dump(folder/"progress.json",results)
    assert len({r["public_sha256"] for r in results})==len(reg["histories"])
    dump(folder/"audit.json",results)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    run(p.parse_args().out.resolve())
