"""Calibrate anonymous history matching on separate seeds, then evaluate frozen tolerances."""
import argparse
import csv
import gzip
import os
import subprocess
import sys
from pathlib import Path

from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT,CONSOLE,dump
from summarize_paper_b_bund_direction import command


def features(path):
    previous={}
    crossings=[0,0]
    counts={}
    with gzip.open(path,"rt",newline="") as f:
        for r in csv.DictReader(f):
            t=int(r["available_second"])
            z=float(r["z_m"])
            track=r["track"]
            old=previous.get(track)
            if old and old[0]==t-1:
                crossings[0]+=old[1]<0<=z
                crossings[1]+=old[1]>=0>z
            previous[track]=t,z
            counts[t]=counts.get(t,0)+1
    assert set(counts)==set(range(1,82))
    return [sum(counts.values())/len(counts),*crossings]


def extract(folder,rate,seed,base):
    d=folder/f"r{rate}_s{seed}"
    cfg=dict(base,seed=seed,history_requests_per_side_s=rate,evaluation_s=1,internal_request_window_s=0,
             external_arrival_window_s=0,world_requests_per_s={"probe":[0,0]},remaining_dwell_s={"probe":0},
             admission_capacity_per_s={"baseline":[4,4]})
    path=folder/"presets"/(d.name+".json")
    dump(path,cfg)
    subprocess.run([sys.executable,ROOT/"scripts/run_paper_b_service_allocation.py",d,"--config",path],check=True)
    command([CONSOLE,"--project",CONSOLE.parent/"Examples/Journey_Simple.mm","--scriptfile",
             ROOT/"scripts/verify_paper_b_service_replays_sdk.py"],d/"replay.log",dict(os.environ,PAPER_B_ALLOCATION_AUDIT=str(d)))
    audit=load(d/"replay_verification.json")
    assert audit["success"]
    return features(d/"public_positions.csv.gz"),audit["branches"][0]["public_archive_sha256"]


def run(out):
    cfg=load(ROOT/"config/paper_b_baseline_history_transfer.json")
    folder=out/"history_transfer"
    folder.mkdir(exist_ok=False)
    dump(folder/"registration.json",cfg)
    base=load(out/"presets/L1_work.json")
    rates=cfg["reference_warmup_rates"]
    centres={}
    hashes={}
    for rate,path in zip(rates,[out/"prior/L1",out/"work/L1"]):
        assert load(path/"effective_config.json")["history_requests_per_side_s"]==rate
        centres[rate]=features(path/"public_positions.csv.gz")
        hashes[rate]=load(path/"replay_verification.json")["branches"][0]["public_archive_sha256"]
    widths=[1.0]*3
    calibration=[]
    for rate in rates:
        for seed in cfg["calibration_seeds"]:
            values,_=extract(folder,rate,seed,base)
            calibration.append(dict(rate=rate,seed=seed,features=values))
            widths=[max(width,abs(a-b)) for width,a,b in zip(widths,values,centres[rate])]
    dump(folder/"frozen_tolerances.json",dict(centres=centres,widths=widths,calibration=calibration))
    validation=[]
    for rate in rates:
        for seed in cfg["validation_seeds"]:
            values,hash_value=extract(folder,rate,seed,base)
            accepted=[k for k,v in centres.items() if all(abs(a-b)<=w for a,b,w in zip(values,v,widths))]
            validation.append(dict(true_rate=rate,seed=seed,features=values,accepted=accepted,
                                   exact_accepted=[k for k,h in hashes.items() if h==hash_value]))
    dump(folder/"validation.json",validation)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path)
    run(p.parse_args().output.resolve())
