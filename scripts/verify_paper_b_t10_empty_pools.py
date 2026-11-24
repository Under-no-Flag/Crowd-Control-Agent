"""Look for a native witness in each T10 pool that had none in its two fixed probes."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import msvcrt
from pathlib import Path
import sqlite3

from paper_b_observation_pool import ConsistencySet, HallHistory
from run_paper_b_advance_commitments import native
from run_paper_b_t10_observation_pool import PRESET, ROOT, load, read_camera, sha, verify_pools, write


def verify_world(event_name, ordinal, event, base, spec, model, directory, raw):
    arm = event["online"]["3"]
    world = arm["worlds"][ordinal]
    seed = spec["native_seed_start"] + 100 * int(event_name[1:]) + ordinal
    cfg = dict(base, seed=seed, postcutoff_order_seed=seed + 100000, history_requests_per_side_s=0,
               history_rates_per_side=world["history_rates"], world_requests_per_s={"sample": world["intent_rates"]},
               remaining_dwell_s={"sample": world["dwell_s"]},
               admission_capacity_per_s={"baseline": base["admission_capacity_per_s"]["baseline"]})
    folder = raw / event_name / str(ordinal)
    receipt = directory / "receipts" / event_name / f"{ordinal}.json"
    if folder.exists() and not (folder / "summary.json").is_file():
        relative = folder.resolve().relative_to(raw.resolve())
        if relative.parts != (event_name, str(ordinal)) or receipt.exists():
            raise ValueError("Unexpected or already verified interrupted native branch")
        backup = raw / "interrupted" / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ") / relative
        backup.parent.mkdir(parents=True, exist_ok=True)
        folder.rename(backup)
    digest = native(folder, cfg)
    summary = load(folder / "summary.json")[0]
    _, features, camera_hash = read_camera(folder / "public_positions.csv.gz", base["cutoff_s"])
    database = folder / "sample/baseline/result.mmdb"
    with sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True) as conn:
        minimum, frames = conn.execute("select min(PopulationCount), count(*) from Population").fetchone()
    if (digest != camera_hash or not summary["success"] or min(minimum, summary["min_active"]) <= 5000
            or frames != base["cutoff_s"] + base["evaluation_s"]
            or database.stat().st_mtime_ns <= (directory / "registration.json").stat().st_mtime_ns):
        raise ValueError("Invalid native witness execution")
    threshold = arm["lambda_effective"] * model.tau
    distance = model.distance(features, event["public"]["values"])
    passed = bool(distance <= threshold + 1e-8)
    write(receipt, dict(event=event_name, ordinal=ordinal, seed=seed, history_digest=world["history_digest"],
                        effective_config=sha(folder / "effective_config.json"), camera_sha256=digest, public=features,
                        database=str(database), database_sha256=sha(database), frames=frames, minimum_population=minimum,
                        distance=distance, threshold=threshold, passed=passed))
    print(event_name, ordinal, "passed" if passed else "missed", flush=True)
    return passed, sha(receipt)


def audit(phase, workers):
    if workers < 1:
        raise ValueError("Workers must be positive")
    spec = load(PRESET)
    out = ROOT / spec["output"]
    events = verify_pools(out)
    scores = load(out / "scores.json")
    if scores["pool_seal"] != sha(out / "pool_seal.json") or scores["native_seal"] != sha(out / "native_seal.json"):
        raise ValueError("Primary evidence does not match the frozen native sample")
    screened = {name: [r for r in scores["native"] if r["event"] == name] for name in sorted(events)}
    original = spec["native_ordinals"]
    if any(sorted(r["ordinal"] for r in rows) != sorted(original) for rows in screened.values()):
        raise ValueError("Primary screening is incomplete")
    selected = [name for name, rows in screened.items() if not any(r["compatible"] for r in rows)]
    directory = out / "witness_search"
    registration = directory / "registration.json"
    write(registration, dict(primary_scores=sha(out / "scores.json"), pool_seal=scores["pool_seal"],
                             source=sha(Path(__file__)), arm=3, selected=selected, primary_ordinals=original,
                             rule="Check the remaining frozen ordinals in ascending order. Stop separately on the first native pass or pool exhaustion. Same incumbent, seed rule and NROY threshold. Only existence is estimated."))
    if phase == "register":
        return
    base = load(ROOT / spec["work_bank"] / "design.json")["physical_config"]
    calibration = load(out / "calibration.json")
    hall = HallHistory(base, spec)
    hall.set_operator(calibration["beta"])
    model = ConsistencySet(hall, calibration["covariance"]["total"], 3, spec)
    raw = Path(spec["native_output"]) / "witness_search"

    def search(name):
        event = events[name]
        receipts = {}
        for ordinal in range(len(event["online"]["3"]["worlds"])):
            if ordinal in original:
                continue
            passed, digest = verify_world(name, ordinal, event, base, spec, model, directory, raw)
            receipts[str(ordinal)] = digest
            if passed:
                return name, dict(first_passing_ordinal=ordinal, additional=len(receipts), receipts=receipts)
        return name, dict(first_passing_ordinal=None, additional=len(receipts), receipts=receipts)

    with (directory / "witness.lock").open("a+b") as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        with ThreadPoolExecutor(max_workers=workers) as pool:
            result = dict(pool.map(search, selected))
        confirmed = {name for name, rows in screened.items() if any(r["compatible"] for r in rows)}
        confirmed.update(name for name, record in result.items() if record["first_passing_ordinal"] is not None)
        legacy_empty = {name for name in events if not events[name]["legacy_box"]["worlds"]}
        summary = dict(additional=sum(row["additional"] for row in result.values()), confirmed=len(confirmed),
                       formerly_empty_confirmed=len(confirmed & legacy_empty), exhausted=sorted(set(events) - confirmed))
        write(directory / "scores.json", dict(registration=sha(registration), summary=summary, per_event=result))
        print(summary, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["register", "run"])
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    audit(args.phase, args.workers)
