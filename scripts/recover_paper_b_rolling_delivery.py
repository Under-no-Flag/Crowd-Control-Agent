"""Recover the single pre-database F01 startup failure without rerunning its siblings."""
import argparse
import csv
from pathlib import Path

from check_paper_b_baseline_t07 import sha
from experiment_paper_b_baselines import load
from paper_b_pilot import dump
from run_paper_b_rolling_delivery import native,verify
from run_paper_b_service_allocation import branch


def summary_row(event,cfg,w,p):
    b=event/w/p
    raw=load(b/"native.json")
    assert raw["success"] and not raw["issues"] and load(b/"process.json")["exit_code"]==0
    with (b/"frames.csv").open(newline="") as f:
        rows=[{k:int(v) for k,v in r.items()} for r in csv.DictReader(f)]
    last=rows[-1]
    limit=cfg["queue_limit_per_direction_people"]
    peaks=[max(r["q_a"],r["q_b"]) for r in rows]
    return dict(world=w,measure=p,**raw,peak_any_strip=max(max(r["strip_a"],r["strip_b"]) for r in rows),
                queued_outside_peak=max(r["queued_outside_strip"] for r in rows),final_approaching=last["approaching"],
                peak_queue=max(peaks),overflow_seconds=sum(v>limit for v in peaks[1:]),
                exposure_person_s=sum(max(0,r["q_a"]-limit)+max(0,r["q_b"]-limit) for r in rows[1:]),
                last_queue=last["q_a"]+last["q_b"],walking=last["walking"],
                peak_reception_cell=max(r["reception_cell_peak"] for r in rows),
                replay=str((b/"replay.mm").relative_to(event)))


def recover(out):
    _,cfgs,root=verify(out)
    d=(root/"F01").resolve()
    w,p="alternating","once_point"
    cfg=cfgs[d.name]
    assert cfg==load(d/"effective_config.json")
    manifest=load(d/"manifest.json")
    assert all(sha(d/k)==v for k,v in manifest["frozen_sha256"].items())
    comparison=root/"F02"
    assert [summary_row(comparison,cfgs["F02"],x,y) for x,y in manifest["scenarios"]]==load(comparison/"summary.json")
    bad=(d/w/p).resolve()
    archive=(root/"interrupted_attempts"/d.name/w/p).resolve()
    assert bad.is_relative_to(d) and archive.is_relative_to(root.resolve())
    if not archive.exists():
        assert {v.name for v in bad.iterdir()}=={"process.json","console.log"} and load(bad/"process.json")["exit_code"]!=0
        archive.parent.mkdir(parents=True,exist_ok=True)
        bad.rename(archive)
    if not bad.exists():
        branch(d,cfg,(w,p))
    rows=[summary_row(d,cfg,x,y) for x,y in manifest["scenarios"]]
    for key in ("history_sha256","full_history_sha256","public_rows"):
        assert len({r[key] for r in rows})==1
    dump(d/"summary.json",rows)
    native(d,cfg)
    dump(out/"recovery.json",dict(event=d.name,world=w,policy=p,prior_attempt=str(archive),
        archive_process=load(archive/"process.json"),successful_siblings_reused=len(rows)-1,
        schema_check=len(load(comparison/"summary.json")),verified_replay=sha(d/"replay_verification.json"),
        result=sha(bad/"result.mmdb")))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    recover(parser.parse_args().out.resolve())
