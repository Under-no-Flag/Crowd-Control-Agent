"""Inventory the four linked experiments and check the scope of every scored endpoint."""
import argparse
import csv
import sqlite3
from pathlib import Path

from check_paper_b_baseline_t07 import sha
from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT,dump


def seal(base):
    transfer=base/"transfer_actions_20261118_v1"
    dynamic=base/"dynamic_pairs_20261118_v1"
    field=base/"field_holdout_20261118_v1"
    cadence=base/"camera_cadence_20261118_v1"
    history=load(dynamic/"pair_audit.json")
    truth=load(transfer/"new_evaluator_cells.json")
    study=load(transfer/"registration.json")
    runs=[r for h in truth.values() for w in h.values() for r in w.values()]
    assert len(history)==2 and len(truth)==4 and len(runs)==24
    archive_minimum=min([r["minimum"] for r in runs]+[h["minimum_active"][1] for h in history])
    state_minima=[]
    for branch in (transfer/"evaluation").glob("*/*/*/native.json"):
        with (branch.parent/"frames.csv").open() as f:
            frames=list(csv.DictReader(f))
        states=[int(r["active"]) for r in frames]
        native=load(branch)
        assert min(states)==native["min_active"] and len(states)==141
        with sqlite3.connect((branch.parent/"result.mmdb").resolve().as_uri()+"?mode=ro",uri=True) as db:
            end=dict(db.execute("select EndState,count(*) from AgentInfo group by EndState"))
            assert end=={0:states[-1],1:sum(native["completions"])}
        state_minima.append(min(states))
    assert len(state_minima)==len(runs)
    minimum=min(archive_minimum,*state_minima)
    assert minimum>5000
    scores=load(transfer/"scores.json")
    assert len(scores)==len(truth)*len(study["methods"])*len(study["world_budgets"])*len(study["arms"])
    curves=load(transfer/"coverage/curves.json")
    assert sum(r["chosen"] for r in curves)==len(study["methods"])*len(study["world_budgets"])
    assert all(r["risk"] is None for r in curves if not r["direct"])
    assert all(r["action_world_rows"]==24 for r in load(transfer/"action_claims_summary.json"))
    verification=load(field/"verification.json")
    assert verification["verified_day_extracts"]==12 and verification["checked_method_errors"]==1152
    assert len(load(cadence/"scores.json"))==12
    manifest=transfer/"round_manifest_v2.json"
    files={}
    for directory in [transfer,dynamic,field,cadence]:
        for path in sorted(directory.rglob("*")):
            if path.is_file() and path!=manifest:
                files[path.relative_to(base).as_posix()]=sha(path)
    source_files = [
        "scripts/"+name+".py" for name in
        ("experiment_paper_b_transfer_actions","experiment_paper_b_field_holdout","verify_paper_b_field_holdout",
         "run_paper_b_dynamic_history_pairs","experiment_paper_b_camera_cadence","calibrate_paper_b_transfer_coverage",
         "audit_paper_b_transfer_admissibility","plot_paper_b_transfer_coverage","seal_paper_b_transfer_round",
         "experiment_paper_b_baselines","paper_b_baseline_decisions","probe_paper_b_history_transfer",
         "build_paper_b_field_days","verify_paper_b_service_replays_sdk")]
    source_files.extend("config/"+name+".json" for name in ("paper_b_transfer_action_pairs","paper_b_transfer_coverage",
                        "paper_b_dynamic_history_pairs","paper_b_camera_cadence","paper_b_field_baseline_holdout"))
    result=dict(scope="development action transfer, fixed-policy Bund, external reporting cadence and field measurement holdout",
                native_new=26,minimum_active=minimum,population_table_minimum=archive_minimum,
                anonymous_histories=4,anonymous_seed_clusters=2,
                formal_T10_tasks=0,formal_T11_tasks=0,field_dates=12,field_control_effects=None,
                scored_method_budget_arm_histories=len(scores),coverage_rows=len(curves),files_sha256=files,
                code_and_protocol_sha256={name:sha(ROOT/name) for name in source_files})
    if manifest.exists():
        if load(manifest)!=result:
            raise ValueError("Previously sealed contents changed")
    else:
        dump(manifest,result)
    print(f"verified {len(files)} files; {len(runs)+len(history)} new native runs, minimum {minimum}")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("base",type=Path)
    seal(p.parse_args().base.resolve())
