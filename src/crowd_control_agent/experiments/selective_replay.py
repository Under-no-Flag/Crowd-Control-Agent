"""Paired selective-intervention ablations. No simulator, remote or archive-fill code."""

from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
import gzip
import json
import lzma
import platform
from pathlib import Path
from zipfile import ZipFile

import clarabel
import numpy
import scipy

from ..analysis.v4_panels import restore_history, rotations
from ..evaluation.open_scene_metrics_v3 import Rule
from ..methods.assessment.paper_b_v2.registry import builtin_method_registry
from ..methods.assessment.paper_b_v2.selective import (
    FIXED_ID,
    PaidGrade,
    register_controls,
)
from ..provenance import digest, freeze, read, sha
from . import paper_b_p0 as base
from .constrained_replay import OnlineRegistry, contract_rule
from .time_weight_scan import fold_id, reprice
from .track_a.phase3_core import plain
from .v4_replay import get_macro, save_tables

EXPECTED = "aba10e86e1276f16f6ef170e1f569505a927b36c0f9ce53872e0f75485ef98cb"


def labels(p, arms):
    return (
        p["methods"]
        + ["fixed-" + a for a in arms[1:]]
        + ["uniform-" + str(s) for s in p["uniform_seeds"]]
    )


class Control:
    """Change the selected component only, sharing policy()'s billing and split checks."""

    def __init__(self, registry, name, rule, soft):
        self.registry, self.name = registry, name
        self.rule, self.soft = rule, soft
        self.grade = None

    def run_method(self, method_id, task, adapter, backend, **options):
        name = self.name
        if name.startswith("fixed-"):
            method_id = FIXED_ID
            options = dict(action=name[6:], soft=self.soft, rule=self.rule)
        elif name.startswith("uniform-"):
            options["uniform_seed"] = int(name.split("-")[1])
        elif name == "A4a-direct":
            options["direct_only"] = True
        elif name == "A4a-C1":
            options["rule"] = replace(self.rule, allow_relief=False)
        elif name.endswith(("-C1", "-C12")):
            method_id = "graded_v22" if name.startswith("v2.2") else "graded_v3"
            options.update(
                soft=self.soft,
                rule=replace(self.rule, allow_relief=name.endswith("-C12")),
            )
            self.grade = backend = PaidGrade(backend, task, options["rule"], self.soft)
        self.method_id, self.options = method_id, options
        result = self.registry.run_method(method_id, task, adapter, backend, **options)
        self.diag = {
            k: result.diagnostics[k]
            for k in (
                "status",
                "resolution_status",
                "attempts",
                "fit",
                "witnesses",
                "checks",
                "focused",
                "confirmation_checks",
            )
            if k in result.diagnostics
        }
        if result.diagnostics.get("proposals"):
            self.diag["proposals"] = result.diagnostics["proposals"]
        return result


def replay(job):
    bank, part, size, cache, cfg, fit, primary, p, raw, axis, level = job
    h = restore_history(bank, part, size)
    if axis == "weighted":
        h = reprice(h, raw, level)
    task = h.task
    rule = Rule(**cfg["thresholds"])
    if axis != "weighted":
        rule = contract_rule(rule, axis, p["rescue_ratio_off"])
    registry = builtin_method_registry(
        include_v22=True, include_v3=True, include_v4=True
    )
    register_controls(registry)
    rows = []
    count = len(h.native_seeds)
    for r in [1] if count == 3 else [1, 2]:
        for orders in rotations(count, r):
            s, c, e = orders
            macro = get_macro(part["tasks"][s if h.order_tasks else 0], cache, size)
            if axis == "time_cap":
                macro = {
                    w: {a: replace(y, J=0.0) for a, y in arms.items()}
                    for w, arms in macro.items()
                }
            decisions = {}
            for name in labels(p, task.actions):
                proxy = Control(registry, name, rule, cfg["soft"])
                reg = (
                    proxy
                    if axis == "weighted"
                    else OnlineRegistry(proxy, raw, axis, level, p)
                )
                label = next(
                    (m for m in ("v2.2", "v3-hier") if name.startswith(m)), "A4a"
                )
                d = base.policy(label, reg, h, macro, orders, cfg, rule, 2.0, primary)
                d.update(
                    settings=proxy.options,
                    method_id=proxy.method_id,
                    diagnostics=proxy.diag,
                )
                if proxy.grade:
                    d["graded"] = proxy.grade.log
                if axis != "weighted":
                    d["pairs"] = reg.source.pairs
                decisions[name] = d
            rows.append(
                plain(
                    dict(
                        bank=bank,
                        history=task.history_id,
                        n=size,
                        confirm=r,
                        search=s,
                        review_orders=c,
                        eval_orders=e,
                        axis=axis,
                        level=level,
                        seeds=h.native_seeds,
                        actions=task.actions,
                        decisions=decisions,
                    )
                )
            )
    return rows


def references(root, p):
    tab = {}
    for archive in ("prior", "constrained"):
        with ZipFile(root / p[archive]) as z:
            data = json.loads(gzip.decompress(z.read("evidence/traces.json.gz")))
        for row in data:
            axis, level = row.get("axis", "weighted"), row.get("level", 1)
            if [axis, level] not in p["banks"].get(row["bank"], []):
                continue
            # Prefer the earlier two-scene archive for original J.
            k = fold_id(row), axis, level
            tab.setdefault(k, row)
    return tab


def audit(rows, root, p):
    refs = references(root, p)
    summary = Counter()
    for row in rows:
        ref = refs.pop((fold_id(row), row["axis"], row["level"]))
        if any(ref[k] != row[k] for k in ("review_orders", "eval_orders")):
            raise ValueError("Changed roles")
        actual = row["decisions"]
        if set(actual) != set(labels(p, row["actions"])):
            raise ValueError("Incomplete treatment panel")
        seeds = row["seeds"]
        s = seeds[row["search"]]
        confirm = {seeds[i] for i in row["review_orders"]}
        if set(seeds[i] for i in row["eval_orders"]) & ({s} | confirm):
            raise ValueError("Contamination")
        for m, d in actual.items():
            calls = [tuple(k) for k in d["calls"]]
            cut = d["search_q"]
            if (
                len(calls) > p["budget"]
                or len(calls) != len(set(calls))
                or len(calls) != cut + d["confirm_q"]
                or d["eval_leaks"]
                or any(k[2] != s for k in calls[:cut])
                or any(k[2] not in confirm for k in calls[cut:])
            ):
                raise ValueError("Invalid ledger")
            if d["ids"] and not any(
                w in d["ids"] and a == d["action"] for w, a, _ in calls[cut:]
            ):
                raise ValueError("Missing independent witness")
            if m == "A4a-direct" and d["conditional"]:
                raise ValueError("Direct-only emitted a rectangle")
            if m.startswith("fixed-") and any(k[1] not in (m[6:], "u0") for k in calls):
                raise ValueError("Other arm in fixed gate")
            if m in ref["decisions"]:
                old = ref["decisions"][m]
                if any(
                    d[k] != old[k]
                    for k in ("calls", "ids", "action", "conditional", "box", "grade")
                ):
                    raise ValueError(f"Prior disagreement {fold_id(row)} {m}")
                summary["prior_decisions_matched"] += 1
            summary["decisions"] += 1
            summary["max_queries"] = max(summary["max_queries"], len(calls))
            summary["queries"] += len(calls)
    if refs:
        raise ValueError("Missing folds")
    return dict(summary, folds=len(rows), native_runs=0, eval_leaks=0)


def dependencies(root):
    hashes = base.source_versions()
    rel = Path(__file__).resolve().parents[1]
    for name in [
        "experiments/selective_replay.py",
        "experiments/constrained_replay.py",
        "experiments/time_weight_scan.py",
        "analysis/time_cost_projection.py",
    ]:
        hashes[name] = sha(rel / name)
    return hashes


def inputs(args, p):
    orig = read(args.workspace / p["base"])
    base.verify(args.workspace, orig["inputs"])
    prev = dict(orig, banks=list(p["banks"]))
    jobs, _, banks, _ = base.inputs(args, prev)
    with ZipFile(args.workspace / p["constrained"]) as z:
        raw = json.loads(lzma.decompress(z.read("input/costs.json.xz")))["panels"]
    full = []
    for bank, part, size, cache, cfg, fit, primary, _ in jobs:
        hid = part["tasks"][0]["history_id"]
        for axis, level in p["banks"][bank]:
            full.append(
                (
                    bank,
                    part,
                    size or len(part["tasks"][0]["pool"]),
                    cache,
                    cfg,
                    fit,
                    primary,
                    p,
                    raw.get(bank, {}).get(hid),
                    axis,
                    level,
                )
            )
    return full, banks


def command(args, p):
    if (
        digest(p) != EXPECTED
        or args.stage not in ("plan", "collect", "verify", "score")
        or any(
            getattr(args, k, None) is not None
            for k in (
                "initializer",
                "policy",
                "assessment",
                "config",
                "frozen_workspace",
                "dispatch_config",
            )
        )
        or (args.workers is not None and args.workers < 1)
    ):
        raise ValueError("Only the registered offline selective replay is supported")
    root = args.workspace
    base.verify(
        root,
        {
            p["base"]: p["sha256"],
            p["constrained"]: p["constrained_sha256"],
            p["prior"]: p["prior_sha256"],
        },
    )
    info = dict(preset=p["id"], budget=p["budget"], native_runs=0, protocol=digest(p))
    if args.stage == "plan":
        return dict(info, banks=p["banks"])
    if not args.reference:
        raise ValueError("Supply Stage 2 --reference")
    jobs, banks = inputs(args, p)
    if args.stage == "verify":
        return dict(info, jobs=len(jobs), archives=banks)
    if not args.out:
        raise ValueError("Supply --out")
    ev = args.out / "evidence"
    meta = ev / "replay.json"
    if args.stage == "collect":
        if ev.exists():
            raise ValueError("Use a fresh run directory")
        with ProcessPoolExecutor(max_workers=args.workers or 1) as pool:
            rows = [row for batch in pool.map(replay, jobs) for row in batch]
        summary = audit(rows, root, p)
        ev.mkdir(parents=True)
        files = save_tables({"traces": rows}, ev)
        freeze(
            meta,
            dict(
                preset=p,
                source=dependencies(root),
                files=files,
                inputs=banks,
                python=platform.python_version(),
                numpy=numpy.__version__,
                scipy=scipy.__version__,
                clarabel=clarabel.__version__,
                workers=args.workers or 1,
                summary=summary,
            ),
        )
        return summary
    m = read(meta)
    if m["preset"] != p or m["inputs"] != banks or m["source"] != dependencies(root):
        raise ValueError("Replay inputs or implementation changed")
    base.verify(ev, {k: v["sha256"] for k, v in m["files"].items()})
    rows = json.loads(gzip.decompress((ev / "traces.json.gz").read_bytes()))
    if audit(rows, root, p) != m["summary"]:
        raise ValueError("Ledger audit changed")
    from ..analysis.selective_replay import analyze

    return analyze(rows, jobs, args.out, p, sha(meta))
