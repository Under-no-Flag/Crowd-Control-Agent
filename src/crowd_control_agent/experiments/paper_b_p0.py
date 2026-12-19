"""P0. Read-only paid lookups on development panels followed by separate policy scoring."""

from concurrent.futures import ProcessPoolExecutor
import csv
import gzip
import json
from pathlib import Path
import platform

from ..analysis.paper_b_v2_multi_order import MultiOrderReplay
from ..analysis.v4_diagnostics import Public, pair_order
from ..analysis.v4_panels import blind_task, read_bank, restore_history, rotations
from ..evaluation.open_scene_metrics_v3 import Rule
from ..methods.assessment.paper_b_v2.contracts import BASELINE
from ..methods.assessment.paper_b_v2.registry import builtin_method_registry
from ..provenance import sha, read, digest, freeze
from .track_a.phase3_core import plain
from .v4_replay import get_macro, save_tables

PROTOCOL = "b2ed865d275fefd1b2a273f7d05301ec15defdfd06fd69315e02d749ddd8c04f"


def source_versions():
    pkg = Path(__file__).resolve().parents[1]
    files = [
        Path(__file__).resolve(),
        pkg / "cli.py",
        pkg / "experiments/v4_replay.py",
        pkg / "experiments/track_a/phase3_core.py",
        pkg / "evaluation/open_scene_metrics_v3.py",
    ]
    files += [
        pkg / "analysis" / f for f in ("v4_panels.py", "v4_diagnostics.py", "paper_b_v2_multi_order.py")
    ]
    files += sorted((pkg / "methods/assessment/paper_b_v2").rglob("*.py"))
    return {str(p.relative_to(pkg)): sha(p) for p in files}


def verify(root, entries):
    for rel, expected in entries.items():
        if sha(root / rel) != expected:
            raise ValueError(f"Changed input: {rel}")


def inputs(args, p):
    verify(args.reference, p["cache"])
    cfg = read(args.workspace / "config/experiments/presets/paper_b_v4_replay.json")
    primary = read(args.workspace / "config/experiments/protocols/paper_b_primary_method_freeze.json")
    public = args.reference / "verified/public"
    previous = args.reference / "verified/paper_b_v4_replay"
    manifest = read(public / "manifest.json")
    if cfg["archive_sha256"] != manifest["archive"] or cfg["budget"] != p["budget"]:
        raise ValueError("Stage 2 protocol mismatch")
    banks = {k: read_bank(args.reference / "source", k, cfg["archive_sha256"][k]) for k in p["banks"]}
    keys = {digest(t) for bank in banks.values() for row in bank["parts"] for t in row["tasks"]}
    verify(public, {k + ".json.gz": manifest["macros"][k] for k in keys})
    fit = read(previous / "fit.json")
    jobs = []
    for bank, archive in banks.items():
        for part in archive["parts"]:
            sizes = (32, 96) if len(part["tasks"][0]["pool"]) == 96 else (None,)
            for size in sizes:
                jobs.append((bank, part, size, public, cfg, fit, primary, p["methods"]))
    return jobs, previous, {k: cfg["archive_sha256"][k] for k in banks}, len(keys)


def policy(label, reg, h, macro, orders, cfg, rule, radius, primary):
    search, review, test = orders
    backend = MultiOrderReplay(h, search, review, test)
    t = blind_task(backend.fold_task(cfg["budget"]))
    public = Public(t, macro)
    if label == "v3-hier":
        ref = primary["primary_method"]
        key, opts = ref["method_id"], ref["settings"]
    elif label == "v2.2":
        ref = primary["fixed_references_and_ablations"]["Ours-v2.2"]
        # Keep a single search stream when both independent reviews are present.
        key, opts = ref["method_id"], dict(ref["settings"], confirmation_reps=len(review))
    else:
        key = cfg["method_id"]
        opts = dict(
            variant=label,
            soft=cfg["soft"],
            rule=rule,
            calibrated=radius,
            focus_after=cfg["focus_after"],
            focus_share=cfg["focus_share"],
        )
    result = reg.run_method(key, t, public, backend, **opts)
    audit = backend.audit(result)
    calls = backend.calls
    cut = audit["search_order_queries"]
    if (
        len(calls) != len(set(calls))
        or len(calls) != result.queries_used
        or len(calls) > t.budget
        or audit["eval_order_leaks"]
        or audit["confirmation_independent"] is False
        or any((j < cut) != (seed == backend.search_seed) for j, (_, _, seed) in enumerate(calls))
    ):
        raise ValueError(f"Stream or price error for {label}")
    rect = result.conditional_thresholds
    act = rect["action"] if rect else result.action
    worlds = list(rect["covered_world_ids"]) if rect else (list(macro) if act != BASELINE else [])
    if (
        len(worlds) != len(set(worlds))
        or not set(worlds) <= set(macro)
        or act not in t.actions
        or bool(worlds) != (act != BASELINE)
        or (rect and len(worlds) / len(macro) < t.tau_cond)
    ):
        raise ValueError("Invalid delivery")
    return dict(
        action=act,
        ids=worlds,
        conditional=bool(rect),
        box=rect,
        grade=result.diagnostics.get("grade"),
        method_id=key,
        settings=opts,
        search_q=cut,
        confirm_q=len(calls) - cut,
        eval_leaks=audit["eval_order_leaks"],
        calls=calls,
    )


def measure(out):
    if out.missing:
        return dict(J=out.cost, WES=None, duration=None, events=None, gaps=sorted(out.missing))
    return dict(
        J=out.cost,
        WES=out.wes,
        duration=max((x[1] for x in out.events.values()), default=0.0),
        events=len(out.events),
        gaps=[],
    )


def history(job):
    bank, part, size, cache, cfg, fit, primary, methods = job
    h = restore_history(bank, part, size)
    reg = builtin_method_registry(include_v22=True, include_v3=True, include_v4=True)
    t = h.task
    radii = fit.get(t.scene_id, {})
    radius = radii.get(t.history_id, radii.get("all", 2.0))
    rule = Rule(**cfg["thresholds"])
    count = len(h.native_seeds)
    rows = []
    for r in cfg["confirmation"]:
        if count == 3 and r == 2:
            continue
        for orders in rotations(count, r):
            s, c, e = orders
            macro = get_macro(part["tasks"][s if h.order_tasks else 0], cache, size)
            decisions = {
                label: policy(label, reg, h, macro, orders, cfg, rule, radius, primary) for label in methods
            }
            # All five decisions are fixed before retrieving any evaluation cells.
            held = [h.outcomes[i] for i in e]
            options = {}
            for w in macro:
                row = {}
                for a in t.actions[1:]:
                    pair = pair_order(t, w, a, held, cfg["soft"])
                    grade, reason = pair.classify(rule)
                    row[a] = dict(**measure(pair.action), grade=grade, harm=pair.harm, reasons=reason)
                    if BASELINE not in row:
                        row[BASELINE] = dict(**measure(pair.baseline), grade="u0", harm=False, reasons=())
                options[w] = row
            rows.append(
                dict(
                    bank=bank,
                    track=h.track,
                    history=t.history_id,
                    n=len(macro),
                    confirm=r,
                    search=s,
                    review_orders=c,
                    eval_orders=e,
                    seeds=h.native_seeds,
                    decisions=decisions,
                    options=options,
                )
            )
    return plain(rows)


def crosscheck(rows, previous):
    with (previous / "folds.csv").open(encoding="utf-8-sig") as f:
        original = {
            (x["bank"], x["history"], int(x["n"]), int(x["confirm"]), int(x["search"])): x
            for x in csv.DictReader(f)
            if x["variant"] == "A0" and x["bank"] in {r["bank"] for r in rows}
        }
    for r in rows:
        key = tuple(r[k] for k in ("bank", "history", "n", "confirm", "search"))
        base = original.pop(key)
        now = r["decisions"]["v3-hier"]
        if (
            int(base["search_q"]) != now["search_q"]
            or int(base["confirm_q"]) != now["confirm_q"]
            or set(json.loads(base["ids"])) != set(now["ids"])
            or base["decision"] != now["action"]
        ):
            raise ValueError(f"v3-hier replay differs: {key} {base['decision']} {now['action']}")
    if original:
        raise ValueError("Incomplete A0 comparison")


def command(args, preset):
    if digest(preset) != PROTOCOL or args.stage not in ("plan", "verify", "evaluate", "score"):
        raise ValueError("P0 only accepts the registered offline protocol and plan/verify/evaluate/score")
    if any(
        getattr(args, k, None) is not None
        for k in ("assessment", "initializer", "policy", "config", "dispatch_config", "frozen_workspace")
    ):
        raise ValueError("No overrides for the offline comparison")
    verify(args.workspace, preset["inputs"])
    result = dict(native_runs=0, budget=preset["budget"], methods=preset["methods"])
    if args.stage == "plan":
        return {**result, "banks": preset["banks"], "comparison": preset["comparison"]}
    if not args.reference or not args.reference.is_dir() or (args.workers is not None and args.workers < 1):
        raise ValueError("Provide --reference and a positive worker count")
    if args.stage != "verify" and (not args.out or args.out.resolve() == args.reference.resolve()):
        raise ValueError("Provide a separate --out")
    if args.stage == "score":
        from ..analysis.paper_b_p0 import analyze

        receipt = read(args.reference / "replay.json")
        path = args.reference / "traces.json.gz"
        if receipt["protocol"] != preset or receipt["traces"]["sha256"] != sha(path):
            raise ValueError("Replay inputs differ")
        rows = json.loads(gzip.decompress(path.read_bytes()))
        if len(rows) != receipt["traces"]["rows"] or len(rows) != 134:
            raise ValueError("Incomplete rotations")
        tables = analyze(rows, preset, args.workspace)
        args.out.mkdir(parents=True, exist_ok=True)
        files = save_tables(tables, args.out)
        freeze(
            args.out / "scoring.json",
            dict(
                replay_sha256=sha(args.reference / "replay.json"),
                code_sha256=sha(Path(__file__).parents[1] / "analysis/paper_b_p0.py"),
                files=files,
                native_runs=0,
            ),
        )
        return {**result, "tables": {k: v["rows"] for k, v in files.items()}}
    jobs, previous, banks, tasks = inputs(args, preset)
    result.update(jobs=len(jobs), public_tasks=tasks)
    if args.stage == "verify":
        return result
    args.out.mkdir(parents=True, exist_ok=True)
    versions = source_versions()
    with ProcessPoolExecutor(max_workers=args.workers or 1) as pool:
        rows = [r for batch in pool.map(history, jobs) for r in batch]
    crosscheck(rows, previous)
    if versions != source_versions() or len(rows) != 134:
        raise ValueError("Changed code or incomplete replay")
    files = save_tables({"traces": rows}, args.out)
    freeze(
        args.out / "replay.json",
        dict(
            protocol=preset,
            sources=versions,
            banks=banks,
            python=platform.python_version(),
            native_runs=0,
            workers=args.workers or 1,
            v3_exact_deliveries=len(rows),
            traces=files["traces.json.gz"],
        ),
    )
    return {**result, "folds": len(rows), "policies": len(rows) * len(preset["methods"])}
