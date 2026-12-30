"""Offline delivery diagnostics on a single cache-only V5 replay per decision.

Run with PYTHONDONTWRITEBYTECODE=1 to suppress interpreter bootstrap caches.
--seal-root accepts the Step 0 seal root or the pinned V5 70-history archive.
"""

import sys

if __name__ in ("__main__", "__mp_main__"):
    sys.dont_write_bytecode = True

import argparse
import csv
import json
import multiprocessing
import os
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
from dataclasses import dataclass, replace
from functools import cache
from itertools import product
from math import inf
from pathlib import Path
from types import FunctionType

from ..experiments import track_a_v4_blind as blind, track_a_v4_campaign as campaign
from ..experiments.qualification_replay import require
from ..experiments.stage25_selection import CONDITIONAL, _HistoryMacro, _action
from ..methods.assessment.paper_b_v2 import v5_gate
from ..methods.assessment.paper_b_v2.physres_v4 import Candidate
from ..methods.assessment.paper_b_v2.physres_v5 import BUDGETS
from ..provenance import read, sha
from . import paper_b_gate5 as gate, paper_b_reporting as reporting, paper_b_step0 as step
from .paper_b_v5_freeze import ARCHIVE, ENDPOINTS, SCENES

TRACKS = step.TRACKS
TAXONOMIES = ("Tax-S", "Tax-H")
CELLS = tuple(product(TRACKS, BUDGETS, TAXONOMIES))


@dataclass(frozen=True)
class Policy:
    keep: int | None = 1
    open_low: bool = False
    open_high: bool = False
    gamma: float = 0.0


VARIANTS = {
    "V5": Policy(),
    "P1_fallback_k2": Policy(keep=2),
    "P1_fallback_all": Policy(keep=None),
    "P2_open_low": Policy(open_low=True),
    "P2_open_both": Policy(open_low=True, open_high=True),
    "P2_mid_25": Policy(gamma=0.25),
    "P2_mid_50": Policy(gamma=0.50),
    "P2_open_low_mid50": Policy(open_low=True, gamma=0.50),
    "P2_open_both_mid50": Policy(open_low=True, open_high=True, gamma=0.50),
    "P1_P2_open_low": Policy(keep=None, open_low=True),
    "P1_P2_mid50": Policy(keep=None, gamma=0.50),
    "P1_P2_open_both_mid50": Policy(keep=None, open_low=True, open_high=True, gamma=0.50),
}


@dataclass(frozen=True)
class Replay:
    row: dict
    diagnostics: dict
    confirmed: tuple[Candidate, ...]
    pool: tuple[dict, ...]

    @property
    def incumbent(self):
        # Frozen V5 replaces best on every pass, never on a failed upgrade.
        return self.confirmed[-1] if self.confirmed else None


def _bind(fn, **bindings):
    """Run the identical frozen function body with private global bindings."""
    return FunctionType(
        fn.__code__, {**fn.__globals__, **bindings}, fn.__name__, fn.__defaults__, fn.__closure__
    )


def replay(task, adapter, tag, load, settings):
    confirmed = []

    def observe(task, d, seeds, checks, settings):
        failed = v5_gate.verify(task, d, seeds, checks, settings)
        if not failed:
            confirmed.append(d)
        return failed

    # No module patch, frame tracing, repeated verification or second ledger.
    decide = _bind(v5_gate.decide, verify=observe)
    run = _bind(v5_gate.replay, decide=decide)
    row, diag = run(task, adapter, tag, load, settings, v5_gate.VARIANTS["V5"])
    if row is None or not diag["cache_closed"]:
        raise ValueError(f"Missing V5 cache cell at B{task.budget}: {diag['missing_keys']}")
    passed = [a for a in diag["attempts"] if a["status"] == "pass"]
    require(
        [(d.action, d.witnesses, d.grade, len(d.worlds)) for d in confirmed]
        == [(a["action"], a["witnesses"], a["grade"], a["support"]) for a in passed],
        "V5 confirmation trace mismatch",
    )
    return Replay(row, diag, tuple(confirmed), tuple(dict(w.features) for w in task.pool))


def extend_box(box, pool, policy):
    """Use strict neighbours on each constrained axis of the entire public pool."""
    result = {}
    for k, (lo, hi) in box.items():
        values = [w[k] for w in pool]
        below = max((v for v in values if v < lo), default=None)
        above = min((v for v in values if v > hi), default=None)
        lower, upper = lo, hi
        if below is not None:
            lower -= policy.gamma * (lo - below)
        elif policy.open_low and lo == min(values):
            lower = -inf
        if above is not None:
            upper += policy.gamma * (above - hi)
        elif policy.open_high and hi == max(values):
            upper = inf
        result[k] = lower, upper
    return result


def ordered_rules(confirmed, keep):
    """Newest distinct field rules first. Reconfirming an action/box uses one slot."""
    rules = {}
    for d in reversed(confirmed):
        if not d.box:
            return (d,)
        key = d.action, tuple(sorted(d.box.items()))
        rules.setdefault(key, d)
    return tuple(rules.values())[:keep]


def delivery_row(trace, variant, features):
    """Select by field readings alone, retaining Gate 5's conditional trigger flag."""
    policy = VARIANTS[variant]
    if variant == "V5" or trace.incumbent is None or not trace.incumbent.box:
        return trace.row

    def row(action="u0", rule=None):
        return dict(
            decision=dict(action=action, conditional_thresholds=rule),
            queries_used=trace.row["queries_used"],
        )

    for d in ordered_rules(trace.confirmed, policy.keep):
        if not d.box:
            return row(d.action)
        box = extend_box(d.box, trace.pool, policy)
        # ObservationModel accepts finite endpoints only. All WorldState readings
        # are finite, so these closed bounds implement the same unbounded sides.
        limit = sys.float_info.max
        rect = {k: (max(-limit, lo), min(limit, hi)) for k, (lo, hi) in box.items()}
        candidate = row(rule=dict(action=d.action, thresholds=rect))
        if _action(candidate["decision"], features, CONDITIONAL)[1]:
            return candidate
    return row()


def _history(key, adapter, backend, tasks, settings):
    tag, _ = key
    task = tasks[key]
    macro = _HistoryMacro(adapter, replace(task, certification_seeds=()))
    load = cache(backend.load)
    return {b: replay(replace(task, budget=b), macro, tag, load, settings) for b in BUDGETS}


def _bank(root, banks, scene):
    require(scene in SCENES, "Outside the three-scene V5 diagnostic")
    return blind._bank(root, banks, dict(scene=scene, tracks=TRACKS), 1)


def _init_worker(root, banks, scene, binding, settings):
    global _worker_state
    ctx, backend, tasks = _bank(root, banks, scene)
    require(backend.binding == binding, "Changed worker cache registration")
    _worker_state = ctx.adapter, backend, tasks, settings


def _worker(key):
    return _history(key, *_worker_state)


@contextmanager
def _single_thread():
    # Cover Accelerate and BLIS as well as Step 0's OpenBLAS, MKL and OpenMP.
    extra = ("VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS")
    saved = {k: os.environ.get(k) for k in extra}
    try:
        os.environ.update(dict.fromkeys(extra, "1"))
        with step._single_thread_env():
            yield
    finally:
        for k, value in saved.items():
            if value is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = value


def _search(root, banks, scene, ctx, backend, tasks, settings, workers):
    if workers == 1:
        return {k: _history(k, ctx.adapter, backend, tasks, settings) for k in tasks}
    with (
        _single_thread(),
        ProcessPoolExecutor(
            max_workers=workers,
            mp_context=multiprocessing.get_context("spawn"),
            initializer=_init_worker,
            initargs=(root, banks, scene, backend.binding, settings),
        ) as executor,
    ):
        return dict(zip(tasks, executor.map(_worker, tasks), strict=True))


def _truth(root, banks, scene, ctx, ids, tasks, spec, frozen):
    expected = (
        frozen["holdout_blind_attestation"]["lkf_archive_custody_sha256"]["lkf_ta_val_truth_index"]
        if scene == "lkf"
        else gate._preset(root, "paper_b_stage25_selection")["panels"][scene]["truth"]
    )
    ctx = replace(
        ctx,
        histories={h: ctx.histories[h] for h in ids},
        preset=dict(ctx.preset, truth_archive=str(banks / f"{scene}_ta_val_truth")),
    )
    data, _ = gate._truth(ctx, tasks, spec, {"truth": expected})
    return data


def _reference(root, seals):
    """Prefer a supplied V5 seal. Step 0 campaign seals are checked in _scene."""
    folder = seals / ARCHIVE.name
    if not folder.is_dir() and (seals / "histories.csv").is_file():
        folder = seals
    campaign_seals = not folder.is_dir()
    if campaign_seals:
        folder = root / ARCHIVE
        if not folder.exists():
            return True, None
    scope = read(root / reporting.V5_FREEZE_RELPATH)["validation_scope_70h"]
    manifest = folder / "manifest.json"
    require(sha(manifest) == scope["sealed_archive_manifest_sha256"], "Changed V5 manifest")
    path = folder / "histories.csv"
    require(sha(path) == read(manifest)["files"][path.name], "Changed V5 histories")
    rows = {}
    with path.open(encoding="utf-8", newline="") as stream:
        for r in csv.DictReader(stream):
            if r["variant"] == "V5" and r["delivery"] == CONDITIONAL:
                rows[r["scene"], r["history"], r["track"], int(r["budget"]), r["taxonomy"]] = r
    require(len(rows) == sum(SCENES.values()) * len(CELLS), "Incomplete V5 seal")
    return campaign_seals, rows


def _check_reference(ref, key, trace, action, record):
    r = ref[key]
    diag = trace.diagnostics
    require(
        (action, record.grade, str(record.conditional_triggered), str(record.has_opportunity))
        == (r["action"], r["grade"], r["triggered"], r["opportunity"])
        and step.metrics([record]) == json.loads(r["result"])
        and all(
            json.loads(r[k]) == step.core.plain(diag[k])
            for k in ("queries_used", "confirmation_queries", "attempts", "search_by_action")
        ),
        f"Replay differs from sealed V5 at {key}",
    )


def _scene(root, banks, seals, scene, workers, release, campaign_seals, reference):
    batch = gate._preset(root, step.BATCHES[-1])
    frozen, supplement = campaign._protocols(root, batch)
    _, settings, _ = campaign._methods(dict(methods=["A5o"]), frozen, supplement, scene)[0]
    ctx, backend, tasks = _bank(root, banks, scene)
    ids = sorted({h for _, h in tasks})
    require(
        len(ids) == SCENES[scene] and set(tasks) == set(product(TRACKS, ids)),
        f"Incomplete V5 history grid for {scene}",
    )
    for (_, h), task in tasks.items():
        require(
            not set(task.search_seeds).intersection(ctx.histories[h]["final_evaluation_seeds"]),
            f"Evaluation seed leak for {h}",
        )
    if campaign_seals:
        groups = step.load_groups(
            root,
            seals,
            scene,
            backend,
            frozen,
            release["upstream_v4_sha256"],
            True,
            dynamic=True,
            budgets=BUDGETS,
        )
        require(set(groups) == set(product(TRACKS, BUDGETS, ["A5o"])), "Incomplete Step 0 seals")
    traces = _search(root, banks, scene, ctx, backend, tasks, settings, workers)
    # Only the parent opens truth, after all searches for this scene are final.
    spec = step.panel_spec(frozen, scene, ctx)
    data = _truth(root, banks, scene, ctx, ids, tasks, spec, frozen)
    for h, (features, orders) in data.items():
        panels = {tax: gate._panel(orders, spec, tax, settings["rule"]) for tax in TAXONOMIES}
        for tag, budget in product(TRACKS, BUDGETS):
            trace = traces[tag, h][budget]
            rows = {v: delivery_row(trace, v, features) for v in VARIANTS}
            for tax, panel in panels.items():
                scored = {
                    v: gate._score(f"{scene}/{h}", row, features, CONDITIONAL, panel)
                    for v, row in rows.items()
                }
                if reference is not None:
                    _check_reference(reference, (scene, h, tag, budget, tax), trace, *scored["V5"])
                yield (tag, budget, tax), (scene, h, scored)


# Positive direction means larger is better. Never compare rounded report values.
GATE = {
    "intervention_precision_pct": 1,
    "false_intervention_rate_pct": -1,
    "hard_violation_rate_pct": -1,
    "baseline_degradation_rate_pct": -1,
}


def audit(current, reference):
    worse, unknown = [], []
    for name, sign in GATE.items():
        a, b = current[name], reference[name]
        if a == b:  # Includes identical empty denominators.
            continue
        if a is None or b is None:
            unknown.append(name)
        elif sign * (a - b) < 0:
            worse.append(name)
    return dict(
        gate_pass=not (worse or unknown),
        degraded_metrics=",".join(worse),
        incomparable_metrics=",".join(unknown),
    )


def _endpoint(r, name):
    if name == "recall":
        return r.feasible if r.has_opportunity is True else None
    if name == "false_intervention":
        return r.acted if r.has_opportunity is False else None
    return getattr(r, name)


CHANGE_FIELDS = (
    "scene",
    "history",
    "track",
    "budget",
    "taxonomy",
    "variant",
    "action",
    "reference_action",
    "triggered",
    "reference_triggered",
    "opportunity",
    "grade",
    "reference_grade",
    "queries_used",
    "result",
    "reference",
)


def _tables(groups):
    summary, tests, changes = [], [], []
    scopes = {**SCENES, "pooled": sum(SCENES.values())}
    require(set(groups) == set(CELLS), "Expected all 28 V5 cells")
    for tag, budget, tax in CELLS:
        items = groups[tag, budget, tax]
        for scene, count in scopes.items():
            subset = [(h, scores) for s, h, scores in items if scene == "pooled" or scene == s]
            require(
                len(subset) == count == len({scores["V5"][1].instance_id for _, scores in subset}),
                f"Missing or duplicate history for {scene}/{tag}/{budget}/{tax}",
            )
            refs = [scores["V5"][1] for _, scores in subset]
            baseline = step.metrics(refs)
            for variant in VARIANTS:
                key = dict(scene=scene, track=tag, budget=budget, taxonomy=tax, variant=variant)
                records = []
                changed = 0
                for (h, scores), ref in zip(subset, refs, strict=True):
                    action, r = scores[variant]
                    original = scores["V5"][0]
                    require(
                        r.queries_used == ref.queries_used and r.has_opportunity == ref.has_opportunity,
                        "Unpaired V5 comparison",
                    )
                    records.append(r)
                    if (action, r.conditional_triggered) == (original, ref.conditional_triggered):
                        continue
                    changed += 1
                    if scene != "pooled":
                        changes.append(
                            dict(
                                **key,
                                history=h,
                                action=action,
                                reference_action=original,
                                triggered=r.conditional_triggered,
                                reference_triggered=ref.conditional_triggered,
                                opportunity=r.has_opportunity,
                                grade=r.grade,
                                reference_grade=ref.grade,
                                queries_used=r.queries_used,
                                result=json.dumps(step.metrics([r])),
                                reference=json.dumps(step.metrics([ref])),
                            )
                        )
                metrics = step.metrics(records)
                summary.append(
                    dict(
                        **key,
                        delivery=CONDITIONAL,
                        mode="M-Mitig",
                        histories=count,
                        action_changes=changed,
                        **metrics,
                        **{"reference_" + k: v for k, v in baseline.items()},
                        **audit(metrics, baseline),
                    )
                )
                if variant != "V5":
                    for endpoint in ENDPOINTS:
                        pairs = (
                            (_endpoint(r, endpoint), _endpoint(ref, endpoint))
                            for r, ref in zip(records, refs, strict=True)
                        )
                        tests.append(dict(**key, endpoint=endpoint, **step.mcnemar(pairs)))
    return summary, tests, changes


def _report(summary, method, verified):
    lines = [
        f"# {method} V5 delivery diagnostics",
        "",
        "70 histories, 980 cache-only decisions, 0 new simulations. M-Mitig with immediate conditional delivery.",
        "V5 replay matched the sealed history records."
        if verified
        else "V5 was replayed with Step 0 campaign seals. No V5 history archive was supplied.",
        "changed_cases.csv lists differences in the executed action or conditional trigger. "
        "McNemar tests use opportunities for recall and non-opportunities for false intervention.",
        "",
        "## Recall (%) at n15, B32, Tax-S",
        "",
        "|Variant|fzm|itw|lkf|Pooled|Pooled precision (%)|Pooled FPR (%)|",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    scopes = (*SCENES, "pooled")
    indexed = defaultdict(list)
    for r in summary:
        indexed[r["variant"], r["scene"]].append(r)

    def fmt(x):
        return "NA" if x is None else f"{x:.2f}"

    for v in VARIANTS:
        rows = [
            next(
                r for r in indexed[v, s] if (r["track"], r["budget"], r["taxonomy"]) == ("n15", 32, "Tax-S")
            )
            for s in scopes
        ]
        values = [r["intervention_recall_pct"] for r in rows]
        values.extend(rows[-1][k] for k in ("intervention_precision_pct", "false_intervention_rate_pct"))
        lines.append(f"|{v}|" + "|".join(map(fmt, values)) + "|")
    lines.extend(
        [
            "",
            "## Strict non-degradation against V5",
            "",
            "Each column counts flagged cells out of 28 (two tracks × seven budgets × two taxonomies). "
            "Any precision loss or increase in FPR, hard violation or baseline degradation fails the gate. "
            "A one-sided missing rate also blocks a pass. See summary.csv for affected cells and metrics.",
            "",
            "|Variant|fzm|itw|lkf|Pooled|Pooled gate|All scopes|",
            "|---|---:|---:|---:|---:|---|---|",
        ]
    )
    for v in VARIANTS:
        if v == "V5":
            continue
        flags = [sum(not r["gate_pass"] for r in indexed[v, s]) for s in scopes]
        lines.append(
            f"|{v}|"
            + "|".join(map(str, flags))
            + f"|{'FAIL' if flags[-1] else 'PASS'}|{'FAIL' if any(flags) else 'PASS'}|"
        )
    return "\n".join(lines) + "\n"


def _export(out, groups, method, verified):
    summary, tests, changes = _tables(groups)
    report = _report(summary, method, verified)
    out.mkdir(exist_ok=False)
    for name, rows, fields in (
        ("summary.csv", summary, tuple(summary[0])),
        ("mcnemar_vs_v5.csv", tests, tuple(tests[0])),
        ("changed_cases.csv", changes, CHANGE_FIELDS),
    ):
        with (out / name).open("x", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
    (out / "report.md").write_text(report, encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, default=Path.cwd())
    parser.add_argument("--bank-root", type=Path, required=True)
    parser.add_argument("--seal-root", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=1)
    args = parser.parse_args(argv)
    root = args.workspace.resolve()
    banks, seals, out = [(root / p).resolve() for p in (args.bank_root, args.seal_root, args.out)]
    require(args.workers > 0, "Expected positive --workers")
    require(
        not any(part.lower().startswith("bund") for p in (banks, seals, out) for part in p.parts),
        "Outside the three-scene V5 diagnostic",
    )
    protected = [
        banks,
        root / ARCHIVE,
        seals / ARCHIVE.name,
        seals / "v4_campaign",
        seals / "lkf_ta_val_v4_search",
    ]
    if (seals / "histories.csv").is_file():
        protected.append(seals)
    require(
        not out.exists()
        and not (root / args.out).is_symlink()
        and not any(out.is_relative_to(p) for p in protected),
        "Use a new --out outside input archives",
    )
    require(out.parent.is_dir(), "Parent of --out must already exist")
    release = reporting.validate_v5_freeze_alignment(root)
    campaign_seals, reference = _reference(root, seals)
    groups = defaultdict(list)
    for scene in SCENES:
        for cell, item in _scene(
            root, banks, seals, scene, args.workers, release, campaign_seals, reference
        ):
            groups[cell].append(item)
    _export(out, groups, release["primary_method"]["paper_en"], reference is not None)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, AssertionError) as exc:
        sys.exit(f"V5 diagnostic stopped: {exc}")
