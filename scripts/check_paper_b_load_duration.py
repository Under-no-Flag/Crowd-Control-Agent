"""Extend the already scored matched-load controls to 200 s and verify their common 140 s prefix."""
import csv
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from build_paper_b_residual_bank import publish
from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT, sha
from run_paper_b_advance_commitments import native
from run_paper_b_residual_reference import independent_cells, make_native_config


def check(config):
    spec=load(config)
    parent=ROOT/spec["output"]
    out=ROOT/"artifacts/paper_b_baselines/residual_load_duration_20261123_v1"
    out.mkdir(parents=True,exist_ok=True)
    native_root=Path(spec["native_root"])
    root=native_root.with_name(out.name)
    base=load(ROOT/spec["bank"]/"design.json")["physical_config"]
    select=[e for e in spec["prospective"] if e["id"] in ("G01","G03")]
    if len(select)!=2:
        raise ValueError("Expected the matched high-load and partially known direction tasks")
    publish(out/"registration.json",dict(source_decisions=sha(parent/"decision_seal.json"),preset_sha=sha(config),
        source_reference=sha(parent/"reference.json"),horizon_s=200,events=[e["id"] for e in select],
        timing="Follow-up registered after the first 140 s results. Each fixed action stays active for 200 s.",
        code_sha=sha(Path(__file__))))
    def panel(event):
        h=event["id"]
        cfg=make_native_config(base,event,"reference")
        cfg["evaluation_s"]=200
        directory=root/h
        directory.parent.mkdir(parents=True,exist_ok=True)
        if native(directory,cfg)!=load(parent/"public.json")[h]["history"]:
            raise ValueError("Public history changed")
        long=independent_cells(directory,cfg)
        for w,cells in long.items():
            for a,c in cells.items():
                branch=directory/w/a
                original=native_root/"reference"/h/w/a/"frames.csv"
                with original.open(newline="") as prev,(branch/"frames.csv").open(newline="") as now:
                    short=list(csv.DictReader(prev))
                    extended=list(csv.DictReader(now))
                if len(short)!=141 or short!=extended[:len(short)]:
                    raise ValueError(f"Existing 140-second trajectory changed in {branch}")
                with sqlite3.connect((branch/"result.mmdb").resolve().as_uri()+"?mode=ro",uri=True) as db:
                    n,minimum=db.execute("SELECT COUNT(*),MIN(PopulationCount) FROM Population").fetchone()
                if n!=cfg["cutoff_s"]+200 or minimum<=5000:
                    raise ValueError("Whole-run population or frame coverage failed")
                c["database_minimum_population"]=minimum
                c["prefix_frames"]=len(short)
        return h,long
    with ThreadPoolExecutor(max_workers=2) as workers:
        result=dict(workers.map(panel,select))
    publish(out/"result.json",dict(registration_sha256=sha(out/"registration.json"),cells=result))
    print(out/"result.json",flush=True)


if __name__=="__main__":
    check(ROOT/"config/paper_b_residual_matched_load.json")
