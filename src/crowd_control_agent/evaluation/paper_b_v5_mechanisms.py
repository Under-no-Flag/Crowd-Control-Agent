"""Offline Paper B §§5.4–5.6 V5 rotations, mechanism traces and wall times.

Run from the checkout with
    PYTHONPATH=src .venv/bin/python -m crowd_control_agent.evaluation.paper_b_v5_mechanisms

Only paid search and review keys can enter a decision. The held panels are
joined afterwards. The 46 single-history cases also need the public Stage 2
tasks and the Stage 2.5 paid cache, absent from the three report ZIPs.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import json
import lzma
import math
import os
import platform
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, replace
from functools import lru_cache
from hashlib import sha256
from itertools import product
from pathlib import Path
from statistics import mean, median
from time import perf_counter_ns
from types import SimpleNamespace
from zipfile import Path as ZipPath
from zipfile import ZipFile

import numpy as np
import scipy

from ..analysis import paper_b_p0
from ..analysis.paper_b_v2_multi_order import MultiOrderReplay
from ..analysis.time_cost_projection import per_person, price
from ..analysis.v4_diagnostics import Public
from ..analysis.v4_panels import (
    blind_task,
    branch,
    read_bank,
    restore_history,
    restore_task,
    rotations,
)
from ..analysis.v4_projection import compact
from ..experiments import stage25_selection
from ..experiments.constrained_replay import PaidContract, contract_rule
from ..experiments.track_a import phase3_core
from ..experiments.v4_replay import get_macro
from ..methods.assessment.paper_b_v2 import physres_v4 as v4, v5_gate as gate
from ..methods.assessment.paper_b_v2.physres_v5 import PhysResActiveV5
from ..methods.assessment.paper_b_v2.query_ledger import PricedQueryLedger
from ..provenance import digest, read, sha, write
from . import paper_b_reporting as reporting
from . import paper_b_sec54_report as s54
from . import paper_b_sec55_report as s55
from .open_scene_metrics_v3 import Rule
from .paper_b_sec54_report import (
    ABLATION,
    COHORTS,
    CONSTRAINTS,
    FOLD,
    GOALS,
    GROUP,
    HEADLINES,
    LEVELS,
    MAIN,
    ROOT,
    SUPP,
    Setting,
    _check,
    _group,
    _index,
    _require,
)

SEC54_OUTPUT = s54.OUTPUT.with_name("sec54_v5_standardized_metrics.json")
SEC55_OUTPUT = s55.OUTPUT.with_name("sec55_v5_standardized_metrics.json")
RELAXATION = s54.ASSETS / "2026-12-21_论文B双场景分层与全局松弛配对验证.zip"
PRESETS = Path("config/experiments/presets")
REPLAY = PRESETS / "paper_b_v4_replay.json"
STAGE25 = PRESETS / "paper_b_stage25_selection.json"
OPPORTUNITY = PRESETS / "paper_b_opportunity.json"
STAGE2 = Path("out/20261218-stage2")
CELLS = Path("out/20261220-opportunity/input/cells.json.xz")
BUDGET, CHECKPOINT, TAU = 32, 24, 0.20
V5 = "V5"
FIXED = "V5-FixedR"
DIRECT = FIXED + "-No-Conditional"
STRICT = FIXED + "-Strict-C1-Only"
CORE = (V5, FIXED, *s54.CORE[2:])
VARIANTS = (V5, FIXED, DIRECT, STRICT)
COMPARISONS = {
    "full_minus_no_conditional": DIRECT,
    "full_minus_strict_c1": STRICT,
    "full_minus_uniform": "uniform",
}
BASELINES = ("uniform", "v2.2-C1", "v2.2-C12", "v3-hier-C12")
TIERS = ("joint", "arm_specific", "inflated")
FEATURES = ("square_blind_stock_people", "crossing_people_min")
CASES = ("fzm1-v14", "fzm1-v09")
INTERNAL = {"fzm": 24, "itw": 22}
S54_SETTINGS = tuple(Setting(*c, *g) for c, g in product(COHORTS, GOALS))
EXTRA_SETTINGS = tuple(s for s in s55.AUDIT_SETTINGS if s not in (*s55.MAIN_SETTINGS, *s55.SUPP_SETTINGS))
SETTINGS = (*S54_SETTINGS, *(s for s in s55.AUDIT_SETTINGS if s not in S54_SETTINGS))


def min_box_support(pool: int) -> int:
    if pool not in (12, 32, 96):
        raise ValueError(f"Unregistered scenario count {pool}")
    return math.ceil(TAU * pool)


def _policy(pool):
    return replace(gate.VARIANTS[V5], min_box_support=min_box_support(pool))


def _read_member(archive, name, expected=None):
    raw = archive.read(name)
    if expected is not None:
        _require(sha256(raw).hexdigest() == expected, f"Changed archive member {name}")
    if name.endswith(".xz"):
        raw = lzma.decompress(raw)
    elif name.endswith(".gz"):
        raw = gzip.decompress(raw)
    return json.loads(raw)


def _catalog(contract, section):
    archived = s54._catalog(contract) if section == 54 else s55._catalog(contract)
    keep = (*CORE[2:], *s54.EXTRA, "fixed-u4") if section == 54 else BASELINES
    en = reporting.method_display_name(V5, lang="en", contract=contract)
    zh = reporting.method_display_name(V5, contract=contract)
    names = {
        V5: (en, zh),
        FIXED: (f"{en} (Fixed-R)", "固定半径"),
        DIRECT: (f"{en} (Fixed-R, No-Conditional)", "固定半径，仅直接下发"),
        STRICT: (f"{en} (Fixed-R, Strict-C1-Only)", "固定半径，仅严格可行"),
    }
    result = {}
    for method in VARIANTS[:2] if section == 54 else VARIANTS:
        result[method] = dict(
            contract_id=V5,
            display_name=names[method][0],
            display_name_zh=names[method][1],
            category=reporting.method_category(V5, contract) if method == V5 else "ablation",
            radius="leave-one-history-out on development, scene calibration on validation, 2.0 on 2D"
            if method == V5
            else 2.0,
            conditional_boxes=method != DIRECT,
            allow_relief=method != STRICT,
        )
    result.update({name: archived[name] for name in keep})
    return result


def _radius(fit, task):
    if task.scene_id == "fuzimiao_qinhuai_b3":
        return 2.0
    scene = fit[task.scene_id]
    return scene["all" if task.metadata.get("split") == "validation" else task.history_id]


def _priced_source(backend, setting, parts, preset):
    """Look up T, E and P only after the rotation backend accepts the paid key."""
    if (setting.axis, setting.level) == ("weighted", 1):
        return backend
    h = backend.history
    orders = {seed: i for i, seed in enumerate(h.native_seeds)}
    indices = {w.world_id: i for i, w in enumerate(h.task.pool)}

    def stream(history, w, a, seed):
        y = backend(history, w, a, seed)
        registered, values = parts[f"{orders[seed]}/{indices[w]}"]
        _require(seed == registered, "Misaligned cost order")
        return y, per_person(values[int(a[1:])], y.J)

    if setting.axis != "weighted":
        return PaidContract(
            stream, setting.axis, setting.level, preset["tolerance"], preset["rescue_ratio_off"]
        )

    def weighted(*key):
        y, components = stream(*key)
        return replace(y, J=price(components, setting.level))

    return weighted


def _levels(model):
    return {g: max(model.safety_model(g, a)[1] for a in model.task.actions) for g in ("H", "S")}


def _review_stream(task, design, policy, confirm):
    reviews = task.search_seeds[1:]
    _require(confirm == len(reviews) and confirm in (1, 2), "Invalid rotation review stream")
    # On N=12 a small box can request two draws from a one-draw rotation.
    # Both draws are mandatory in the double-review treatment, including direct rules.
    count = min(len(reviews), gate.orders(design, policy, set(), budget=BUDGET))
    return reviews if confirm == 2 else reviews[:count]


def _rotation_decision(task, macro, ledger, settings, method, confirm):
    """B=32 gate for a rotation whose available review stream is fixed by design.

    The frozen production entry requires three seeds even on single-review
    rotations. Supply the actual review orders here, without padding a ledger
    with held orders. All posterior, acquisition, proposal, assimilation and
    verification operations use the frozen functions.
    """
    policy = _policy(len(task.pool))
    rule = settings["rule"]
    _require(
        task.budget == BUDGET and task.tau_cond == TAU and not task.certification_seeds,
        "Invalid online task",
    )
    _require(method in VARIANTS and rule.allow_relief == (method != STRICT), "Invalid V5 treatment")
    hints = v4.feature_hints(Public(task, macro), task)
    # No verifiable axes means no feasible threshold or rectangle, including
    # in the focus and backup searches. A full-pool direct plan needs no axes.
    obs = v4.ObservationModel(() if method == DIRECT else tuple(hints))
    model = gate.LayeredModel(
        task,
        macro,
        soft=settings["soft"],
        radius=settings["calibrated"],
        solver_mode="socp",
        enable_signed_low_rank=True,
    )
    seed = task.search_seeds[0]
    block = [(w, "u0", seed) for w in v4._tails(model)]
    memo, checks, attempts = {}, {}, []
    forbidden, tried = set(), set()
    highest = {"H": 0, "S": 0}
    best = None
    checkpoint = CHECKPOINT
    # Two witnesses × (u0, action) per required independent order.
    reserve = 4 * confirm
    while True:
        if block:
            _require(
                all(k[2] == seed for k in block) and ledger.can_afford(block, ceiling=BUDGET - reserve),
                "Search exceeded the rotation budget",
            )
            model = model.hypothetical_update({k: ledger.query(*k) for k in block})
        info = gate.posterior(model, rule, forbidden)
        for g, tier in _levels(model).items():
            highest[g] = max(tier, highest[g])
        n = ledger.queries_used - len(checks)
        left = ledger.remaining - reserve
        block = None
        if n < checkpoint and left > 0:
            block = gate.acquire(model, info, obs, memo, left, n + left, settings, policy)
            if block:
                continue
        final = left <= 0 or n < checkpoint
        checkpoint = BUDGET
        for _ in range(2):
            choice = None
            for d in gate.plans(model, info, rule, obs, memo, policy):
                if d.box:
                    _require(
                        method != DIRECT and len(d.worlds) >= policy.min_box_support,
                        "Unexpected conditional proposal",
                    )
                else:
                    _require(len(d.worlds) == len(task.pool), "Incomplete direct proposal")
                _require(rule.allow_relief or d.grade == "C1", "Non-strict proposal")
                key = (d.action, frozenset(d.worlds), d.grade)
                if key in tried or not gate.better(d, best, policy):
                    continue
                stream = _review_stream(task, d, policy, confirm)
                if ledger.can_afford(v4.confirm_keys(d, stream)) and gate.better(d, choice, policy):
                    choice, seeds = d, stream
            if choice is None:
                break
            d = choice
            tried.add((d.action, frozenset(d.worlds), d.grade))
            new = {k: ledger.query(*k) for k in v4.confirm_keys(d, seeds) if k not in checks}
            checks.update(new)
            model = gate.assimilate(model, new)
            for g, tier in _levels(model).items():
                highest[g] = max(tier, highest[g])
            bad = gate.verify(task, d, seeds, checks, settings)
            attempts.append(
                dict(
                    search_queries=n,
                    action=d.action,
                    grade=d.grade,
                    support=len(d.worlds),
                    witnesses=list(d.witnesses),
                    orders=len(seeds),
                    charged=len(new),
                    assimilated=sum(k in model.observations for k in new),
                    status="reject" if bad else "pass",
                )
            )
            if not bad:
                best = d
                if d.grade == "C1" and not d.box:
                    final = True
                    break
                if ledger.remaining > reserve:
                    break
            else:
                forbidden.update((w, d.action) for w in bad)
            info = gate.posterior(model, rule, forbidden)
        if final or ledger.remaining <= reserve:
            break
    return best, attempts, highest


def _run_fold(history, macro, parts, setting, orders, method, cfg, fit, preset):
    backend = MultiOrderReplay(history, *orders)
    task = blind_task(backend.fold_task(BUDGET))
    radius = _radius(fit, task) if method == V5 else 2.0
    rule = Rule(**cfg["thresholds"], allow_relief=method != STRICT)
    if setting.axis != "weighted":
        rule = contract_rule(rule, setting.axis, preset["rescue_ratio_off"])
    opts = dict(
        soft=cfg["soft"],
        calibrated=radius,
        rule=rule,
        focus_after=cfg["focus_after"],
        focus_share=cfg["focus_share"],
    )
    ledger = PricedQueryLedger(task, _priced_source(backend, setting, parts, preset))
    winner, attempts, highest = _rotation_decision(task, macro, ledger, opts, method, setting.confirm)
    calls = backend.calls
    reviews = set(backend.confirm_seeds)
    search_q = sum(k[2] == backend.search_seed for k in calls)
    confirm_q = len(calls) - search_q
    _require(
        len(calls) == len(set(calls)) == ledger.queries_used <= BUDGET
        and all(k[2] in task.search_seeds for k in calls)
        and not set(task.search_seeds).intersection(backend.eval_seeds)
        and confirm_q == sum(x["charged"] for x in attempts),
        "Invalid rotation ledger",
    )
    for item in attempts:
        _require(
            item["orders"] == setting.confirm
            and all(
                (w, a, s) in calls
                for w, a, s in product(item["witnesses"], ("u0", item["action"]), reviews)
            ),
            "Missing independent review",
        )
    return dict(
        **setting._asdict(),
        history=task.history_id,
        search=orders[0],
        method=method,
        review_orders=list(orders[1]),
        eval_orders=list(orders[2]),
        seed=backend.search_seed,
        action=winner.action if winner else "u0",
        ids=list(winner.worlds) if winner else [],
        conditional=bool(winner and winner.box),
        grade=winner.grade if winner else None,
        queries=len(calls),
        search_q=search_q,
        confirm_q=confirm_q,
        radius=radius,
        attempts=attempts,
        H=highest["H"],
        S=highest["S"],
        calls_sha256=digest(calls),
    )


@lru_cache(maxsize=2)
def _development(workspace, bank):
    """Read only the four named banks and the macros keyed by their public tasks."""
    _require(bank in s55.ROTATIONS, "Out-of-scope bank")
    cfg = read(workspace / REPLAY)
    with ZipFile(workspace / CONSTRAINTS) as z, ZipFile(workspace / ABLATION) as a:
        preset = _read_member(z, "evidence/replay.json")["preset"]
        fit = _read_member(z, "input/fit.json")
        _require(
            fit == _read_member(a, "input/verified/paper_b_v4_replay/fit.json"), "Calibration mismatch"
        )
        manifest = _read_member(a, "input/verified/public/manifest.json")
        expected = cfg["archive_sha256"][bank]
        _require(expected == manifest["archive"][bank], "Public bank mismatch")
        source = f"input/source/{bank}.json.xz"
        parts = _read_member(a, source, expected)["parts"]
        costs = None
        public = ZipPath(a, "input/verified/public/")
        if bank in (MAIN, SUPP):
            name = f"input/{bank}.json.xz"
            _require(z.read(name) == a.read(source), "Different Fuzimiao rotation banks")
            public = ZipPath(z, "input/public/")
            costs = _read_member(z, "input/costs.json.xz")["panels"][bank]
        macros = {}
        for part in parts:
            for task in part["tasks"]:
                key = digest(task)
                _require(
                    sha256((public / (key + ".json.gz")).read_bytes()).hexdigest()
                    == manifest["macros"][key],
                    "Changed public macro",
                )
                macros[key] = get_macro(task, public)
    return parts, macros, costs, cfg, fit, preset


@lru_cache(maxsize=3)
def _history(workspace, bank, pool, index):
    parts, macros, costs, cfg, fit, preset = _development(workspace, bank)
    part = parts[index]
    h = restore_history(bank, part, pool)
    priced = costs[h.task.history_id] if costs is not None else None
    predictions = []
    for row in part["tasks"]:
        raw = macros[digest(row)]
        predictions.append({w.world_id: raw[w.world_id] for w in h.task.pool})
    return h, predictions, priced, cfg, fit, preset


def _job(job):
    workspace, setting, index = job
    h, predictions, parts, cfg, fit, preset = _history(workspace, setting.bank, setting.pool, index)
    methods = VARIANTS if setting in s55.AUDIT_SETTINGS else VARIANTS[:2]
    rows = []
    for orders in rotations(len(h.native_seeds), setting.confirm):
        macro = predictions[orders[0] if h.order_tasks else 0]
        if setting.axis == "time_cap":
            macro = {w: {a: replace(y, J=0.0) for a, y in arms.items()} for w, arms in macro.items()}
        for method in methods:
            rows.append(_run_fold(h, macro, parts, setting, orders, method, cfg, fit, preset))
    return rows


def replay_rotations(workspace=ROOT, *, workers=1):
    """Run each distinct setting once, sharing its decisions across the two reports."""
    workspace = Path(workspace)
    _require(type(workers) is int and workers > 0, "Expected positive worker count")
    jobs = []
    for bank, pool in dict.fromkeys(s[:2] for s in SETTINGS):
        n = len(_development(workspace, bank)[0])
        for i in range(n):
            jobs.extend((workspace, s, i) for s in SETTINGS if s[:2] == (bank, pool))
    if workers == 1:
        rows = [row for job in jobs for row in _job(job)]
    else:
        with ProcessPoolExecutor(max_workers=workers) as executor:
            rows = [row for part in executor.map(_job, jobs) for row in part]
    _history.cache_clear()
    _development.cache_clear()
    return rows


def _audit_rotations(rows, constraints, ablation):
    traces = {}
    for data in (constraints, ablation):
        for trace in data["traces"]:
            if "n" in trace:
                trace["pool"] = trace["n"]
            key = tuple(trace[f] for f in (*GROUP, *FOLD))
            split = {k: trace[k] for k in ("review_orders", "eval_orders")}
            _require(traces.setdefault(key, split) == split, "Cross-archive rotation mismatch")
    table = _index(rows, *GROUP, *FOLD, "method")
    expected = {
        (*k, name) for k in traces for name in (VARIANTS if k[:5] in s55.AUDIT_SETTINGS else VARIANTS[:2])
    }
    _require(table.keys() == expected, "Incomplete V5 rotation grid")
    _require(
        Counter(k[:5] for k in traces) == {s: s55.ROTATIONS[s.bank] for s in SETTINGS},
        "Unexpected rotation count",
    )
    for key, row in table.items():
        _check(row, traces[key[:-1]], key)
        _require(
            not set(row["eval_orders"]).intersection([row["search"], *row["review_orders"]])
            and row["queries"] == row["search_q"] + row["confirm_q"] <= BUDGET
            and len(row["review_orders"]) == row["confirm"]
            and all(a["orders"] == row["confirm"] for a in row["attempts"]),
            f"Rotation split or budget violation {key}",
        )
        if row["bank"] == SUPP and row["method"] == FIXED:
            twin = table[*key[:-1], V5]
            _require(dict(row, method=V5) == twin, "2D calibration must coincide with Fixed-R")
    for trace in constraints["traces"]:
        key = tuple(trace[k] for k in (*GROUP, *FOLD))
        _check(table[*key, V5], {"radius": trace["decisions"]["A5o"]["settings"]["calibrated"]}, key)
    return _group(rows, *GROUP, "method")


def _rotation_stats(rows):
    attempts = [a for row in rows for a in row["attempts"]]
    return dict(
        decisions=len(rows),
        max_queries=max(r["queries"] for r in rows),
        search_queries=sum(r["search_q"] for r in rows),
        confirmation_queries=sum(r["confirm_q"] for r in rows),
        confirmations=len(attempts),
        review_orders=dict(sorted(Counter(str(a["orders"]) for a in attempts).items())),
        observations_assimilated=sum(a["assimilated"] for a in attempts),
        eval_order_leaks=0,
        decision_sha256=digest(rows),
    )


def _archives(root, audit):
    data = s54._read_archive(
        root / CONSTRAINTS,
        "constraints",
        audit,
        ("results", "original_rescored", "exceptions", "folds", "formal_opportunities", "panel", "matched"),
    )
    other = s54._read_archive(
        root / ABLATION,
        "ablation",
        audit,
        ("results", "random_seeds", "contrasts", "paired", "folds", "panel", "selection", "observable"),
    )
    for entry in (data, other):
        _check(entry["preset"], dict(simulation=False, budget=BUDGET, tolerance=s54.TOL), "Replay")
    _require(data["preset"]["axes"] == {k: list(v) for k, v in LEVELS.items()}, "Constraint levels")
    _require(tuple(reversed(data["preset"]["methods"])) == s54.CORE, "Archived controls changed")
    _require(
        other["preset"]["constrained_sha256"] == sha(root / CONSTRAINTS), "Constraint archive mismatch"
    )
    s54._formal(data, audit)
    folds, results, seeds = s54._ablation_audit(other, audit)
    uniform = s55._seed_checks(other, folds, results, seeds, audit)
    return data, other, folds, results, seeds, uniform


def _efficiency(overview):
    """Recompute all targets on the new five-way support, not the V4 frontier."""
    output = []
    for row in overview:
        if (row["axis"], row["level"]) != ("weighted", 1):
            continue
        original = row["methods"]
        cost = {m: -original[m]["saving_pct"] for m in CORE}
        gain = {m: original[m]["gain"] for m in CORE}

        def target(values, methods):
            value = min(values[m] for m in methods)
            return value if value > paper_b_p0.EPS else None

        def scale(values, target, axis, m):
            return None if target is None else values[m] * (target / axis[m])

        c, g = target(cost, CORE), target(gain, CORE)
        methods = {
            m: dict(
                orig_cost_increase_pct=cost[m],
                orig_peak_gain_pp=gain[m],
                efficiency_ratio_pp_per_pct=gain[m] / cost[m] if cost[m] > 0 else None,
                equalized_cost_peak_gain_pp=scale(gain, c, cost, m),
                equalized_peak_cost_increase_pct=scale(cost, g, gain, m),
            )
            for m in CORE
        }
        pairwise = []
        for pair in product(CORE[:3], CORE[3:]):
            cp, gp = target(cost, pair), target(gain, pair)
            pairwise.append(
                dict(
                    left=pair[0],
                    right=pair[1],
                    common_cost_pct=cp,
                    common_peak_pp=gp,
                    peak_gain_pp={m: scale(gain, cp, cost, m) for m in pair},
                    cost_increase_pct={m: scale(cost, gp, gain, m) for m in pair},
                )
            )
        output.append(
            dict(
                bank=MAIN,
                pool=row["pool"],
                confirm=1,
                n=original[V5]["n"],
                c_star_pct=c,
                g_star_pp=g,
                cost_status="matched" if c else "no_positive_overlap",
                peak_status="matched" if g else "no_positive_overlap",
                methods=methods,
                pairwise_targets=pairwise,
            )
        )
    return output


def _pair(setting, left, right, records):
    x = s54._pair(records[left], records[right])
    return dict(
        **setting._asdict(),
        left=left,
        right=right,
        source="V5 and comparator decisions on constraints/panel.csv",
        joint_ok=x["both"],
        left_only_ok=x["only_left"],
        right_only_ok=x["only_right"],
        paired_delta_T_s=x["delta_T"],
        paired_delta_E_s=x["delta_E"],
    )


def _section54(data, replay, extra, results, seeds, audit, contract):
    table = {
        "folds": _index(data["folds"], *GROUP, *FOLD, "method"),
        "traces": _index(data["traces"], *GROUP, *FOLD),
        "results": _index(data["results"], *GROUP, "method"),
        "original_rescored": _index(data["original_rescored"], *GROUP, "method"),
        "exceptions": _index(data["exceptions"], *GROUP, *FOLD, "method", "world"),
    }
    panels = _group(data["panel"], *GROUP[:3])
    _require(set(panels) == set(COHORTS), "Unexpected §5.4 cohort")
    matched = _group(
        [x for x in data["matched"] if x["left"] in CORE[2:] and x["right"] in CORE[2:]], *GROUP
    )
    shared = 0
    scans, supp_scans = ({axis + "_scan": [] for axis in LEVELS} for _ in range(2))
    overview, supp, pairs, fixed, replans = [], [], [], [], []
    names = {"A5o": V5, "A4a": FIXED}
    for s in S54_SETTINGS:
        panel = s54._panel(panels[s[:3]], s)
        records, stats = {}, {}
        goal = s.axis, s.level
        for m in CORE[2:]:
            records[m], stats[m], _ = s54._core_records(s, panel, m, table)
        for pair in matched[s]:
            _check(pair, s54._pair(records[pair["left"]], records[pair["right"]]), s)
        for m in (V5, FIXED):
            records[m], stats[m] = s54._extra_records(s, panel, m, replay, seeds)
            if s.bank == MAIN and s.level in s54.REPLAN.get(s.axis, ()):
                old = s._replace(axis="weighted", level=1)
                decisions = _index(replay[*old, m], *FOLD)
                _require(decisions.keys() == panel.keys(), "Unpaired frozen rules")
                frozen = [
                    x for key, fold in panel.items() for x in s54._apply(fold, decisions[key]).values()
                ]
                replans.append(s54._compare_frozen(s, m, s54._totals(frozen, s.axis), stats[m]))
        include = list(CORE)
        if goal in HEADLINES:
            methods = (
                (*CORE, *s54.EXTRA) if s.bank == MAIN else tuple(names.get(m, m) for m in s54.SUPP_METHODS)
            )
            for m in methods:
                if m not in CORE:
                    records[m], stats[m] = s54._extra_records(s, panel, m, extra, seeds)
                elif m in CORE[3:]:
                    other, summary = s54._extra_records(s, panel, m, extra, seeds)
                    _require(other == records[m], f"Different archived actions {s} {m}")
                    _check(stats[m], summary, (*s, m))
                    shared += 1
                if m not in (V5, FIXED, "A3a"):
                    s54._verify_projected(results[*s, m], stats[m], (*s, m))
            row = dict(**s._asdict(), methods={m: stats[m] for m in methods})
            if s.bank == MAIN:
                overview.append(row)
                if s.axis != "weighted":
                    pairs.extend(_pair(s, names.get(a, a), names.get(b, b), records) for a, b in s54.PAIRS)
                include.extend(("fixed-LOHO", "v2.2-C12"))
                if s.axis == "time_cap":
                    include.append("uniform")
            else:
                supp.append(row)
                if goal == ("time_cap", 180):
                    fixed.extend(_pair(s, m, "fixed-u4", records) for m in (FIXED, V5))
        target = scans if s.bank == MAIN else supp_scans
        target[s.axis + "_scan"].append(dict(**s._asdict(), methods={m: stats[m] for m in include}))
    s54._agreement(
        audit,
        "constraints/matched.csv (archived baselines)",
        sum(map(len, matched.values())),
        len(S54_SETTINGS) * 3,
    )
    audit["shared_control_headline_cells"] = shared
    _require(shared == len(COHORTS) * len(HEADLINES) * 2, "Missing shared baseline cells")
    for name in ("folds", "exceptions", "results", "original_rescored"):
        checked = sum(x["method"] in CORE[2:] for x in data[name])
        s54._agreement(
            audit,
            f"constraints/{name}.csv (archived baselines)",
            len(data[name]) - len(table[name]),
            checked,
        )
    definitions = dict(
        s54.DEFINITIONS,
        cost_peak_efficiency="Use unrounded weighted=1 costs (ratio of totals) and mean peak reductions. "
        "Only positive minima define common targets. Pairwise targets are recomputed separately.",
        mean_queries="Mean billed keys per rotation, including all review attempts.",
        supplementary_2d_overview="Same ten headline rows as supplementary_2d.overview.",
    )
    return dict(
        schema="paper_b_sec54_v5_standardized_metrics_v1",
        audit=audit,
        method_catalog=_catalog(contract, 54),
        definitions=definitions,
        main_5d_overview=overview,
        full_scans_5d=scans,
        cost_peak_efficiency_5d=_efficiency(overview),
        replanning_vs_frozen=replans,
        paired_comparisons_5d=pairs,
        supplementary_2d_overview=supp,
        supplementary_2d=dict(
            bank=SUPP,
            pool=12,
            default_R0=2.0,
            v5_equals_fixed_r=True,
            note="Identical actions, world IDs, attempts and paid ledgers. Count once per review setting.",
            overview=supp,
            full_scans=supp_scans,
            paired_vs_fixed_u4=fixed,
            weighted_010_net_saving_pct=[
                dict(confirm=r["confirm"], **{m: x["saving_pct"] for m, x in r["methods"].items()})
                for r in supp
                if r["axis"] == "weighted" and r["level"] == 0.1
            ],
        ),
    )


def _component_row(s, replay, folds, panel, results, seeds, uniform):
    methods = {}
    ref = results[*s, "uniform"]
    for name in (*VARIANTS, *BASELINES):
        draws = seeds if name == "uniform" else [name]
        source = replay if name in VARIANTS else folds
        steps = [r for m in draws for r in source[*s, m]]
        _require(len(steps) == s55.ROTATIONS[s.bank] * len(draws), f"Missing {s} {name}")
        counts, recall, precision = s55._project(steps, panel)
        values = {k: v / len(draws) if len(draws) > 1 else v for k, v in counts.items()}
        _check(values, {k: ref[k] for k in ("states", "possible", "uncertain")}, s)
        if name in BASELINES:
            _check(
                results[*s, name],
                dict(
                    **values,
                    hit_rate=recall / 100,
                    precision=None if precision is None else precision / 100,
                ),
                (s, name),
            )
        outcome = uniform[s] if name == "uniform" else {k: values[k] for k in s55.COUNTS}
        methods[name] = dict(**outcome, recall_pct=recall, precision_pct=precision)
    row = dict(
        **s._asdict(),
        states=ref["states"],
        opportunities=ref["possible"],
        unknown_opportunities=ref["uncertain"],
        methods=methods,
    )
    if s in s55.MAIN_SETTINGS:
        row["deltas"] = {
            k: s55._delta(methods[FIXED], methods[m], ref["possible"]) for k, m in COMPARISONS.items()
        }
    return row


def _summary(main, seeds):
    result = dict(
        settings=len(main),
        total_hard={m: sum(r["methods"][m]["hard"] for r in main) for m in (FIXED, "uniform")},
        uniform_hard_all_seeds=sum(round(r["methods"]["uniform"]["hard"] * len(seeds)) for r in main),
    )
    for k in COMPARISONS:
        lifts = [r["deltas"][k]["recall_pp"] for r in main]
        result[k] = dict(
            wins=sum(v > 0 for v in lifts),
            ties=lifts.count(0),
            losses=sum(v < 0 for v in lifts),
            mean_recall_lift_pp=mean(lifts),
        )
    return result


def _hierarchy(replay, method):
    rows = [row for s in s55.AUDIT_SETTINGS for row in replay[*s, method]]
    _require(
        Counter(r["bank"] for r in rows) == {MAIN: 60, s55.ITW: 40, s55.I21: 12, SUPP: 300},
        "Incorrect hierarchy denominator",
    )

    def usage(banks):
        group = [dict(r, highest=max(r["H"], r["S"])) for r in rows if r["bank"] in banks]
        out = s55._usage(group)
        for field in ("H", "S", "highest"):
            out[field] = {name: sum(r[field] == i for r in group) for i, name in enumerate(TIERS)}
        return out

    records = []
    for r in rows:
        record = {
            k: r[k]
            for k in (
                *GROUP,
                *FOLD,
                "seed",
                "review_orders",
                "eval_orders",
                "radius",
                "action",
                "ids",
                "conditional",
                "grade",
                "search_q",
                "confirm_q",
                "calls_sha256",
            )
        }
        record.update(
            H=TIERS[r["H"]],
            S=TIERS[r["S"]],
            highest=TIERS[max(r["H"], r["S"])],
            status="pass" if r["ids"] else "reject" if r["attempts"] else "no_candidate",
            attempts=r["attempts"],
        )
        records.append(record)
    return dict(
        total_decisions=len(rows),
        main_5d=dict(
            fzm_5d=usage([MAIN]),
            itw_5d=usage([s55.ITW, s55.I21]),
            combined_5d=usage([MAIN, s55.ITW, s55.I21]),
        ),
        supplementary_2d=dict(fzm_2d=usage([SUPP])),
        decisions=records,
    )


def _bounds(task, panel, sensors, accepted):
    """§5.6.2 equations 3.11–3.13, applied only to the held panel after delivery."""
    eligible = {w: {a for a, x in arms.items() if x["grade"] in accepted} for w, arms in panel.items()}
    groups = defaultdict(list)
    for w in task.pool:
        groups[tuple(w.features[k] for k in sensors)].append(eligible[w.world_id])
    common = [(len(items), set.intersection(*items)) for items in groups.values()]
    arms = task.actions[1:]
    read_max = sum(n for n, actions in common if actions)
    one = max(sum(n for n, actions in common if a in actions) for a in arms)
    unrestricted = replace(task, tau_cond=1 / len(task.pool))
    obs, memo = v4.ObservationModel(tuple(sensors)), {}
    box = 0
    for a in arms:
        allowed = {w for w, actions in eligible.items() if a in actions}
        region = v4.rectangle(unrestricted, obs, allowed, memo)
        if region:
            box = max(box, len(region[0]))
    m = min_box_support(len(task.pool))
    _require(box <= one <= read_max, "Inconsistent pure coverage bounds")
    return dict(
        O=sum(map(bool, eligible.values())),
        K_read=read_max,
        K_one=one,
        K_box=box,
        K_star=box if box >= m else 0,
    )


def _capacity(root, data, panel):
    # Both confirmation designs use the very same two held orders on N=12.
    for r in data["observable"]:
        r["pool"] = r.pop("n")
    observable = _index(data["observable"], *GROUP, *FOLD)
    groups = []
    for s in s55.AUDIT_SETTINGS:
        if s.bank == SUPP or s.confirm != 1 or (s.bank == MAIN and s[3:] != ("time_cap", 120)):
            continue
        parts = _development(root, s.bank)[0]
        rows = []
        for part in parts:
            task = restore_task(part["tasks"][0], s.pool)
            for search, _, _ in rotations(len(part["seeds"]), 1):
                key = (*s, task.history_id, search)
                ref = observable[key]
                row = dict(history=task.history_id, search=search)
                for mode, grades in (("known", ("C1", "C2")), ("optimistic", ("C1", "C2", "?"))):
                    row[mode] = _bounds(task, panel[key], ref["sensors"], grades)
                    _require(row[mode]["K_star"] == ref[mode], f"Archived coverage mismatch {key}")
                rows.append(row)
        totals = {
            mode: {k: sum(r[mode][k] for r in rows) for k in rows[0][mode]}
            for mode in ("known", "optimistic")
        }
        groups.append(
            dict(
                **s._asdict(),
                min_box_support=min_box_support(s.pool),
                states=len(rows) * s.pool,
                unknown_opportunities=totals["optimistic"]["O"] - totals["known"]["O"],
                **totals,
                rotations=rows,
            )
        )
    _require(len(groups) == 5, "Unexpected coverage groups")
    return groups


def _section55(root, data, replay, folds, results, seeds, uniform, audit, contract):
    panel = defaultdict(lambda: defaultdict(dict))
    for r in data["panel"]:
        panel[tuple(r[k] for k in (*GROUP, *FOLD))][r["world"]][r["action"]] = r
    rows = {s: _component_row(s, replay, folds, panel, results, seeds, uniform) for s in s55.AUDIT_SETTINGS}
    main = [rows[s] for s in s55.MAIN_SETTINGS]
    definitions = {
        k: s55.DEFINITIONS[k]
        for k in (
            "states",
            "recall_pct",
            "precision_pct",
            "c2_unique_hit",
            "unsafe",
            "hard",
            "uniform",
            "deltas",
            "total_hard",
        )
    }
    definitions.update(
        component_ablations="Full reference is V5-FixedR. Strict-C1-Only restricts search and verification. "
        "All held panels score C1 and C2. No-Conditional removes the observable axes, including during search.",
        hierarchy="Maximum H and S tiers across all actions and accepted model updates, including assimilated "
        "reviews. Joint, arm-specific and inflated tiers are mutually exclusive within each channel.",
        coverage="Post-hoc pure coverage per rotation. O counts opportunities. K_read groups identical readings. "
        "K_one restricts to one action, K_box to a single interval or rectangle, K_star adds minimum support. "
        "Unknown grades enter only the optimistic bound. The shared Itaewon N=12 held panel is counted once.",
    )
    return dict(
        schema="paper_b_sec55_v5_standardized_metrics_v1",
        audit=audit,
        method_catalog=_catalog(contract, 55),
        definitions=definitions,
        component_ablations_5d=dict(settings=main, summary=_summary(main, seeds)),
        supplementary_2d_ablation=dict(settings=[rows[s] for s in s55.SUPP_SETTINGS]),
        section_5_6_2=dict(
            settings=[rows[s] for s in EXTRA_SETTINGS], coverage_bounds=_capacity(root, data, panel)
        ),
        hierarchical_uncertainty_usage={m: _hierarchy(replay, m) for m in (V5, FIXED)},
    )


@dataclass
class _Case:
    scene: str
    task: object
    macro: dict
    settings: dict
    outcomes: dict
    registration: str


class _CacheGap(KeyError):
    """A missing paid observation cannot be counted as a hold or a completed solve."""


def _native_cell(doc, key, registration):
    phase3_core.checked(doc, "cell_sha256")
    _require(
        tuple(doc[k] for k in phase3_core.CELL_FIELDS) == key
        and doc["registration"] == registration
        and doc["simulation_threads"] == 1
        and doc["platform"] == "linux",
        f"Unmatched paid cell {key}",
    )
    return phase3_core.cache_result(doc)


def _sealed_decisions(root, audit):
    """Use only the pre-existing decision diagnostics, never their held results as model input."""
    from .paper_b_v5_freeze import ARCHIVE, MANIFEST

    path = ARCHIVE / "histories.csv"
    expected = read(root / MANIFEST)["files"][path.name]
    _require(sha(root / path) == expected, "V5 history digest mismatch")
    audit["input_sha256"][str(path)] = expected
    records = {}
    with (root / path).open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            if row["scene"] not in INTERNAL or (
                row["track"],
                row["budget"],
                row["taxonomy"],
                row["mode"],
                row["delivery"],
                row["variant"],
            ) != ("n15", "32", "Tax-S", "M-Mitig", "含即时条件触发", V5):
                continue
            h = row["history"]
            _require(
                h not in records and row["cache_closed"] == "True" and row["cache_misses"] == "0",
                f"Invalid V5 history {h}",
            )
            records[h] = {
                k: json.loads(row[k])
                for k in (
                    "search_by_action",
                    "attempts",
                    "confirmation_queries",
                    "queries_used",
                )
            }
            if h in CASES:
                _require(
                    row["action"] == "u0" and row["triggered"] == "False",
                    f"Unexpected held disposition {h}",
                )
    _require(len(records) == sum(INTERNAL.values()), "Incomplete V5 reference")
    return records


def _add_supplement(case, bank_root, audit):
    """Optionally read already cached n15 outcomes. No cache writer or simulation fallback."""
    task = case.task
    history = task.history_id
    for seed in task.search_seeds[:3]:
        for w, a in product(range(len(task.pool)), task.actions):
            k = (w, a, seed)
            if k in case.outcomes:
                continue
            key = ("n15", history, *k)
            path = phase3_core.cell_path(Path(case.scene + "_ta_val_search"), key)
            if (bank_root / path).is_file():
                doc = read(bank_root / path)
                case.outcomes[k] = _native_cell(doc, key, case.registration)
                audit.setdefault("supplemental_cell_sha256", {})[str(path)] = doc["cell_sha256"]


def _internal_inputs(root, audit, bank_root=None):
    """The relaxation ZIP holds certification margins and incremental paid keys.

    The public scenarios, priors and original n15 purchases are the same bound
    projections used by the relaxation replay. No certification outcome is added
    to the search cache.
    """
    cfg, stage = read(root / REPLAY), read(root / STAGE25)
    source = read(root / OPPORTUNITY)
    _require(sha(root / CELLS) == source["cells_sha256"], "Changed original paid cache")
    with lzma.open(root / CELLS) as f:
        data = json.load(f)
    with ZipFile(root / RELAXATION) as z:
        manifest = _read_member(z, "manifest.json")
        _require(manifest["code"][STAGE25.name] == sha(root / STAGE25), "Changed validation configuration")
        targets = manifest["inputs"]
        extra = _read_member(z, "extra.xz", targets["extra.xz"])
        anchor = _read_member(z, "policy/fzm1-v09-n15.json")["decisions"]["hier"]
    with ZipFile(root / CONSTRAINTS) as z, ZipFile(root / ABLATION) as a:
        fit = _read_member(z, "input/fit.json")
        hashes = _read_member(a, "input/verified/public/manifest.json")["macros"]
    paths = (RELAXATION, STAGE25, OPPORTUNITY, CELLS)
    audit["input_sha256"].update({str(p): sha(root / p) for p in paths})
    public = STAGE2 / "verified/public"
    cases, truth = {}, {}
    for scene, count in INTERNAL.items():
        spec = stage["panels"][scene]
        name = scene + "_ta_val"
        bank = read_bank(root / STAGE2 / "source", name, cfg["archive_sha256"][name])
        audit["input_sha256"][str(STAGE2 / "source" / (name + ".json.xz"))] = cfg["archive_sha256"][name]
        cache = data[scene]
        _require(
            bank["index"] == spec["pool"] and cache["truth_index"] == spec["truth"],
            f"Wrong pool or truth index {scene}",
        )
        for part in bank["parts"]:
            if part["tag"] != "n15":
                continue
            (row,) = part["tasks"]
            task = restore_task(row)
            h = task.history_id
            _require(
                h not in cases
                and len(task.pool) == 32
                and task.budget == BUDGET
                and task.tau_cond == TAU
                and task.metadata["split"] == "validation"
                and task.metadata["noise"] == 0.15
                and len(task.search_seeds) >= 3,
                f"Invalid n15 task {h}",
            )
            _require([w.world_id for w in task.pool] == list(range(32)), f"Reordered scenarios {h}")
            key = digest(row)
            path = public / (key + ".json.gz")
            _require(sha(root / path) == hashes[key], f"Changed public predictions {h}")
            audit["input_sha256"][str(path)] = hashes[key]
            radius = _radius(fit, task)
            _require(radius == stage["calibrated_radii"][task.scene_id], "Validation radius mismatch")
            settings = dict(
                soft=spec["soft"],
                rule=Rule(**stage["anchor"]),
                calibrated=radius,
                focus_after=stage["focus_after"],
                focus_share=stage["focus_share"],
            )
            cells = {}
            for idx, w, a, y in cache["cells"]["n15"][h]:
                _require(
                    0 <= idx < len(task.search_seeds) and 0 <= w < len(task.pool) and a in task.actions,
                    "Invalid paid key",
                )
                if idx >= 3:
                    continue
                k = (w, a, task.search_seeds[idx])
                _require(k not in cells, f"Duplicate paid key {h} {k}")
                cells[k] = branch(y)
            cases[h] = _Case(
                scene, task, get_macro(row, root / public), settings, cells, cache["registration"]
            )
            if h in CASES:
                truth[h] = cache["mode"], cache["truth_hashes"][h]
        _require(sum(c.scene == scene for c in cases.values()) == count, f"Incomplete {scene} n15 panel")
    for scene, tag, h, w, a, seed, doc in extra:
        if tag != "n15":
            continue
        case = cases[h]
        k = (w, a, seed)
        _require(
            scene == case.scene
            and seed in case.task.search_seeds[:3]
            and a in case.task.actions
            and 0 <= w < 32,
            f"Invalid extra branch {h} {k}",
        )
        value = compact(_native_cell(doc, (tag, h, *k), case.registration))
        if k in case.outcomes:
            _require(compact(case.outcomes[k]) == value, f"Conflicting paid observations {h} {k}")
        else:
            case.outcomes[k] = branch(value)
    if bank_root is not None:
        for case in cases.values():
            _add_supplement(case, Path(bank_root), audit)
    return cases, truth, anchor


def _validate_held(root, cases, truth, audit):
    """Only after search, verify the held world identities and re-create the sealed field readings."""
    with ZipFile(root / RELAXATION) as z, ZipFile(root / CONSTRAINTS) as c:
        expected = _read_member(z, "manifest.json")["inputs"]["held.xz"]
        held = _read_member(z, "held.xz", expected)
        panel = _read_member(c, "input/panel.json.gz")
    stage = read(root / STAGE25)
    _check(panel, {k: stage["panels"]["fzm"][k] for k in ("pool", "truth")}, "Fuzimiao panel")
    for scene in INTERNAL:
        key, histories = held[scene]
        _require(
            key == stage["panels"][scene]["pool"]
            and set(histories) == {h for h, x in cases.items() if x.scene == scene},
            "Unmatched certification histories",
        )
        for h, measurements in histories.items():
            task = cases[h].task
            for w, (identity, seed, margins) in zip(task.pool, measurements, strict=True):
                _require(
                    identity == digest(dict(w.features))
                    and set(margins) == set(task.actions)
                    and seed == task.certification_seeds[0]
                    and seed not in task.search_seeds,
                    f"Unmatched certification world {h}/{w.world_id}",
                )
                if scene == "fzm":
                    cell = panel["histories"][h]["worlds"][w.world_id]
                    _require(
                        cell["features"] == w.features and cell["seed"] == seed, "Different field panel"
                    )
    preset, protocol, enrolled = stage25_selection._design(root, "fzm")
    for p in (PRESETS / "fzm_ta_val_search.json", preset["protocol"], preset["histories_file"]):
        audit["input_sha256"][str(p)] = sha(root / p)
    readings = {}
    for h, (mode, expected) in truth.items():
        observed = stage25_selection.fuzimiao.hidden_truth_state(enrolled[h], protocol, mode=mode)
        _require(digest(observed) == expected, f"Hidden readings mismatch {h}")
        readings[h] = {k: observed[k] for k in FEATURES}
    audit["held_worlds_verified"] = len(cases) * 32
    return readings


def _paid(case, history, w, action, seed):
    _require(history == case.task.history_id and seed in case.task.search_seeds[:3], "Invalid paid stream")
    key = (w, action, seed)
    if key not in case.outcomes:
        raise _CacheGap(key)
    return case.outcomes[key]


def _timing_stats(rows):
    values = [r["solver_ms"] for r in rows if r["solver_ms"] is not None]
    prefixes = [r["time_to_request_23_ms"] for r in rows if "time_to_request_23_ms" in r]
    _require(all(math.isfinite(t) and t > 0 for t in values), "Invalid wall time")
    _require(all(math.isfinite(t) and t > 0 for t in prefixes), "Invalid prefix time")
    return dict(
        histories=len(rows),
        completed=len(values),
        incomplete=len(rows) - len(values),
        mean_solver_ms=mean(values) if values else None,
        median_solver_ms=median(values) if values else None,
        p95_solver_ms=float(np.percentile(values, 95)) if values else None,
        min_solver_ms=min(values, default=None),
        max_solver_ms=max(values, default=None),
        mean_queries=mean(r["queries"] for r in rows if r["solver_ms"] is not None) if values else None,
        common_prefix=dict(
            n=len(prefixes),
            mean_ms=mean(prefixes) if prefixes else None,
            median_ms=median(prefixes) if prefixes else None,
            p95_ms=float(np.percentile(prefixes, 95)) if prefixes else None,
        ),
    )


def _missing_keys(case, ref, first_missing):
    """List the observed gap and other known review gaps, without guessing search keys."""
    keys = {first_missing}
    for d in ref["attempts"]:
        for w, u, seed in product(
            d["witnesses"], ("u0", d["action"]), case.task.search_seeds[1 : 1 + d["orders"]]
        ):
            if (w, u, seed) not in case.outcomes:
                keys.add((w, u, seed))
    return [list(k) for k in sorted(keys)]


def _time_one(case, ref):
    task = case.task
    h = task.history_id
    adapter = Public(task, case.macro)
    method = PhysResActiveV5(**case.settings)
    row = dict(scene=case.scene, history=h, solver_ms=None, queries=ref["queries_used"])

    def lookup(*k):
        if ledger.queries_used == 22:
            row["time_to_request_23_ms"] = (perf_counter_ns() - started) / 1e6
        return _paid(case, *k)

    ledger = PricedQueryLedger(task, lookup)
    try:
        started = perf_counter_ns()
        result = method(task, adapter, ledger)
        elapsed = perf_counter_ns() - started
    except _CacheGap as exc:
        row["first_missing_key"] = list(exc.args[0])
        row["missing_keys"] = _missing_keys(case, ref, exc.args[0])
    else:
        diag = phase3_core.plain(result.diagnostics)
        _check(diag, ref, h)
        row["solver_ms"] = elapsed / 1e6
    calls = [r.key for r in ledger.call_log if r.charged and not r.error]
    row["available_queries"] = len(calls)
    _require(
        len(calls) == len(set(calls)) and all(k[2] in task.search_seeds[:3] for k in calls),
        f"Invalid validation ledger {h}",
    )
    return row, [k for k in calls if k[2] == task.search_seeds[0]]


def _time_histories(cases, references):
    """Time native V5 calls without tracing, scoring, disk I/O or parallel solves."""
    _require(cases.keys() == references.keys(), "History scope differs from sealed decisions")
    rows, searches = [], {}
    for h, case in cases.items():
        ref = references[h]
        row, search = _time_one(case, ref)
        if h in CASES:
            _require(
                len(search) == CHECKPOINT and Counter(k[1] for k in search) == ref["search_by_action"],
                f"Incomplete checkpoint prefix {h}",
            )
            searches[h] = search
        rows.append(row)
    stats = {s: _timing_stats([r for r in rows if r["scene"] == s]) for s in INTERNAL}
    return dict(
        method=V5,
        track="n15",
        budget=BUDGET,
        taxonomy="Tax-S",
        solver_mode="socp",
        scope="Serial perf_counter_ns around one PhysResActiveV5 call per history, with preloaded public "
        "predictions and paid outcomes. Excludes file reads, scoring and trace extraction. "
        "Only completed decisions enter solver_ms statistics. The common prefix measures time to "
        "the request for key 23, before the backend returns it. Missing keys include the first gap "
        "and all known reviews. Subsequent search gaps are unknown until replay resumes.",
        runtime=dict(
            python=platform.python_version(),
            system=platform.system(),
            architecture=platform.machine(),
            numpy=np.__version__,
            scipy=scipy.__version__,
            threads={
                k: os.environ.get(k)
                for k in (
                    "OPENBLAS_NUM_THREADS",
                    "OMP_NUM_THREADS",
                    "VECLIB_MAXIMUM_THREADS",
                    "MKL_NUM_THREADS",
                )
            },
        ),
        all=_timing_stats(rows),
        **stats,
        histories=rows,
    ), searches


def _candidate(design):
    if design is None:
        return None
    return dict(
        action=design.action,
        grade=design.grade,
        support=len(design.worlds),
        covered_worlds=list(design.worlds),
        box_bounds={k: list(v) for k, v in design.box.items()},
        witnesses=list(design.witnesses),
    )


def _radii(model):
    return {a: float(model.safety_model("H", a)[2]) for a in model.task.actions}


def _rank_rows(frame):
    """Observe the frozen price-adjusted variance reductions before argmax.

    next_query returns only the maximum. As in analysis.decision_geometry,
    inspect the vector on return, here for *both* calls inside V5.acquire.
    This neither patches the method nor changes its tie breaking.
    """
    values = frame.f_locals
    _require(frame.f_back.f_code is gate.acquire.__code__, "Unexpected acquisition caller")
    factor = 0.25 if frame.f_back.f_locals["penalized"] else 1.0
    for j, index in enumerate(values["ix"]):
        if values["ok"][j]:
            w, a = values["model"].cells[index]
            rank = float(values["rank"][j])
            _require(math.isfinite(rank) and rank >= 0, "Invalid acquisition score")
            yield dict(
                world=w,
                action=a,
                cost=int(values["cost"][j]),
                unpenalized=rank,
                factor=factor,
                raw=rank * factor,
            )


def _scores(rows, block, pool):
    raw = [0.0] * pool
    cells = set()
    for row in rows:
        w, a = row["world"], row["action"]
        _require((w, a) not in cells, "Candidate scored twice")
        cells.add((w, a))
        raw[w] = max(raw[w], row["raw"])
    peak = max(raw)
    winner = list(block[-1][:2]) if block else None
    _require(bool(rows) == bool(block), "Missing score vector")
    if block:
        best = max(rows, key=lambda r: r["raw"])
        _require(
            [best["world"], best["action"]] == winner and best["cost"] == len(block),
            "Dead-arm score or purchase cost differs from V5",
        )
    return dict(
        remaining_candidates=len(rows),
        max_score=peak,
        scenario_scores_raw=raw,
        scenario_scores_normalized=[v / peak if peak else 0.0 for v in raw],
        acquisition_argmax=winner,
        candidate_scores=rows,
    )


def _observe_gate(case):
    """Capture search boundaries and confirmation updates in a separate, untimed V5 call."""
    task, settings = case.task, case.settings
    ledger = PricedQueryLedger(task, lambda *k: _paid(case, *k))
    snapshots, scores, reviews = {}, {}, []
    pending = []

    def capture(frame, event, result):
        if event != "return" or result is None:
            return
        code = frame.f_code
        if code is v4.next_query.__code__:
            pending.extend(_rank_rows(frame))
        elif code is gate.acquire.__code__:
            n = len(frame.f_locals["model"].observations)
            scores[n] = _scores(pending.copy(), result, len(task.pool))
            pending.clear()
        elif code is gate.posterior.__code__:
            model = frame.f_locals["model"]
            if not reviews:
                snapshots[len(model.observations)] = model, result
        elif code is gate.assimilate.__code__:
            new = frame.f_locals["new"]
            selected = frame.f_back.f_locals["d"]
            reviews.append(
                dict(
                    **_candidate(selected),
                    charged_keys=[list(k) for k in new],
                    assimilated_keys=[list(k) for k in new if k in result.observations],
                    model_size_before=len(frame.f_locals["model"].observations),
                    model_size_after=len(result.observations),
                )
            )

    original = sys.getprofile()
    try:
        sys.setprofile(capture)
        PhysResActiveV5(**settings)(task, Public(task, case.macro), ledger)
    except _CacheGap:
        # Only a missing review can be supplemented by a sealed confirmation
        # summary. An incomplete search will fail the prefix checks below.
        _require(task.history_id == CASES[1] and CHECKPOINT in snapshots, "Incomplete trace")
    finally:
        sys.setprofile(original)
    calls = [x.key for x in ledger.call_log if x.charged and not x.error]
    _require(not pending and sorted(snapshots) == [*sorted(scores), CHECKPOINT], "Incomplete search blocks")
    return snapshots, scores, reviews, calls


def _diagnostic_score(model, info, obs, settings, n):
    """Score a partial purchase or the checkpoint without billing or feeding it back."""
    rows = []

    def capture(frame, event, result):
        if event == "return" and result is not None and frame.f_code is v4.next_query.__code__:
            rows.extend(_rank_rows(frame))

    prev = sys.getprofile()
    try:
        sys.setprofile(capture)
        limit = BUDGET - 4
        block = gate.acquire(
            model, info, obs, {}, limit - n, limit, settings, _policy(len(model.task.pool))
        )
    finally:
        sys.setprofile(prev)
    return _scores(rows, block, len(model.task.pool))


def _v4_check(case, anchor, steps):
    """Replay V4 independently against the ZIP's hierarchical policy ledger."""
    task = replace(case.task, search_seeds=case.task.search_seeds[:2], certification_seeds=())
    ledger = PricedQueryLedger(task, lambda *k: _paid(case, *k))
    v4.PhysResActiveV4(variant="A5o", **case.settings)(task, Public(task, case.macro), ledger)
    purchases = {r.key: r.outcome for r in ledger.call_log if r.charged}
    keys = list(map(list, purchases))
    _require(
        keys == anchor["calls"] and keys[:7] == [s["query"] for s in steps[:7]], "V4/V5 prefix changed"
    )
    model = v4.LayeredModel(
        task,
        case.macro,
        soft=case.settings["soft"],
        radius=case.settings["calibrated"],
        solver_mode="socp",
        enable_signed_low_rank=True,
    ).hypothetical_update(dict(list(purchases.items())[:7]))
    radii = _radii(model)
    _require(
        radii == steps[6]["hard_radii"]
        and all(round(v, 4) == (0.7974 if a == "u5" else 0.1592) for a, v in radii.items()),
        "V4/V5 hard radii mismatch",
    )
    return dict(
        reference="policy/fzm1-v09-n15.json / hier",
        verified_v4_queries=len(keys),
        first_seven_identical=True,
        first_seven_queries=keys[:7],
        step_7_radii_identical=True,
        v4_step_7_hard_radii=radii,
    )


def _check_witnesses(case, attempt):
    """Separately verify each archived witness with a complete paid pair."""
    task = case.task
    seeds = task.search_seeds[1 : 1 + attempt["orders"]]
    evidence = []
    for w in attempt["witnesses"]:
        d = SimpleNamespace(action=attempt["action"], grade=attempt["grade"], witnesses=(w,))
        keys = v4.confirm_keys(d, seeds)
        missing = [list(k) for k in keys if k not in case.outcomes]
        if missing:
            evidence.append(dict(world=w, status="missing", missing_keys=missing))
            continue
        checks = {k: _paid(case, task.history_id, *k) for k in keys}
        failed = gate.verify(task, d, seeds, checks, case.settings)
        _require(failed.get(w) == attempt["failed"].get(str(w)), "Sealed witness result changed")
        evidence.append(dict(world=w, status="reject" if failed else "pass", reason=failed.get(w)))
    return evidence


def _trace(case, search, ref, readings, anchor):
    h, task, settings = case.task.history_id, case.task, case.settings
    snapshots, scores, reviews, calls = _observe_gate(case)
    _require(calls[:CHECKPOINT] == search and len(search) == CHECKPOINT, "Instrumented search drift")
    policy = _policy(len(task.pool))
    obs = v4.ObservationModel(tuple(v4.feature_hints(Public(task, case.macro), task)))
    _require(set(obs.verifiable_features) == set(FEATURES), "Unexpected field readings")
    coordinates = [dict(world=w.world_id, **{k: w.features[k] for k in FEATURES}) for w in task.pool]
    steps = []
    for n, key in enumerate(search, 1):
        if n in snapshots:
            model, info = snapshots[n]
            _require(list(model.observations) == search[:n], "Trace contains future data")
        else:
            # A two-key block is conditioned atomically in the online method.
            # The intermediate one-key reconstruction is never passed back.
            model = gate.LayeredModel(
                snapshots[CHECKPOINT][0].task,
                case.macro,
                soft=settings["soft"],
                radius=settings["calibrated"],
                solver_mode="socp",
                enable_signed_low_rank=True,
            ).hypothetical_update({k: case.outcomes[k] for k in search[:n]})
            info = gate.posterior(model, settings["rule"], set())
        plans = gate.plans(model, info, settings["rule"], obs, {}, policy)
        lead = min(plans, key=lambda d: d.priority, default=None)
        record = dict(n=n, query=list(key), hard_radii=_radii(model), leading_rule=_candidate(lead))
        if n == CHECKPOINT:
            target, source = None, "checkpoint"
        elif n in scores:
            end = min(i for i in snapshots if i > n)
            target, source = list(search[end - 1][:2]), "acquisition"
            _require(scores[n]["acquisition_argmax"] == target, f"Wrong target at {h}/{n}")
        else:
            target = list(search[n][:2])
            source = "initial_tails" if n == 1 else "pending_pair"
        record.update(
            selection_source=source,
            next_selected=target,
            next_paid_key=list(search[n]) if n < CHECKPOINT else None,
        )
        if h == CASES[0]:
            record.update(scores[n] if n in scores else _diagnostic_score(model, info, obs, settings, n))
            record["score_source"] = "online" if n in scores else "prefix_diagnostic"
        steps.append(record)

    attempts = []
    for i, archived in enumerate(ref["attempts"]):
        _require(archived["search_queries"] == CHECKPOINT, "Unexpected review checkpoint")
        item = dict(attempt=i + 1, **archived, witness_checks=_check_witnesses(case, archived))
        if i < len(reviews):
            _check(reviews[i], {k: archived[k] for k in ("action", "grade", "support", "witnesses")}, h)
            item.update(reviews[i], source="v5_gate replay and sealed decision")
        else:
            _require(h == CASES[1] and len(calls) < ref["queries_used"], "Missing replayed confirmation")
            item["source"] = "sealed V5 decision"
        attempts.append(item)
    _require(len(attempts) == 2 and len(reviews) <= len(attempts), "Unexpected review count")
    _check(
        steps[-1]["leading_rule"],
        {k: attempts[0][k] for k in ("action", "grade", "support", "witnesses")},
        h,
    )
    checkpoint = dict(
        n=CHECKPOINT,
        confirmation_queries=ref["confirmation_queries"],
        queries_used=ref["queries_used"],
        attempts=attempts,
        attempts_replayed=len(reviews),
        status="reject",
        issued_action="u0",
        held_triggered=False,
        held_action="u0",
    )
    result = dict(
        history=h,
        method=V5,
        track="n15",
        budget=BUDGET,
        taxonomy="Tax-S",
        radius=settings["calibrated"],
        search_seed=task.search_seeds[0],
        confirmation_seeds=list(task.search_seeds[1:3]),
        scenarios=coordinates,
        held_truth=readings,
        steps=steps,
        checkpoint=checkpoint,
    )
    if h == CASES[0]:
        first, second = attempts
        _require(
            [x["status"] for x in attempts] == ["pass", "pass"]
            and [x["support"] for x in attempts] == [12, 19]
            and first["model_size_after"] == second["model_size_before"] > CHECKPOINT
            and [k for x in attempts for k in x["charged_keys"]] == list(map(list, calls[CHECKPOINT:])),
            "Missing V5 confirmation expansion",
        )
        triggered = all(lo <= readings[k] <= hi for k, (lo, hi) in second["box_bounds"].items())
        _require(not triggered, "Expanded rule differs from the held disposition")
        checkpoint.update(
            status="pass",
            issued_action=second["action"],
            held_triggered=triggered,
            held_action=second["action"] if triggered else "u0",
        )
    else:
        _require(all(a["status"] == "reject" for a in attempts), "Unexpected v09 confirmation")
        result["v4_comparison"] = _v4_check(case, anchor, steps)
    return result


def _crosscheck(section54, section55):
    """The two independently scored held panels must agree on the shared decisions."""
    left = section54["main_5d_overview"] + section54["supplementary_2d_overview"]
    right = _index(
        section55["component_ablations_5d"]["settings"]
        + section55["supplementary_2d_ablation"]["settings"],
        *GROUP,
    )
    count = 0
    for row in left:
        key = tuple(row[k] for k in GROUP)
        for method in (V5, FIXED):
            a = row["methods"][method]
            b = right[key]["methods"][method]
            _check(right[key], dict(states=a["n"], opportunities=a["opportunities"]), key)
            _check(
                b,
                dict(
                    hit=a["ok"],
                    unsafe=a["harm"],
                    **{k: a[k] for k in ("hard", "failed", "acted", "recall_pct", "precision_pct")},
                ),
                (key, method),
            )
            count += 1
    _require(count == 40, "Missing shared headline cells")
    return count


def _tables(root, rows, freeze, contract):
    paths = (
        reporting.CONTRACT_RELPATH,
        reporting.FREEZE_RELPATH,
        reporting.V5_FREEZE_RELPATH,
        CONSTRAINTS,
        ABLATION,
        REPLAY,
    )
    audit = dict(
        simulation_runs=0,
        freeze=freeze,
        contract_version=contract["version"],
        input_sha256={str(p): sha(root / p) for p in paths},
        module_sha256=sha(__file__),
        csv_manifest_rows={},
        comparisons={},
        scope="Both reports check the shared ZIP inputs. CSV agreement counts checks of archived "
        "controls and common inputs. Each new V5 decision is checked against its rotation split.",
        v5_policy=dict(
            budget=BUDGET,
            checkpoint=CHECKPOINT,
            tau_cond=TAU,
            min_box_support={str(n): min_box_support(n) for n in (12, 32, 96)},
            fixed_radius=2.0,
            dead_arm=True,
            n_dead=2,
            dead_arm_factor=0.25,
            assimilation="v5_gate.assimilate",
            rotation_reviews="Cap by available orders in single review. Require both orders in double "
            "review. Reserve four queries per required order.",
        ),
    )
    data, other, folds, results, seeds, uniform = _archives(root, audit)
    replay = _audit_rotations(rows, data, other)
    section54 = _section54(data, replay, folds, results, seeds, audit, contract)
    section55 = _section55(root, other, replay, folds, results, seeds, uniform, audit, contract)
    checks = audit["comparisons"].values()
    audit.update(
        shared_v5_headline_cells=_crosscheck(section54, section55),
        csv_rows_compared=sum(x["rows_checked"] for x in checks),
        uniform_seeds=list(seeds),
        unique_decisions_both_reports=len(rows),
    )
    audit["csv_agreement_pct"] = 100 * sum(x["matched"] for x in checks) / audit["csv_rows_compared"]
    for section, settings, methods in (
        (section54, S54_SETTINGS, VARIANTS[:2]),
        (section55, s55.AUDIT_SETTINGS, VARIANTS),
    ):
        selected = [r for s, m in product(settings, methods) for r in replay[*s, m]]
        section["audit"] = dict(
            audit,
            input_sha256=audit["input_sha256"].copy(),
            settings=len(settings),
            rotations=_rotation_stats(selected),
        )
    return section54, section55


def _mechanisms(root, report, bank_root):
    audit = report["audit"]
    cases, truth, anchor = _internal_inputs(root, audit, bank_root)
    refs = _sealed_decisions(root, audit)
    timing, searches = _time_histories(cases, refs)
    readings = _validate_held(root, cases, truth, audit)
    report["online_trajectories"] = {
        h: _trace(cases[h], searches[h], refs[h], readings[h], anchor) for h in CASES
    }
    report["kernel_solver_efficiency"] = dict(stage25_n15=timing)
    report["definitions"].update(
        query="Each paid key is [world, action, seed]. World indices run from 0 to 31. "
        "The n-th step follows purchase n. next_selected is the active target [world, action], "
        "next_paid_key can first bill the matching baseline. Both are null at the checkpoint.",
        acquisition="remaining_candidates counts affordable active (world, action) pairs after screening "
        "and focus. raw is the frozen variance reduction per new key times the dead-arm factor. "
        "Candidate maxima per world are zero-filled, indexed by world and divided by max_score.",
        score_source="online marks actual acquisition calls. prefix_diagnostic uses only the first n keys "
        "inside a two-key block or at the checkpoint. Its argmax does not change the pending "
        "purchase or the checkpoint. leading_rule applies the exact checkpoint planner at "
        "each prefix. A null rule means no qualifying candidate.",
        box_bounds="Inclusive lower and upper field readings. square_blind_stock_people is in people "
        "and crossing_people_min in people/min. A missing axis is unrestricted.",
        hard_radii="RKHS radii from safety_model('H', action), including u0, after the indicated prefix.",
        witness_checks="Post-hoc replay of gate.verify on each complete paid witness pair. The source "
        "field distinguishes full replay from a sealed attempt summary.",
        held_truth="Reconstructed from the registered hidden truth after search and verified against its "
        "digest. held.xz checks the separate certification worlds and seeds.",
    )


def build_reports(workspace=ROOT, *, workers=1, bank_root=None):
    """Return both JSON-ready projections. The optional cached bank is strictly read-only."""
    root = Path(workspace)
    freeze = reporting.validate_v5_freeze_alignment(root)
    _require(
        freeze["v5_sources_verified"] == 4 and freeze["sealed_archive_verified"],
        "The four V5 files and the sealed confirmation reference are required",
    )
    contract = reporting.load_contract(root)
    for scene in ("fzm", "itw", "fzm_2d"):
        primary = scene != "fzm_2d"
        _check(
            reporting.scene_spec(scene, contract),
            dict(
                latent_dim=5 if primary else 2,
                included_in_primary_tables=primary,
                role="development_primary" if primary else "supplementary_controlled_2d",
            ),
            scene,
        )
    rows = replay_rotations(root, workers=workers)
    section54, section55 = _tables(root, rows, freeze, contract)
    _mechanisms(root, section55, bank_root)
    _require(freeze == reporting.validate_v5_freeze_alignment(root), "Freeze changed during replay")
    return section54, section55


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--workers", type=int, default=1, help="Offline rotation workers. Timing stays serial."
    )
    parser.add_argument("--bank-root", type=Path, help="Local parent of the fzm/itw_ta_val_search caches")
    args = parser.parse_args()
    reports = build_reports(workers=args.workers, bank_root=args.bank_root)
    hashes = [digest(report) for report in reports]
    for path, report, expected in zip((SEC54_OUTPUT, SEC55_OUTPUT), reports, hashes, strict=True):
        write(ROOT / path, report)
        _require(digest(read(ROOT / path)) == expected, f"JSON readback failed for {path}")
        print(f"Wrote {path} ({report['audit']['rotations']['decisions']} offline decisions)")
    stats = reports[1]["kernel_solver_efficiency"]["stage25_n15"]["all"]
    print(
        f"Completed {stats['completed']}/{stats['histories']} timed V5 solves. "
        f"{stats['incomplete']} missing paid data. Zero simulations."
    )


if __name__ == "__main__":
    main()
