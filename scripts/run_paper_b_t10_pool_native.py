"""Replay preassigned S0 samples with independent MassMotion orders and the incumbent action."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import msvcrt
from pathlib import Path
import sqlite3

from paper_b_pilot import ROOT
from run_paper_b_advance_commitments import native
from run_paper_b_bund_direction import load
from run_paper_b_t10_observation_pool import read_camera, sha, verify_pools, write


def replay(spec, out, workers):
    if workers < 1:
        raise ValueError("Workers must be positive")
    events = verify_pools(out)
    base = load(ROOT/spec["work_bank"]/"design.json")["physical_config"]
    raw = Path(spec["native_output"]).resolve()
    raw.mkdir(parents=True, exist_ok=True)
    tasks = [(name, ordinal, event["online"]["3"]["worlds"][ordinal]) for name,event in events.items()
             for ordinal in spec["native_ordinals"] if ordinal < len(event["online"]["3"]["worlds"])]
    def run(task):
        name, ordinal, w = task
        seed = spec["native_seed_start"]+100*int(name[1:])+ordinal
        cfg = dict(base, seed=seed, postcutoff_order_seed=seed+100000,
                   history_requests_per_side_s=0, history_rates_per_side=w["history_rates"],
                   world_requests_per_s={"sample":w["intent_rates"]}, remaining_dwell_s={"sample":w["dwell_s"]},
                   admission_capacity_per_s={"baseline":base["admission_capacity_per_s"]["baseline"]})
        folder = raw/name/str(ordinal)
        receipt = out/"native_receipts"/name/f"{ordinal}.json"
        if folder.exists() and not (folder/"summary.json").exists():
            if receipt.exists():
                raise ValueError("A verified native archive is missing its summary")
            relative = folder.resolve().relative_to(raw)
            if relative.parts != (name,str(ordinal)):
                raise ValueError("Unexpected native path")
            backup = raw/"interrupted"/datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")/relative
            backup.parent.mkdir(parents=True)
            folder.rename(backup)
        history = native(folder, cfg)
        summary = load(folder/"summary.json")[0]
        _, values, camera_hash = read_camera(folder/"public_positions.csv.gz", base["cutoff_s"])
        db = folder/"sample/baseline/result.mmdb"
        with sqlite3.connect(db.resolve().as_uri()+"?mode=ro", uri=True) as conn:
            minimum, frames = conn.execute("select min(PopulationCount),count(*) from Population").fetchone()
        if (history != camera_hash or not summary["success"] or min(minimum,summary["min_active"])<=5000
                or frames!=cfg["cutoff_s"]+cfg["evaluation_s"] or db.stat().st_mtime_ns<=(out/"pool_seal.json").stat().st_mtime_ns):
            raise ValueError("Unmatched native history, population or observation window")
        write(receipt, dict(event=name, ordinal=ordinal, seed=seed, history_digest=w["history_digest"],
                            effective_config_sha256=sha(folder/"effective_config.json"), public=values, camera_sha256=history,
                            database_sha256=sha(db), database=str(db), frames=frames, minimum_population=minimum,
                            baseline_queue_peak=summary["peak_queue"], native_summary_sha256=sha(folder/"summary.json")))
        print("Verified native", name, ordinal, "population",minimum,flush=True)
        return receipt
    with (out/"native.lock").open("a+b") as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        with ThreadPoolExecutor(max_workers=workers) as pool:
            files = list(pool.map(run,tasks))
        write(out/"native_seal.json", dict(pool_seal=sha(out/"pool_seal.json"),
              files={p.relative_to(out).as_posix():sha(p) for p in files}))
