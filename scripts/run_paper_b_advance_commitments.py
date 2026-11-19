"""Build the work bank, publish anonymous event packets, then run sealed reference actions."""
import argparse
import os
import subprocess
import sys
from pathlib import Path

from check_paper_b_baseline_t07 import sha
from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT, CONSOLE, dump
from probe_paper_b_history_transfer import features
from summarize_paper_b_bund_direction import command


SCRIPTS = ROOT / "scripts"
REG = ROOT / "config/paper_b_advance_commitments.json"


def sources():
    return {n:sha(SCRIPTS/n) for n in (Path(__file__).name,"run_paper_b_service_allocation.py",
            "paper_b_service_allocation_sdk.py","verify_paper_b_service_replays_sdk.py","probe_paper_b_history_transfer.py")}


def native(path, cfg):
    preset=path.parent/(path.name+"_preset.json")
    if not path.exists():
        dump(preset,cfg)
        subprocess.run([sys.executable,SCRIPTS/"run_paper_b_service_allocation.py",path,"--config",preset],check=True)
    assert load(path/"effective_config.json")==cfg
    result=load(path/"summary.json")
    assert len(result)==len(cfg["world_requests_per_s"])*len(cfg["admission_capacity_per_s"])
    if not (path/"replay_verification.json").exists():
        command([CONSOLE,"--project",CONSOLE.parent/"Examples/Journey_Simple.mm","--scriptfile",
                 SCRIPTS/"verify_paper_b_service_replays_sdk.py"],path/"reopen.log",
                dict(os.environ,PAPER_B_ALLOCATION_AUDIT=str(path)))
    replay=load(path/"replay_verification.json")
    assert replay["success"] and len(replay["branches"])==len(result)
    return replay["branches"][0]["public_archive_sha256"]


def prepare(out):
    reg=load(REG)
    db=(Path(reg["database_root"])/out.name).resolve()
    out.mkdir(parents=True,exist_ok=False)
    db.mkdir(parents=True,exist_ok=False)
    dump(out/"registration.json",reg)
    dump(out/"design_seal.json",dict(registration=sha(REG),base=sha(ROOT/reg["base"]),
         calibration=sha(ROOT/reg["public_calibration"]),runner=sources(),database_root=str(db)))


def run(out,phase):
    reg=load(out/"registration.json")
    seal=load(out/"design_seal.json")
    assert sha(out/"registration.json")==sha(REG) or load(REG)==reg
    assert sha(REG)==seal["registration"] and sha(ROOT/reg["base"])==seal["base"]
    assert sha(ROOT/reg["public_calibration"])==seal["calibration"] and seal["runner"]==sources()
    db=Path(seal["database_root"])
    if phase=="evaluate":
        from decide_paper_b_advance_commitments import verify
        verify(out)
    base=load(ROOT/reg["base"])
    assert list(base["admission_capacity_per_s"])==reg["actions"]
    assert (base["cutoff_s"],base["evaluation_s"],base["queue_limit_per_direction_people"])==(
            reg["cutoff_s"],reg["window_s"],reg["queue_limit"])
    total=reg["known_total_rate"]
    if phase=="work":
        worlds={str(i):[i,total-i] for i in reg["work_a_rates"]}
        cfg=dict(base,seed=reg["work_seed"],postcutoff_order_seed=reg["work_order"],history_requests_per_side_s=0,
                 history_rates_per_side=[2]*80,world_requests_per_s=worlds,remaining_dwell_s=dict.fromkeys(worlds,0))
        native(db/"work",cfg)
        # A work-cell reader requests one outcome at a time. Content hashes attest the frozen library.
        dump(out/"work_seal.json",{w:{a:sha(db/"work"/w/a/"frames.csv") for a in reg["actions"]} for w in worlds})
        return
    for index,h in enumerate(reg["tasks"]):
        levels=h["history"]
        cfg=dict(base,seed=h["seed"],postcutoff_order_seed=h["order"],history_requests_per_side_s=0,
                 history_rates_per_side=[n for n in levels for _ in range(20)])
        name=h["id"]
        bounds=reg["envelopes"][h["envelope"]]
        if phase=="publish":
            cfg.update(evaluation_s=1,internal_request_window_s=0,external_arrival_window_s=0,
                       world_requests_per_s={"probe":[0,0]},remaining_dwell_s={"probe":0},
                       admission_capacity_per_s={"baseline":[4,4]})
            directory=db/"probe"/name
            public_hash=native(directory,cfg)
            dump(out/"public"/(name+".json"),dict(issue_time=reg["cutoff_s"],available_at=reg["cutoff_s"],
                 confirmed_minimum_rates=bounds,total_scheduled_rate=total,local_features=features(directory/"public_positions.csv.gz"),
                 history_sha256=public_hash))
        elif phase=="evaluate":
            splits=[bounds[0],total-bounds[1]]
            cfg.update(world_requests_per_s={w:[n,total-n] for w,n in zip(("low","high"),splits)},
                       remaining_dwell_s=dict(zip(("low","high"),(4,16) if index<3 else (16,4))))
            directory=db/"reference"/name
            public_hash=native(directory,cfg)
            assert load(out/"public"/(name+".json"))["history_sha256"]==public_hash
            assert (out/"decision_seal.json").stat().st_mtime_ns <= (directory/"effective_config.json").stat().st_mtime_ns


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase",choices=["prepare","work","publish","evaluate"])
    p.add_argument("out",type=Path)
    args=p.parse_args()
    if args.phase=="prepare":
        prepare(args.out.resolve())
    else:
        run(args.out.resolve(),args.phase)
