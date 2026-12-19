"""Offline epsilon-constraint replay. Native and data-fetch paths are deliberately absent."""

from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
import sys
import gzip
import json
from pathlib import Path
from zipfile import ZipFile

from ..analysis.time_cost_projection import per_person
from ..analysis.v4_panels import restore_history, rotations
from ..evaluation.open_scene_metrics_v3 import Rule
from ..methods.assessment.paper_b_v2.registry import builtin_method_registry
from ..provenance import digest, freeze, read, sha
from . import time_weight_scan as weighted
from .paper_b_p0 import policy
from .track_a.phase3_core import plain
from .v4_replay import get_macro, save_tables

EXPECTED = "1b93d9c61a1aad5b232ba0cf20758cfeca9bfb4d3456db82c5d0804f113b06ad"


def passes(axis, level, delay, saving, tol):
    """Positive avoided exposure, inclusive threshold; both coordinates in s/person."""
    if axis == "time_cap":
        return saving > tol and delay <= level + tol
    if axis == "exposure_floor":
        return saving + tol >= level
    raise ValueError("Unknown physical contract")


def contract_rule(original, axis, disabled):
    # Pair.classify and the v4 acquisition expect finite ratios. For the time objective,
    # use a nonbinding guard; audit that it never binds. E strictly decreases under a cap.
    if axis not in ("time_cap", "exposure_floor"):
        raise ValueError("Unexpected constraint")
    ratio = 0 if axis == "time_cap" else disabled
    return replace(original, rescue=ratio, mitigation=ratio)


class PaidContract:
    """Expose the objective and admissibility flag only on charged outcomes.

    No branch can read the baseline for free. Physical flags in the frozen archive
    are never changed. Each method, order rotation and level gets a new instance.
    """

    def __init__(self, stream, axis, level, tol, disabled):
        self.stream = stream
        self.axis = axis
        self.level = level
        self.tol = tol
        self.disabled = disabled
        self.base = {}
        self.pairs = []

    def __call__(self, history_id, world, action, seed):
        key = world, seed
        if action != "u0" and key not in self.base:
            raise ValueError("Contract requires an already purchased u0 in the same order")
        y, (t, e, p) = self.stream(history_id, world, action, seed)
        if p:
            raise ValueError("Development contract expects zero terminal penalties")
        valid = True
        if action == "u0":
            self.base[key] = t, e
        else:
            tb, eb = self.base[key]
            if tb <= 0 or (t - tb) >= self.disabled * tb:
                raise ValueError("Nonbinding ratio not verified")
            delay, saving = t - tb, eb - e
            valid = passes(self.axis, self.level, delay, saving, self.tol)
            self.pairs.append((world, action, seed, delay, saving, valid, y.effective))
        return replace(y, J=e if self.axis == "time_cap" else t, effective=y.effective and valid)


class OnlineRegistry:
    """Bind the original five policies to the same priced experiment interface."""

    def __init__(self, registry, parts, axis, level, p):
        self.registry = registry
        self.parts = parts
        self.axis = axis
        self.level = level
        self.p = p

    def run_method(self, method_id, task, adapter, backend, **options):
        seeds = {s: i for i, s in enumerate(backend.history.native_seeds)}
        index = {w.world_id: i for i, w in enumerate(task.pool)}

        def stream(history_id, w, a, s):
            y = backend(history_id, w, a, s)  # rejects held-out orders before any lookup
            seed, values = self.parts[f"{seeds[s]}/{index[w]}"]
            if seed != s:
                raise ValueError("Wrong order for cost breakdown")
            return y, per_person(values[int(a[1:])], y.J)

        self.source = PaidContract(
            stream, self.axis, self.level, self.p["tolerance"], self.p["rescue_ratio_off"]
        )
        result = self.registry.run_method(method_id, task, adapter, self.source, **options)
        self.status = result.diagnostics.get("status", result.diagnostics.get("resolution_status"))
        return result


def constrained(job):
    bank, part, size, parts, axis, level, ref, cfg, fit, primary, p = job
    if axis == "weighted":
        data = weighted.replay((bank, part, size, parts, level, ref, p["methods"], cfg, fit, primary))
        for r in data:
            r["axis"], r["level"] = axis, r.pop("alpha")
        return data
    h = restore_history(bank, part, size)
    reg = builtin_method_registry(include_v22=True, include_v3=True, include_v4=True)
    rule = contract_rule(Rule(**cfg["thresholds"]), axis, p["rescue_ratio_off"])
    radii = fit.get(h.task.scene_id, {})
    radius = radii.get(h.task.history_id, radii.get("all", 2.0))
    count = len(h.native_seeds)
    rows = []
    for r in [1] if count == 3 else [1, 2]:
        for orders in rotations(count, r):
            s, c, e = orders
            macro = get_macro(part["tasks"][s if h.order_tasks else 0], ref / "public", size)
            if axis == "time_cap":
                macro = {w: {a: replace(y, J=0.0) for a, y in arms.items()} for w, arms in macro.items()}
            decisions = {}
            for m in p["methods"]:
                proxy = OnlineRegistry(reg, parts, axis, level, p)
                d = policy(m, proxy, h, macro, orders, cfg, rule, radius, primary)
                d.update(pairs=proxy.source.pairs, status=proxy.status)
                decisions[m] = d
            rows.append(
                dict(
                    axis=axis,
                    level=level,
                    bank=bank,
                    history=h.task.history_id,
                    n=size,
                    confirm=r,
                    search=s,
                    review_orders=c,
                    eval_orders=e,
                    decisions=decisions,
                )
            )
    return plain(rows)


def audit(rows, root, p):
    with ZipFile(root / p["reference_zip"]) as z:
        refs = json.loads(gzip.decompress(z.read("evidence/traces.json.gz")))
    ref = {(weighted.fold_id(row), row["alpha"]): row for row in refs}
    required = {
        (key, axis, level)
        for key, a in ref
        if a == 1
        for axis, levels in p["axes"].items()
        for level in levels
    }
    report = Counter()
    for row in rows:
        key, axis, level = weighted.fold_id(row), row["axis"], row["level"]
        if (key, axis, level) not in required:
            raise ValueError("Extra or repeated fold")
        required.remove((key, axis, level))
        orig = ref[key, level if axis == "weighted" else 1]
        if set(row["decisions"]) != set(p["methods"]) or any(
            row[k] != orig[k] for k in ("review_orders", "eval_orders")
        ):
            raise ValueError("Rotation changed")
        for m, d in row["decisions"].items():
            calls = list(map(tuple, d["calls"]))
            if (
                d["eval_leaks"]
                or len(calls) > p["budget"]
                or len(calls) != len(set(calls))
                or d["search_q"] + d["confirm_q"] != len(calls)
            ):
                raise ValueError("Incorrect billing or contamination")
            if axis == "weighted":
                if d != orig["decisions"][m]:
                    raise ValueError("Weighted replay differs from archived scan")
            else:
                pairs = d["pairs"]
                if [tuple(x[:3]) for x in pairs] != [q for q in calls if q[1] != "u0"]:
                    raise ValueError("Unaccounted intervention")
                reviews = set(calls[d["search_q"] :])
                checked = 0
                for w, a, s, t, e, valid, effect in pairs:
                    if valid != passes(axis, level, t, e, p["tolerance"]):
                        raise ValueError("Invalid admissibility")
                    if a == d["action"] and w in d["ids"]:
                        if (w, a, s) in reviews and valid and effect:
                            checked += 1
                        if not valid:
                            report["known_failed_pairs_covered"] += 1
                if d["ids"] and not checked:
                    raise ValueError("No independent supporting witness for intervention")
            report[axis] += 1
            report["max_queries"] = max(report["max_queries"], len(calls))
    if required or len(ref) != 504:
        raise ValueError("Incomplete constrained grid")
    return dict(report)


def command(args, preset):
    p = preset
    root = args.workspace
    if digest(p) != EXPECTED or sha(root / p["reference_zip"]) != p["reference_sha256"]:
        raise ValueError("Unregistered constrained replay")
    base = read(root / p["base"])
    one, cfg, primary = weighted.config(args, base)
    if (
        base["methods"] != p["methods"]
        or base["weights"] != p["axes"]["weighted"]
        or cfg["budget"] != p["budget"]
    ):
        raise ValueError("Mismatched reference protocol")
    info = dict(native_runs=0, methods=p["methods"], axes=p["axes"], budget=p["budget"])
    if args.stage == "plan":
        return info
    ref = args.reference
    panel, parts, banks, counts = weighted.load_inputs(ref, base, one, cfg)
    info["verified"] = counts
    if any(r[3] for k in banks for hid in parts[k].values() for s, arms in hid.values() for r in arms):
        raise ValueError("Unexpected terminal penalty in development panel")
    if args.stage == "verify":
        return info
    if args.out is None or args.out.resolve().is_relative_to(ref.resolve()):
        raise ValueError("Use a separate output location")
    out = args.out
    evidence = out / "evidence"
    version = {**weighted.dependencies(), "experiments/constrained_replay.py": sha(Path(__file__))}
    if args.stage == "collect":
        evidence.mkdir(parents=True, exist_ok=True)
        fit = read(ref / "fit.json")
        jobs = []
        for axis, levels in p["axes"].items():
            for level in levels:
                for bank, archive in banks.items():
                    for part in archive:
                        hid = part["tasks"][0]["history_id"]
                        for n in [32, 96] if bank == "fzm_p2_dev" else [12]:
                            jobs.append(
                                (bank, part, n, parts[bank][hid], axis, level, ref, cfg, fit, primary, p)
                            )
        workers = args.workers or 1
        rows = []
        with ProcessPoolExecutor(max_workers=workers) as pool:
            for i, batch in enumerate(pool.map(constrained, jobs), 1):
                rows.extend(batch)
                if i % 10 == 0:
                    print(f"Offline replay {i}/{len(jobs)}", file=sys.stderr, flush=True)
        report = audit(rows, root, p)
        if version != {**weighted.dependencies(), "experiments/constrained_replay.py": sha(Path(__file__))}:
            raise ValueError("Sources changed while running")
        files = save_tables({"traces": rows}, evidence)
        freeze(
            evidence / "replay.json",
            dict(code=version, preset=p, native_runs=0, files=files, workers=workers, audit=report),
        )
        return {**info, "audited": report}
    from ..analysis.constrained_replay import analyze

    meta = read(evidence / "replay.json")
    trace = evidence / "traces.json.gz"
    if meta["preset"] != p or meta["code"] != version or sha(trace) != meta["files"][trace.name]["sha256"]:
        raise ValueError("Unverified decisions")
    rows = json.loads(gzip.decompress(trace.read_bytes()))
    if audit(rows, root, p) != meta["audit"]:
        raise ValueError("Inconsistent audit")
    tables = analyze(rows, p, one, cfg, panel, parts, banks, root)
    scored = out / "scored"
    scored.mkdir(exist_ok=True)
    files = save_tables(tables, scored)
    freeze(
        scored / "run.json",
        dict(
            native_runs=0,
            files=files,
            replay=sha(evidence / "replay.json"),
            analysis=sha(Path(__file__).parents[1] / "analysis/constrained_replay.py"),
        ),
    )
    return {**info, "tables": {k: v["rows"] for k, v in files.items()}}
