"""Generate alternative prior histories and certify development simulators against public O2."""
import argparse
import csv
import gzip
import hashlib
import os
import struct
import subprocess
import sys
from pathlib import Path

from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT, CONSOLE, dump
from summarize_paper_b_bund_direction import command


def prior(out):
    spec=load(ROOT/"config/paper_b_baseline_history_ablation.json")
    cfg=load(out/"presets/L1_work.json")
    assert cfg["history_requests_per_side_s"]==spec["candidate_warmup_requests_per_side_s"][1]
    cfg["history_requests_per_side_s"]=spec["candidate_warmup_requests_per_side_s"][0]
    path=out/"presets/L1_alternative_history.json"
    dump(path,cfg)
    dump(out/"history_ablation.json",spec)
    subprocess.run([sys.executable,ROOT/"scripts/run_paper_b_service_allocation.py",out/"prior/L1","--config",path],check=True)


def certify(out, path, layer):
    bank=ROOT/load(out/"registration.json")["scene_bank"]
    contract=load(bank/layer/"public/contract.json")
    ref=hashlib.sha256()
    with gzip.open(bank/layer/"public/O2_tracks.csv.gz","rt",newline="") as f:
        for r in csv.DictReader(f):
            sec=int(r["available_second"])
            assert contract["start_s"]<=sec<=contract["issue_s"]
            ref.update(struct.pack("<iIdd",sec,int(r["track"]),float(r["x_m"]),float(r["z_m"])))
    command([CONSOLE,"--project",CONSOLE.parent/"Examples/Journey_Simple.mm","--scriptfile",
             ROOT/"scripts/verify_paper_b_service_replays_sdk.py"],path/"replay_check.log",
            dict(os.environ,PAPER_B_ALLOCATION_AUDIT=str(path)))
    audit=load(path/"replay_verification.json")
    assert audit["success"] and len(audit["branches"])==len(load(path/"summary.json"))
    hashes={r["public_archive_sha256"] for r in audit["branches"]}
    assert len(hashes)==1
    dump(path/"public_history_certificate.json",dict(accepted=ref.hexdigest() in hashes,
         public_reference_sha256=ref.hexdigest(),candidate_sha256=sorted(hashes),checked=len(audit["branches"])))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    p.add_argument("operation",choices=["prior","certify"])
    p.add_argument("--branch",choices=["work/L1","work/L2","prior/L1","evaluation/L1","evaluation/L2"])
    args=p.parse_args()
    out=args.out.resolve()
    if args.operation=="prior":
        prior(out)
    else:
        if not args.branch:
            p.error("certify needs --branch")
        path=out/args.branch
        certify(out,path,path.name)
