"""Paper B Stage 2. Read-only replay, with no cache-fill or engine endpoint."""

from concurrent.futures import ProcessPoolExecutor
import gzip
import json
from pathlib import Path

from ..analysis.v4_panels import adapter_for, read_bank, restore_task
from ..methods.assessment.paper_b_v2.contracts import BranchOutcome
from ..provenance import sha, digest, freeze
from .track_a.phase3_core import plain, EXPECTED


def macro_for(item):
    row, cache = item
    task = restore_task(row)
    adapter = adapter_for(task.scene_id)
    signature = digest(row)
    out = cache / (signature + ".json.gz")
    if not out.exists():
        raw = []
        for w in task.pool:
            world = {}
            for a in task.actions:
                y = adapter.predict_macro(task, w, a)
                world[a] = [
                    float(y.margin),
                    float(y.J),
                    bool(y.effective),
                    dict(y.facility_margins),
                    y.conservation_margin_lower_bound,
                ]
            raw.append(world)
        blob = json.dumps(plain(raw), allow_nan=False, separators=(",", ":")).encode()
        with out.open("xb") as f:
            f.write(gzip.compress(blob, mtime=0))
    return signature, sha(out)


def get_macro(row, cache, size=None):
    t = restore_task(row, size)
    raw = json.loads(gzip.decompress((cache / (digest(row) + ".json.gz")).read_bytes()))
    return {
        w.world_id: {
            a: BranchOutcome(*vals[:4], conservation_margin_lower_bound=vals[4]) for a, vals in rr.items()
        }
        for w, rr in zip(t.pool, raw[:size], strict=True)
    }


def prepare(reference, preset, cache, workers):
    cache.mkdir(parents=True, exist_ok=True)
    tasks = {}
    for bank, h in preset["archive_sha256"].items():
        data = read_bank(reference, bank, h)
        for p in data["parts"]:
            for t in p["tasks"]:
                tasks[digest(t)] = t
    sources = Path(__file__).parents[1] / "methods/assessment/paper_b_v2/adapters"
    with ProcessPoolExecutor(max_workers=workers) as ex:
        signatures = dict(ex.map(macro_for, [(t, cache) for t in tasks.values()]))
    freeze(
        cache / "manifest.json",
        dict(
            archive=preset["archive_sha256"],
            macros=signatures,
            adapters={k: sha(sources / k) for k in ["fuzimiao.py", "itaewon.py", "bund.py"]},
        ),
    )
    return len(tasks)


def command(args, preset):
    if args.stage not in ("plan", "verify", "evaluate") or preset["simulation"] is not False:
        raise ValueError("Only plan, verify or evaluate on existing data")
    if any(
        getattr(args, k, None) is not None
        for k in ("assessment", "initializer", "policy", "config", "dispatch_config")
    ):
        raise ValueError("No overrides of the registered replay")
    if preset["source_freeze_sha256"] != EXPECTED or preset["budget"] != 32 or preset["tax"] != "Tax-S":
        raise ValueError("Invalid development snapshot")
    result = dict(native_runs=0, budget=32, banks=list(preset["archive_sha256"]))
    if args.stage == "plan":
        return result
    if args.reference is None or not args.reference.is_dir() or args.out is None:
        raise ValueError("Supply --reference and a separate --out")
    workers = args.workers or 1
    if workers < 1:
        raise ValueError("Invalid workers")
    cache = args.out / "public"
    result["public_tasks"] = prepare(args.reference, preset, cache, workers)
    if args.stage == "verify":
        return result
    return {**result, **evaluate(args, preset, workers, cache)}


def save_tables(tables, out):
    from io import StringIO
    import csv

    headers = {}
    for name, rows in tables.items():
        if not rows:
            continue
        if name == "traces":
            blob = gzip.compress(
                json.dumps(rows, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode(), mtime=0
            )
            path = out / "traces.json.gz"
        else:
            fields = list(dict.fromkeys(k for row in rows for k in row))
            text = StringIO(newline="")
            writer = csv.DictWriter(text, fieldnames=fields, lineterminator="\n")
            writer.writeheader()
            for row in rows:
                writer.writerow(
                    {
                        k: json.dumps(v, ensure_ascii=False, allow_nan=False)
                        if isinstance(v, (list, tuple, dict))
                        else v
                        for k, v in row.items()
                    }
                )
            path = out / (name + ".csv")
            blob = text.getvalue().encode("utf-8-sig")
        if path.exists() and path.read_bytes() != blob:
            raise ValueError(f"Output collision: {path}")
        if not path.exists():
            with path.open("xb") as f:
                f.write(blob)
        headers[path.name] = dict(rows=len(rows), sha256=sha(path))
    return headers


def evaluate(args, preset, workers, cache):
    from collections import defaultdict
    from ..analysis.v4_diagnostics import calibrate, one_history, paired_tables

    out = args.out / preset["id"]
    out.mkdir(parents=True, exist_ok=True)
    banks = {name: read_bank(args.reference, name, h) for name, h in preset["archive_sha256"].items()}
    tables = defaultdict(list)
    tables["calibration"], fit = calibrate(banks, cache, preset)
    freeze(out / "fit.json", fit)
    save_tables(tables, out)
    jobs = []
    for name, data in banks.items():
        if name.endswith("_cal"):
            continue
        for part in data["parts"]:
            for size in [None, 32] if len(part["tasks"][0]["pool"]) == 96 else [None]:
                jobs.append((name, part, size, cache, preset, fit))
    work = out / "parts"
    work.mkdir(exist_ok=True)
    package = Path(__file__).resolve().parents[1]
    code = {
        f: sha(package / f)
        for f in [
            "experiments/v4_replay.py",
            "analysis/v4_panels.py",
            "analysis/v4_diagnostics.py",
            "analysis/v4_closed.py",
            "analysis/v4_projection.py",
            "methods/assessment/paper_b_v2/physres_v4.py",
            "methods/assessment/paper_b_v2/rkhs_socp_v4.py",
            "methods/assessment/paper_b_v2/physres_v3.py",
            "methods/assessment/paper_b_v2/rkhs_socp.py",
            "analysis/paper_b_v2_multi_order.py",
            "evaluation/open_scene_metrics_v3.py",
            "methods/assessment/paper_b_v2/registry.py",
        ]
    }
    receipt = dict(
        preset=preset, native_runs=0, workers=workers, code=code, public_sha256=sha(cache / "manifest.json")
    )
    freeze(out / "execution.json", receipt)
    from concurrent.futures import as_completed

    with ProcessPoolExecutor(max_workers=workers) as ex:
        futures = {}
        for i, job in enumerate(jobs):
            piece = work / f"{i:03}.json.gz"
            if not piece.exists():
                futures[ex.submit(one_history, job)] = piece
        failures = []
        for future in as_completed(futures):
            path = futures[future]
            try:
                rows = plain(future.result())
                raw = json.dumps(rows, allow_nan=False, ensure_ascii=False, separators=(",", ":")).encode()
                with path.open("xb") as f:
                    f.write(gzip.compress(raw, mtime=0))
            except Exception as exc:
                import traceback

                failures.append(path.name)
                if len(failures) < 4:
                    traceback.print_exception(exc)
        if failures:
            raise ValueError(f"Unresolved development tasks {failures}")
    for i in range(len(jobs)):
        rows = json.loads(gzip.decompress((work / f"{i:03}.json.gz").read_bytes()))
        for k, v in rows.items():
            tables[k].extend(v)
    tables["summary"], tables["paired"] = paired_tables(tables["folds"], preset["variants"])
    results = save_tables(tables, out)
    freeze(out / "receipt.json", {**receipt, "files": results, "fit": fit})
    return dict(counts={k: len(v) for k, v in tables.items()}, output=str(out))
