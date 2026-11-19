"""Certify the fixed-demand dwell twin against an archived public reference."""
import argparse
import csv
import hashlib
import os
from pathlib import Path

from paper_b_pilot import ROOT,CONSOLE,dump
from experiment_paper_b_baselines import load
from package_paper_b_scene_bank import check_database
from summarize_paper_b_bund_direction import command,restore_camera_rounding
from verify_paper_b_observation_contract import verify


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def frames(branch):
    with (branch/"frames.csv").open() as f:
        return [{k:int(v) for k,v in row.items()} for row in csv.DictReader(f)]


def check(out):
    ref=ROOT/load(out/"registration.json")["scene_bank"]/"L3"
    d=out/"T07"
    assert load(d/"native_closeout.json")["success"]
    cfg=load(d/"effective_config.json")
    paths=[Path(p).parent for p in load(d/"manifest.json")["branches"]]
    source=ref/"future_balanced/two_way"
    bundle=ref/"public/O3_bundle.json"
    visibility=load(ref/"visibility/report.json")
    assert verify(bundle)["passed"] and sha(bundle)==sha(source/"observation_bundle.json")
    assert visibility["camera_sha256"]==sha(ROOT/cfg["camera_config"])
    assert visibility["scene_sha256"]==sha(Path(visibility["scene"]))
    raw=sha(source/"trajectories.csv")
    restore_camera_rounding(d,paths,cfg)
    command([CONSOLE,"--project",CONSOLE.parent/"Examples/Journey_Simple.mm","--scriptfile",
             ROOT/"scripts/verify_paper_b_replays_sdk.py"],d/"replay_check.log",
             dict(os.environ,BUND_REPO=str(ROOT),PAPER_B_EXPERIMENT=str(d)))
    assert load(d/"replay_sdk_verification.json")["success"]
    baseline=frames(source)
    evidence=[]
    for b in paths:
        report=load(b/"run_report.json")
        assert report["success"] and load(b/"process_report.json")["exit_code"]==0
        assert report["history_sha256"]==load(source/"run_report.json")["history_sha256"]
        assert sha(b/"trajectories.csv")==raw
        rows=frames(b)
        assert len(rows)==len(baseline)
        changed=0
        for r,s in zip(rows,baseline):
            assert all(r[k]==s[k] for k in ("second","up_requests","down_requests"))
            assert r["up_requests"]+r["down_requests"]==r["up_arrivals"]+r["down_arrivals"]+r["unfinished_first_trips"]
            if r["second"]<=cfg["cutoff_s"]:
                assert r==s
            changed+=int(r!=s)
        delay=cfg["remaining_dwell_at_cutoff_s"][b.parent.name]
        assert report["deferred_requests"]==delay*sum(cfg["world_first_rates_up_down"][b.parent.name])
        assert delay or changed==0
        minimum=check_database(b/"behavior.mmdb",cfg["cutoff_s"],report["final_second"])
        points={r["second"]-cfg["cutoff_s"]:r["up_arrivals"]+r["down_arrivals"] for r in rows
                if r["second"]-cfg["cutoff_s"] in (0,95,190,200)}
        evidence.append(dict(world=b.parent.name,remaining_dwell_s=delay,changed_frames=changed,
             delayed=report["deferred_requests"],minimum_active=minimum,completions=points,
             unresolved=report["unresolved"],total_request_person_s=sum(r["unfinished_first_trips"] for r in rows if r["second"]>cfg["cutoff_s"])))
    dump(d/"paired_evidence.json",dict(public_input=str(bundle.relative_to(ROOT)),public_sha256=sha(bundle),
         exact_raw_camera_input_sha256=raw,camera_projection="identical source history, static geometry and cameras; archived projection reused",
         paired_worlds=evidence,controls=cfg["controls"],split="development"))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path)
    check(p.parse_args().output.resolve())
