"""Offline Phase 2 diagnostics on complete, already scored development histories."""

from collections import Counter, defaultdict
from collections.abc import Mapping
from dataclasses import replace
from statistics import mean, median

import numpy as np

from ..evaluation import monotone_certification, urban_prefix_calibration
from ..evaluation.urban_oracle_v2 import classify_history_v2, classify_panel_v2
from ..methods.assessment.paper_b_v2.contracts import BASELINE, finite
from ..methods.assessment.paper_b_v2.physres_v3 import RESOLUTION_STATUSES
from ..methods.assessment.paper_b_v2.registry import builtin_method_registry
from ..methods.assessment.paper_b_v2.sampling import split_online
from ..observations import urban_compatibility
from .paper_b_v2_diagnostic import METHODS, _num, _pct, _ratio, _require, _table
from .paper_b_v2_multi_order import (
    ExecutedPolicyEvaluator, MultiOrderHistory, MultiOrderReplay, _PublicMacroCache,
    _fold_label, _indices, _order_panel, _splits,
)


_HIER = dict(hierarchical_relaxation=True, cond_coverage_rank=True)
DEFAULT_METHOD_SPECS = (
    *((name, name, {}) for name in ("u0", "B2", "B3", "B4", "B6", "B7", "Ours-v2.2", "Ours-v3")),
    ("Ours-v3-hier", "Ours-v3", _HIER),
    ("Ours-v3-hier-noLowRank", "Ours-v3", dict(_HIER, enable_signed_low_rank=False,
                                               match_low_rank_diagonal=True)),
    ("Ours-v3-hier-linear", "Ours-v3", dict(_HIER, solver_mode="linear")),
)


def _validate_histories(histories):
    _require(histories and len({h.task.history_id for h in histories}) == len(histories)
             and len({(h.task.scene_id, h.track) for h in histories}) == 1,
             "Require unique histories from one scene and track")
    for h in histories:
        worlds = {w.world_id for w in h.task.pool}
        n = len(h.native_seeds)
        _require(n >= 3 and len(set(h.native_seeds)) == n == len(h.outcomes)
                 and all(set(order) == worlds and all(set(row) == set(h.task.actions)
                         for row in order.values()) for order in h.outcomes),
                 f"Missing orders, duplicate seeds or incomplete panel: {h.task.history_id}")


def _pruning_replay(h, band):
    task, seeds = h.task, h.native_seeds
    worlds = tuple(w.world_id for w in task.pool)
    orders = [_order_panel(order) for order in h.outcomes]
    full = {w: {a: {s: panel[w][a] for s, panel in zip(seeds, orders)}
                for a in task.actions} for w in worlds}
    args = task.actions, task.hurdles, task.centre.world_id, h.verification or {}
    reference = classify_history_v2(full, *args, seeds, task.tau_cond)
    observed = defaultdict(dict)
    for seed, order in zip(seeds, orders):
        for w, a, s in monotone_certification.pending_cells_for_order(worlds, task.actions, observed, seed):
            observed[w, a][s] = order[w][a]
    pruned, ledger = monotone_certification.aggregate_pruned_panel(worlds, task.actions, seeds, observed)
    result = classify_panel_v2(pruned, *args, task.tau_cond)
    critical = flips = 0
    for w in worlds:
        for a, replicates in full[w].items():
            margins = [r["margin"] for r in replicates.values()]
            critical += sum(abs(m) <= band for m in margins)
            flips += int(min(margins) <= 0 < max(margins))
            # Check every membership bit including u0, independently of aggregate rates.
            if (max(margins) <= 0) != (pruned[w][a]["margin"] <= 0):
                raise AssertionError(f"Pruning changed safety: {task.history_id}/{w}/{a}")
    pooled = {k: v for k, v in reference.items()
              if k not in ("regime_by_order", "seed_agreement_rate", "seed_boundary")}
    if result != pooled or ledger["executed_branches"] != sum(map(len, observed.values())):
        raise AssertionError(f"Pruning changed classification or branch counts: {task.history_id}")
    pairs = len(worlds) * len(task.actions)
    return dict(history_id=task.history_id, pool_size=len(worlds), orders=len(seeds),
                regime=reference["regime"], pruned_regime=result["regime"],
                regime_equal=True, u0_safe_set_equal=True, intervention_safe_sets_equal=True,
                bit_exact=True, critical_band_cells=critical, world_action_pairs=pairs,
                critical_band_fraction=critical/ledger["full_panel_branches"],
                cross_order_flips=flips, cross_order_flip_rate=flips/pairs,
                savings_pct=100*ledger["pruning_savings_fraction"], **ledger)


def _pool_totals(rows):
    totals = {k: sum(r[k] for r in rows) for k in (
        "full_panel_branches", "executed_branches", "pruned_branches",
        "critical_band_cells", "world_action_pairs", "cross_order_flips")}
    n = totals["full_panel_branches"]
    return dict(**totals, histories=len(rows), bit_exact=all(r["bit_exact"] for r in rows),
                critical_band_fraction=totals["critical_band_cells"]/n,
                cross_order_flip_rate=totals["cross_order_flips"]/totals["world_action_pairs"],
                savings_pct=100*totals["pruned_branches"]/n)


def audit_pool_scaling_and_pruning(histories: list[MultiOrderHistory], *, critical_band=0.15):
    """Count near-zero order cells and world/action pairs with any safety flip."""
    _validate_histories(histories)
    _require(finite(critical_band, nonnegative=True), "Invalid critical band")
    rows = [_pruning_replay(h, critical_band) for h in histories]
    groups = defaultdict(list)
    for r in rows:
        groups[str(r["pool_size"])].append(r)
    return dict(scene_id=histories[0].task.scene_id, track=histories[0].track,
                critical_band=critical_band, **_pool_totals(rows),
                by_pool_size={k: _pool_totals(v) for k, v in groups.items()},
                per_history={r["history_id"]: r for r in rows})


def _specs(method_specs):
    """Accept the multi-order (label, method, settings) triples or a subset of labels."""
    defaults = {label: (base, opts) for label, base, opts in DEFAULT_METHOD_SPECS}
    if method_specs is None:
        return DEFAULT_METHOD_SPECS
    specs = []
    for item in method_specs:
        if isinstance(method_specs, Mapping):
            label, spec = item, method_specs[item]
            if isinstance(spec, Mapping):
                base, initial = defaults.get(label, (label, {}))
                opts = {**initial, **spec}
            else:
                base, opts = spec
        elif isinstance(item, str):
            _require(item in defaults, f"Unknown audit method: {item}")
            label, (base, opts) = item, defaults[item]
        else:
            label, base, opts = item
        _require(label and base in METHODS and isinstance(opts, Mapping), "Invalid method specification")
        specs.append((label, base, dict(opts)))
    _require(specs and len({s[0] for s in specs}) == len(specs), "Require unique method labels")
    return specs


def _online_task(replay, budget, method, options):
    """Never let unused confirmation orders become extra search replicates."""
    task = replay.fold_task(0 if method in ("u0", "B2") else budget)
    if method in ("B6", "B7"):
        reserved = split_online(task, confirmation_reps=options.get("confirmation_reps", 1),
                                k=options.get("k_cert", 2)).confirmation
    elif method in ("Ours-v2.2", "Ours-v3"):
        options.setdefault("confirmation_reps", len(replay.confirm_seeds))
        reserved = replay.confirm_seeds[:options["confirmation_reps"]]
    else:
        reserved = ()
    return replace(task, search_seeds=(replay.search_seed, *reserved))


def _method_summary(rows):
    # Keep fold weighting and the held-order regime mask of the common evaluator.
    stats = ExecutedPolicyEvaluator.summarize(rows)
    elapsed = [r["wall_s"] for r in rows]
    statuses = Counter(r["resolution_status"] for r in rows)
    triggers = stats["triggered_interventions"]
    hits = sum(r["executed_policy"]["guaranteed"]["hits"] for r in rows)
    return dict(folds=len(rows), policy_svr=stats["policy_svr"], policy_aiar=stats["policy_aiar"],
                queries_mean=mean(r["queries"] for r in rows),
                wall_s=dict(mean=mean(elapsed), p95=float(np.percentile(elapsed, 95)), max=max(elapsed)),
                resolution_status={s: statuses[s] for s in RESOLUTION_STATUSES},
                resolution_unreported=statuses[None], regime_ii_folds=stats["ii_folds"],
                regime_ii_recall=stats["ii_rule_recall"], trigger_count=triggers, trigger_hits=hits,
                trigger_precision=_ratio(hits, triggers))


def audit_methods_and_budget_ladder(histories: list[MultiOrderHistory], adapter, *,
                                    budgets=(12, 16, 24, 32, 48, 64, 96), method_specs=None,
                                    obs_model=None, protocol="auto"):
    """Score guaranteed execution on distinct held orders. No native simulations."""
    _validate_histories(histories)
    budgets = tuple(budgets)
    _require(budgets and all(type(b) is int and b > 0 for b in budgets)
             and len(set(budgets)) == len(budgets), "Require distinct positive budgets")
    specs = _specs(method_specs)
    registry = builtin_method_registry(include_v22=True, include_v3=True)
    cache = _PublicMacroCache(adapter)
    evaluator = ExecutedPolicyEvaluator(adapter, obs_model)
    panels = defaultdict(lambda: defaultdict(list))
    folds = {}
    for h in histories:
        hid, n = h.task.history_id, len(h.native_seeds)
        mode = ("m5" if n >= 5 else "m3") if protocol == "auto" else protocol
        splits = tuple(_splits(n, mode))
        folds[hid] = dict(protocol=mode, folds=len(splits), pool_size=len(h.task.pool))
        for search, confirm, test in splits:
            fold = _fold_label(search, confirm, test)
            for label, base, settings in specs:
                for budget in budgets:
                    backend = MultiOrderReplay(h, search, confirm, test)
                    options = dict(settings)
                    if base in ("Ours-v2.2", "Ours-v3"):
                        options["obs_model"] = obs_model
                    task = _online_task(backend, budget, base, options)
                    result = registry.run_method(METHODS[base], task, cache, backend, **options)
                    audit = backend.audit(result)
                    _require(audit["charged_queries"] == result.queries_used <= task.budget
                             and audit["eval_order_leaks"] == 0
                             and audit["confirmation_independent"] is not False
                             and (not audit["confirm_order_queries"] or audit["confirmation_independent"]),
                             f"Invalid phase separation or billing: {hid}/{fold}/{label}")
                    row = evaluator.evaluate(h, _indices(test), fold, result, audit)
                    # Drop bulky per-world scores, paid traces and model matrices after scoring.
                    compact = {k: row[k] for k in ("id", "track", "eval_order_regime", "executed_policy")}
                    compact.update(queries=result.queries_used, wall_s=result.wall_s,
                                   resolution_status=result.diagnostics.get("resolution_status"))
                    panels[label, budget][hid].append(compact)
    methods = {}
    for (label, budget), groups in panels.items():
        rows = [row for part in groups.values() for row in part]
        methods[f"{label}@{budget}"] = dict(method=label, budget=budget, **_method_summary(rows),
                                            per_history={hid: _method_summary(part) for hid, part in groups.items()})
    return dict(scene_id=adapter.scene_id, track=histories[0].track, protocol=protocol,
                budgets=list(budgets), folds_by_history=folds, methods=methods,
                native_simulations_launched=0, eval_order_leaks=0)


def _nominal_membership(record, summaries, issue_s, pool):
    """Apply the calibrated operator in its own column order and visible subspace."""
    cal = record["calibration"]
    names = tuple(cal["feature_bounds"])
    point = np.array([record["nominal_state"][k] for k in names], dtype=float)
    _require(np.isfinite(point).all(), "Nonfinite nominal state")
    bounds = np.asarray(list(cal["feature_bounds"].values()))
    G = np.asarray(cal.get("constraint_matrix", [])).reshape(-1, len(names))
    upper = np.asarray(cal.get("constraint_upper", []))
    physical = bool(np.all((bounds[:, 0] <= point) & (point <= bounds[:, 1]))
                    and np.all(G @ point <= upper + 1e-7))
    visible = urban_compatibility.available_values(summaries, issue_s)
    operator = [(r["channel"], r["observed_at"]) for r in cal["observables"]]
    ids = [i for i, key in enumerate(operator) if key in visible]
    slack = pool.get("lambda_star", pool.get("slack"))
    result = dict(status=pool["status"], visible_dimension=len(ids), slack=slack,
                  physical_domain=physical, nominal_distance=None, compatible_distance=None,
                  inside_slack_ellipsoid=None, covered=None, inside_pool_bbox=None,
                  sampled_radius=pool.get("radius"), sample_count=len(pool["worlds"]))
    if slack is None:
        return result
    covariance = sum(np.asarray(cal["covariance"][k], float)[np.ix_(ids, ids)]
                     for k in ("observation", "discrepancy", "simulation"))
    predicted = np.asarray(cal["offset"])[ids] + np.asarray(cal["response"])[ids] @ point
    residual = predicted - [visible[operator[i]] for i in ids]
    distance = float(np.linalg.norm(np.linalg.solve(np.linalg.cholesky(covariance), residual)))
    # The sampler may expand a relaxed radius by gamma. Lambda* excludes that expansion.
    limit = float(slack * pool["threshold"])
    inside = distance <= limit + 1e-7
    result.update(nominal_distance=distance, compatible_distance=limit,
                  inside_slack_ellipsoid=inside, covered=physical and inside)
    if pool["worlds"]:
        samples = np.array([[w["state"][k] for k in names] for w in pool["worlds"]])
        result["inside_pool_bbox"] = bool(np.all((samples.min(axis=0)-1e-7 <= point)
                                                & (point <= samples.max(axis=0)+1e-7)))
    return result


def _coverage_summary(rows):
    slack = [r["slack"] for r in rows if r["slack"] is not None]
    box = [r["inside_pool_bbox"] for r in rows if r["inside_pool_bbox"] is not None]
    hits = sum(r["covered"] is True for r in rows)
    return dict(trials=len(rows), evaluable=len(slack), covered_count=hits,
                coverage=_ratio(hits, len(slack)), bbox_trials=len(box), bbox_coverage=_ratio(sum(box), len(box)),
                slack=dict(min=min(slack), median=median(slack), max=max(slack)) if slack else None,
                statuses=dict(Counter(r["status"] for r in rows)))


def audit_compatibility_slack_coverage(pool_records, *, issue_s, noise_levels=(0.0, 0.15),
                                       include_camera_dropout=True, seeds=(0, 1, 2)):
    """Rebuild pools from causal packets; a missing visible vector is unscored."""
    records, noise_levels, seeds = list(pool_records), tuple(noise_levels), tuple(seeds)
    _require(records and len({r["history_id"] for r in records}) == len(records)
             and noise_levels and all(finite(x, nonnegative=True) for x in noise_levels)
             and seeds and all(type(s) is int and s >= 0 for s in seeds),
             "Require unique pool records, nonnegative noise and seeds")
    trials, groups = [], defaultdict(list)
    for record in records:
        packet = record["packet"]
        size = len(record.get("pool", {}).get("worlds", ())) or 96
        cameras = sorted({r["camera"] for r in packet["observations"] if r["available_at"] <= issue_s})
        dropouts = [None, *cameras] if include_camera_dropout else [None]
        for noise in noise_levels:
            for dropout in dropouts:
                for seed in seeds:
                    summaries = urban_prefix_calibration.summarize(packet, issue_s, noise=noise,
                                                                   dropout=dropout, seed=seed)
                    pool = urban_compatibility.compatible_pool(summaries, issue_s, record["calibration"],
                                                                size=size, seed=seed)
                    trial = dict(history_id=record["history_id"], noise=noise, dropout=dropout, seed=seed,
                                 **_nominal_membership(record, summaries, issue_s, pool))
                    trials.append(trial)
                    groups[noise, dropout].append(trial)
    return dict(issue_s=issue_s, **_coverage_summary(trials), records=trials,
                by_condition=[dict(noise=noise, dropout=dropout, **_coverage_summary(rows))
                              for (noise, dropout), rows in groups.items()])


def render_phase2_report(report: dict) -> str:
    """Combine the three audit results under pool, methods and compatibility."""
    pool = report.get("pool_scaling_and_pruning", report.get("pool", {}))
    ladder = report.get("methods_and_budget_ladder", report.get("methods", {}))
    coverage = report.get("compatibility_slack_coverage", report.get("compatibility", {}))
    lines = ["# 论文 B 第二阶段开发集审计", "同一历史的回放折共享数据，折数不代表独立历史数。"]
    if pool:
        rows = pool["by_pool_size"].items()
        lines += [f"## 1. 相容池规模与安全边界（绝对余量 ≤ {pool['critical_band']:g}）",
                  _table(["世界数", "历史数", "临界分支占比 (%)", "跨次序安全翻转率 (%)"],
                         [(n, r["histories"], _pct(r["critical_band_fraction"]), _pct(r["cross_order_flip_rate"]))
                          for n, r in rows]),
                  "## 2. 单调剪枝复核",
                  _table(["世界数", "完整分支", "保留", "剪去", "节省 (%)", "情形及逐格安全集合"],
                         [(n, r["full_panel_branches"], r["executed_branches"], r["pruned_branches"],
                           _num(r["savings_pct"]), "完全一致" if r["bit_exact"] else "不一致") for n, r in rows])]
    if ladder:
        def method_row(r):
            counts = r["resolution_status"]
            times = r["wall_s"]
            return (r["method"], r["budget"], r["folds"], _pct(r["policy_svr"]), _pct(r["policy_aiar"]),
                    _num(r["queries_mean"]), " / ".join(_num(times[k], 3) for k in ("mean", "p95", "max")),
                    " / ".join(str(counts[k]) for k in RESOLUTION_STATUSES) if not r["resolution_unreported"] else "NA",
                    _pct(r["regime_ii_recall"]), f"{r['trigger_hits']}/{r['trigger_count']}",
                    _pct(r["trigger_precision"]))
        lines += ["## 3. 执行策略与仿真预算",
                  "按留出次序评分，仅执行观测误差下确定触发的规则。状态依次为已判定、物理不可行、无可行策略、模型不相容、预算耗尽。NA 表示未报告或分母为零。",
                  _table(["方法", "预算", "折数", "SVR (%)", "AIAR (%)", "平均调用", "耗时均值 / P95 / 最大值 (s)",
                          "状态计数", "II 类召回 (%)", "命中/触发", "触发精度 (%)"],
                         [method_row(r) for r in ladder["methods"].values()])]
    if coverage:
        lines += ["## 4. 名义状态的相容性覆盖",
                  "最小松弛椭球按 λ* 计算。包围盒取实际采样世界的逐维范围，缺少可用观测的试次单列。",
                  _table(["噪声 (%)", "缺失相机", "可评/总试次", "λ* 最小 / 中位 / 最大", "椭球覆盖 (%)", "包围盒覆盖 (%)"],
                         [(_pct(r["noise"]), r["dropout"] or "无", f"{r['evaluable']}/{r['trials']}",
                           " / ".join(_num(r["slack"][k], 3) for k in ("min", "median", "max")) if r["slack"] else "NA",
                           _pct(r["coverage"]), _pct(r["bbox_coverage"])) for r in coverage["by_condition"]])]
    return "\n\n".join(lines) + "\n"
