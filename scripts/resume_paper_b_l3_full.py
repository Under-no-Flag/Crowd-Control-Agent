"""Resume the registered L3 study after interruption. Preserve failed outputs and flush verified branches."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from functools import lru_cache
import hashlib
import json
import msvcrt
import os
from pathlib import Path
import sqlite3

from audit_paper_b_l3_q1 import run as audit_q1
from evaluate_paper_b_l3_full import F, FULL, OUT, PANEL, ROOT, reference_prefix, verify
from paper_b_pilot import sha
from run_paper_b_bund_direction import load
from run_paper_b_l3_order_bank import native_source, prepare
from run_paper_b_l3_service_factorial import execute, read_cell, register
from score_paper_b_l3_full import run as score


NATIVE=Path(PANEL["native"]).resolve()


def sync_file(path):
    with path.open("r+b") as stream:
        os.fsync(stream.fileno())


def frozen_inventory(relative):
    phase=relative.parts[1] if relative.parts[0]=="full" else "factorial"
    if phase in ("search","confirmation"):
        return OUT/f"{phase}.json" if (OUT/"decision_seal.json").exists() else None
    path=OUT/f"{phase}_inventory.json"
    return path if path.exists() else None


@lru_cache(maxsize=4)
def database_hashes(inventory):
    data=load(inventory)
    rows=data if isinstance(data,list) else [v for matrix in data.values() for world in matrix.values() for v in world.values()]
    return {Path(r["database"]).resolve():r["sha256"] for r in rows}


def archive_outputs(branch, reason):
    relative=branch.resolve().relative_to(NATIVE)
    if relative.parts[-2]!="reference" or relative.parts[-1] not in PANEL["actions"]:
        raise ValueError(f"Unexpected native output folder: {branch}")
    sealed=frozen_inventory(relative)
    if sealed:
        raise ValueError(f"Restore the original bytes for the branch protected by {sealed.name}: {relative}")
    stamp=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    backup=NATIVE/"interrupted"/stamp/relative
    backup.mkdir(parents=True)
    for p in branch.iterdir():
        if p.name!="run_config.json":
            if not p.is_file() or p.resolve().parent!=branch.resolve():
                raise ValueError(f"Unexpected branch output: {p}")
            p.rename(backup/p.name)
    checkpoint=F/"checkpoints"/relative/"verified.json"
    if checkpoint.exists():
        previous=F/"interrupted_checkpoints"/stamp/relative/"verified.json"
        previous.parent.mkdir(parents=True)
        checkpoint.rename(previous)
    (backup/"recovery_reason.txt").write_text(str(reason),encoding="utf8")


def verify_branch(branch,history):
    if load(branch/"process_report.json")["exit_code"]!=0:
        raise ValueError("Unsuccessful process receipt")
    cell=read_cell(branch,reference_prefix(history),branch.name,dict(horizon=FULL["horizon_s"],switch=FULL["switch_person_s"]))
    db=branch/"behavior.mmdb"
    with sqlite3.connect(db.resolve().as_uri()+"?mode=ro",uri=True) as con:
        if con.execute("pragma quick_check").fetchone()!=("ok",):
            raise ValueError("Native database integrity check failed")
    replay=branch/"bund_behavior_replay.mm"
    if not replay.is_file() or replay.stat().st_size==0:
        raise ValueError("Missing native replay")
    return cell


def check_task(task):
    folder,path=task
    branch=path.parent
    rel=branch.resolve().relative_to(NATIVE)
    history=rel.parts[2] if rel.parts[0]=="full" else rel.parts[0]
    receipt=branch/"process_report.json"
    frozen=frozen_inventory(rel)
    if frozen and not receipt.is_file():
        raise ValueError(f"Missing original native receipt for {rel} in {frozen.name}")
    if receipt.exists():
        try:
            cell=verify_branch(branch,history)
        except (OSError,ValueError,TypeError,KeyError,sqlite3.DatabaseError) as exc:
            archive_outputs(branch,exc)
        else:
            if frozen and database_hashes(frozen).get((branch/"behavior.mmdb").resolve())!=cell["sha256"]:
                raise ValueError(f"Native database differs from {frozen.name}: {rel}")
            return save_checkpoint(branch,rel,cell,"reused")
    elif (F/"checkpoints"/rel/"verified.json").exists() or any(p.name!="run_config.json" for p in branch.iterdir()):
        archive_outputs(branch,"No completed process receipt after interruption")
    execute((folder,path))
    cell=verify_branch(branch,history)
    return save_checkpoint(branch,rel,cell,"ran")


def save_checkpoint(branch,rel,cell,state):
    files=["frames.csv","trajectories.csv","bund_behavior_replay.mm","behavior.mmdb","run_report.json","process_report.json"]
    for name in files:
        sync_file(branch/name)
    record=dict(branch=rel.as_posix(),minimum_population=cell["minimum"],files={
        name:(cell["sha256"] if name=="behavior.mmdb" else sha(branch/name)) for name in files})
    dest=F/"checkpoints"/rel/"verified.json"
    dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.is_file() and load(dest)!=record:
        raise ValueError(f"Verified branch no longer matches its checkpoint: {rel}")
    if not dest.exists():
        tmp=dest.with_suffix(".tmp")
        tmp.write_text(json.dumps(record,indent=2),encoding="utf8")
        sync_file(tmp)
        os.replace(tmp,dest)
    print(state,rel.as_posix(),cell["minimum"],flush=True)


def run_tasks(tasks,workers):
    # Persist small inputs before starting the corresponding native processes.
    folders={d for d,_ in tasks}
    inputs={p for _,p in tasks}
    for d in folders:
        inputs.update([d/"effective_config.json",d/"geometry/visitors.json",d/"geometry/behavior_layout.json",
                       d/"source_snapshot/paper_b_bund_direction_sdk.py"])
    for path in inputs:
        sync_file(path)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(check_task,tasks))


def study(workers):
    verify(OUT/"design_seal.json")
    if not (OUT/"decision_seal.json").is_file():
        raise ValueError("Decision generation was retired; use the original code snapshot")
    verify(OUT/"decision_seal.json")
    registry=load(OUT/"evaluation_registration.json")
    if (registry["evaluator"]!=sha(ROOT/"scripts/score_paper_b_l3_full.py") or
            registry["design"]!=sha(OUT/"design_seal.json") or
            registry["native_source"]!=hashlib.sha256(native_source().encode("utf8")).hexdigest()):
        raise ValueError("Changed evaluator, design seal or registered native adapter")
    _,_,tasks=register()
    run_tasks(tasks,workers)
    run_tasks(prepare("work"),workers)
    verify(OUT/"decision_seal.json")
    for p in [OUT/"decision_seal.json",OUT/"decisions.json",OUT/"q1_decisions.json",OUT/"search.json",
              OUT/"confirmation.json",*(OUT/"traces").glob("*.json")]:
        sync_file(p)
    run_tasks(prepare("reference"),workers)
    for phase in ("reference","factorial"):
        score(phase)
        for result in ("inventory","mechanisms","scores"):
            sync_file(OUT/f"{phase}_{result}.json")
    audit_q1()
    for name in ("q1_inequality_audit.json", "issue_spatial_audit.json"):
        sync_file(OUT/name)
    print("All registered phases and the Q1 audit have been scored.",flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--workers",type=int,default=4)
    args=parser.parse_args()
    if args.workers<1:
        parser.error("workers must be positive")
    with (OUT/"resume.lock").open("a+b") as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        study(args.workers)
