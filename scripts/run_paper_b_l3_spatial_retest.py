"""Freeze threshold-specific L3 decisions, replay unseen orders and score their native outcomes."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import file_digest
import json
import msvcrt
import os
from pathlib import Path
import shutil
import sqlite3
from statistics import mean
import subprocess

from decide_paper_b_branch_families import receipts
from evaluate_paper_b_l3_full import (
    A, ARCHIVE, BAND, Bank, CONSOLE, D, F, FULL, LIMIT, METHODS, OUT, PANEL, PROTO,
    RAW, READER, ROOT, SPEC, W, load, q1, reference_prefix, run_policy, verify,
)
from run_paper_b_l3_order_bank import native_source
from run_paper_b_l3_service_factorial import execute, read_cell
from score_paper_b_l3_spatial_retest import score


PRESET = ROOT / "config/paper_b_l3_spatial_retest.json"


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def save(path, data):
    if path.is_file():
        if load(path) != data:
            raise ValueError(f"Registered data changed: {path}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with tmp.open("w", encoding="utf8") as stream:
        json.dump(data, stream, indent=2, ensure_ascii=False, allow_nan=False)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(tmp, path)


def fingerprints(paths):
    return {str(p.resolve()): digest(p) for p in paths}


def frame_grid(cut):
    return list(range(cut + FULL["sample_step_s"] - 1, cut + FULL["horizon_s"], FULL["sample_step_s"]))


def prepare_inputs(spec, raw):
    orders = spec["reference_orders_by_history"]
    used = {*FULL["search_orders"], *FULL["confirmation_orders"], FULL["reference_order"]}
    if (set(orders) != set(FULL["prospective_histories"]) or len(set(orders.values())) != len(orders)
            or used.intersection(orders.values())):
        raise ValueError("New orders must be distinct and use the registered public histories")
    sources, tasks = [], []
    for history, order in orders.items():
        for world in W:
            old = RAW / "reference" / history / str(FULL["reference_order"]) / world
            folder = raw / history / str(order) / world
            cfg = load(old / "effective_config.json")
            if cfg["postcutoff_order"] != FULL["reference_order"]:
                raise ValueError("Unexpected reference template")
            save(folder / "effective_config.json", dict(cfg, postcutoff_order=order))
            sources.extend([folder / "effective_config.json", ROOT / cfg["source_project"]])
            for name in ("source_snapshot/paper_b_bund_direction_sdk.py", "geometry/visitors.json",
                         "geometry/behavior_layout.json"):
                src, dst = old / name, folder / name
                dst.parent.mkdir(parents=True, exist_ok=True)
                if not dst.exists():
                    shutil.copyfile(src, dst)
                if digest(src) != digest(dst):
                    raise ValueError(f"Native input changed: {dst}")
                sources.append(dst)
            if (folder / "source_snapshot/paper_b_bund_direction_sdk.py").read_text(encoding="utf8") != native_source():
                raise ValueError("Unregistered native adapter")
            for action in A:
                path = folder / "reference" / action / "run_config.json"
                save(path, dict(load(old / "reference" / action / path.name), output_dir=str(path.parent)))
                sources.append(path)
                tasks.append((history, world, action, folder, path))
    return sources, tasks


def register(spec, out, native_inputs):
    verify(OUT / "design_seal.json")
    verify(OUT / "decision_seal.json")
    dev = spec["development_comparator"]
    if (ROOT / spec["parent"] != SPEC or dev["history"] != FULL["coarse_calibration"] or dev["action"] != A[0]
            or dev["history"] == FULL["working_template"] or dev["history"] in spec["reference_orders_by_history"]
            or dev["statistic"] != "maximum_of_two_floor_cell_peaks_over_registered_horizon"):
        raise ValueError("Incompatible development comparator or parent protocol")
    base = ARCHIVE / dev["history"] / "reference" / dev["action"]
    db = base / "behavior.mmdb"
    db_hash = load(OUT / "coarse.json")["calibration"][A[0]]["database"]
    if digest(db) != db_hash:
        raise ValueError("Changed development native data")
    peaks_file = OUT / "floor_peaks" / (db_hash + ".json")
    peak_data = load(peaks_file)
    cut = load(base.parent.parent / "effective_config.json")["cutoff_s"]
    if (peak_data["source"] != db_hash or peak_data["cell_m"] != FULL["cell_m"] or peak_data["minimum"] <= 5000
            or [v[0] for v in peak_data["rows"]] != frame_grid(cut)):
        raise ValueError("Development measurement uses a different grid, population or time window")
    peak = max(max(row[1:3]) for row in peak_data["rows"])
    area = FULL["cell_m"] ** 2
    primary = spec["primary_nominal_density_people_m2"] * area
    limits = {primary, peak, *(d * area for d in spec["sensitivity_nominal_density_people_m2"]),
              *((peak * percent + 50) // 100 for percent in dev["sensitivity_percent"])}
    if LIMIT not in limits or primary <= LIMIT or any(type(x) is not int or x < 1 for x in limits):
        raise ValueError("Invalid thresholds or missing legacy control")
    scripts = [Path(__file__), READER, *(ROOT / "scripts" / n for n in (
        "score_paper_b_l3_spatial_retest.py", "audit_paper_b_l3_q1.py", "score_paper_b_branch_families.py",
        "decide_paper_b_branch_families.py", "run_paper_b_l3_service_factorial.py", "run_paper_b_bund_direction.py"))]
    sources = [PRESET, SPEC, peaks_file, *scripts, CONSOLE, OUT / "decision_seal.json", OUT / "design_seal.json",
               OUT / "coarse.json", F / "public.json", D / "policies.json", *native_inputs]
    effective = dict(spec=spec, parent=FULL, policies=PROTO, cell_area_m2=area, primary=primary, development=peak,
                     limits=sorted(limits), development_db=db_hash, development_peaks=digest(peaks_file),
                     work_support=FULL["working_template"], service_band_person_s=BAND,
                     base_commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                     sources=fingerprints(sources))
    # The source fingerprints remain authoritative if the working tree is committed after this run.
    if (out / "registration.json").exists():
        effective["base_commit"] = load(out / "registration.json")["base_commit"]
    save(out / "registration.json", effective)
    return effective


def decisions_at(limit, out):
    banks = []
    for phase in ("search", "confirmation"):
        native = load(OUT / (phase + ".json"))
        rows = {(r["world"], r["action"], r["replicate"]):
                dict(total_J=r["total_J"], g=[p-limit for p in r["peaks"]]) for r in native}
        if len(rows) != len(native) or any(r["g"] != [p-LIMIT for p in r["peaks"]] for r in native):
            raise ValueError("Duplicate native query or incorrect archived spatial margin")
        banks.append(Bank(rows))
    bank, final = banks
    previous_grid = load(OUT / "coarse.json")["grid"]
    grid = {w: {a: dict(J=v["J"], g=[g + (LIMIT-limit) for g in v["g"]]) for a, v in acts.items()}
            for w, acts in previous_grid.items()}
    settings = {k: v for k, v in PROTO["search"].items() if k != "method"}
    risk = dict(PROTO["risk"], queue_limit_people=limit)
    settings.update(epsilon_loss=BAND, z=risk["z"])
    design = dict(actions=A, worlds={"ready": dict(rates=[10, 10], dwell_s=0), "both": dict(rates=[12, 8], dwell_s=30)})
    proofs = {w: {a: [dict(certified_overflow=False) for _ in range(2)] for a in A} for w in W}
    table = {w: {a: dict(J=mean(final.query(w, a, i)["J"] for i in final.seeds),
                         g=[mean(final.query(w, a, i)["g"][j] for i in final.seeds) for j in (0, 1)]) for a in A} for w in W}
    rows, controlled, cache = [], [], {}
    folder = out / f"limit_{limit}"
    for p in load(D / "policies.json"):
        if p["method"] != "calibrated":
            continue
        worlds = W if FULL["working_template"] in p["pool"] else []
        for method in ("point", "unpaired", "paired"):
            controlled.append(dict(history=p["seed"], method=method, **q1(table, worlds, method)))
        for budget in PROTO["budgets"]:
            for method in METHODS:
                key = (bool(worlds), budget["name"], method)
                if key not in cache:
                    d, tr = run_policy(method, worlds, dict(booked=[8, 8]), design, grid, proofs,
                                       bank, final, settings, budget, risk)
                    calls = receipts(tr, bank, final, budget, method in ("rule", "point", "mean", "blackbox"))
                    trace = folder / "traces" / f"{int(bool(worlds))}_{budget['name']}_{method}.json"
                    save(trace, tr)
                    cache[key] = dict(method=method, budget=budget["name"], decision=d, calls=calls,
                                      trace=str(trace.relative_to(out)), digest=digest(trace))
                rows.append(dict(history=p["seed"], **cache[key]))
    if limit == LIMIT:
        for r, prior in zip(rows, load(OUT / "decisions.json"), strict=True):
            if any(r[k] != prior[k] for k in ("history", "method", "budget", "decision", "calls")):
                raise ValueError("Legacy decision or budget regression")
        if controlled != load(OUT / "q1_decisions.json"):
            raise ValueError("Legacy Q1 regression")
    result = dict(limit=limit, risk=risk, settings=settings, coarse=grid, decisions=rows, q1=controlled)
    path = folder / "policies.json"
    save(path, result)
    return path


def native_cell(task, out, raw):
    history, world, action, folder, path = task
    branch = path.parent
    checkpoint = out / "receipts" / history / world / (action + ".json")
    if (branch / "console.log").exists() and not (branch / "process_report.json").is_file() and not checkpoint.exists():
        # Preserve interrupted outputs and the frozen input for the resumed attempt.
        relative = branch.resolve().relative_to(raw.resolve())
        backup = raw / "interrupted" / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ") / relative
        backup.mkdir(parents=True)
        for f in branch.iterdir():
            if f.is_file() and f != path:
                f.rename(backup / f.name)
    execute((folder, path))
    cell = read_cell(branch, reference_prefix(history), action, dict(horizon=FULL["horizon_s"], switch=FULL["switch_person_s"]))
    db = branch / "behavior.mmdb"
    if db.stat().st_mtime_ns <= (out / "decision_seal.json").stat().st_mtime_ns:
        raise ValueError("New reference predates the sealed decisions")
    with sqlite3.connect(db.resolve().as_uri()+"?mode=ro", uri=True) as con:
        if con.execute("pragma quick_check").fetchone() != ("ok",):
            raise ValueError(f"Corrupt native database: {db}")
    files = [branch / name for name in ("process_report.json", "run_report.json", "trajectories.csv", "frames.csv", "bund_behavior_replay.mm")]
    if any(f.stat().st_size == 0 for f in files):
        raise ValueError("Incomplete native outputs")
    save(checkpoint, dict(database=cell["sha256"], files=fingerprints(files), minimum=cell["minimum"]))
    print("Verified", history, world, action, cell["minimum"], flush=True)
    return cell


def sample_new(cells, tasks, out):
    cache = out / "floor_peaks"
    cache.mkdir(exist_ok=True)
    requests, table = [], {}
    for (history, world, action, folder, _), c in zip(tasks, cells, strict=True):
        path = Path(c["database"])
        target = cache / (c["sha256"] + ".json")
        cfg = load(folder / "effective_config.json")
        frames = frame_grid(cfg["cutoff_s"])
        if not target.exists():
            changes = cache / (c["sha256"] + "_floor_changes.json")
            with sqlite3.connect(path.resolve().as_uri()+"?mode=ro", uri=True) as db:
                save(changes, [list(r) for r in db.execute("select AgentID,FirstFrame,CurrentFloor from CurrentFloorStatesRTree order by FirstFrame")])
            requests.append(dict(database=str(path), sha256=c["sha256"], frames=frames, cell_m=FULL["cell_m"],
                                 output=str(target), floor_changes=str(changes)))
        table[history, world, action] = (c, frames, target)
    if requests:
        req = cache / "request.json"
        req.write_text(json.dumps(requests), encoding="utf8")
        with (cache / "reader.log").open("ab") as log:
            subprocess.run([str(CONSOLE), "--project", str(CONSOLE.parent / "Examples/Journey_Simple.mm"), "--scriptfile", str(READER)],
                           cwd=cache, env=dict(os.environ, L3_FLOOR_PEAK_TASK=str(req)), stdout=log,
                           stderr=subprocess.STDOUT, creationflags=subprocess.CREATE_NO_WINDOW, check=True)
    inventory = {}
    for (history, world, action), (c, frames, target) in table.items():
        v = load(target)
        if (v["source"] != c["sha256"] or v["cell_m"] != FULL["cell_m"] or v["minimum"] != c["minimum"]
                or [r[0] for r in v["rows"]] != frames):
            raise ValueError(f"Invalid floor samples: {target}")
        cell = dict(c, total_J=c["J"] + FULL["terminal_s"] * c["pending"], peaks=[max(r[j] for r in v["rows"]) for j in (1, 2)])
        inventory.setdefault(history, {}).setdefault(world, {})[action] = cell
    save(out / "fresh_inventory.json", inventory)


def run(workers):
    spec = load(PRESET)
    out, raw = ROOT / spec["output"], Path(spec["native_root"])
    out.mkdir(parents=True, exist_ok=True)
    with (out / "resume.lock").open("a+b") as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        inputs, tasks = prepare_inputs(spec, raw)
        reg = register(spec, out, inputs)
        seal = out / "decision_seal.json"
        if not seal.is_file():
            if any((task[-1].parent / "console.log").exists() for task in tasks):
                raise ValueError("Reference outputs exist before decision freeze")
            results = [decisions_at(limit, out) for limit in reg["limits"]]
            save(seal, fingerprints([out / "registration.json", *results]))
        verify(seal)
        print("Sealed thresholds", reg["limits"], "absolute", reg["primary"], "development", reg["development"], flush=True)
        with ThreadPoolExecutor(max_workers=workers) as executor:
            futures = [executor.submit(native_cell, task, out, raw) for task in tasks]
            cells = [future.result() for future in futures]
        sample_new(cells, tasks, out)
        verify(seal)
        score(reg, out, save, digest)
        print("Finished scoring and native audit", out, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=3)
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("workers must be positive")
    run(args.workers)
