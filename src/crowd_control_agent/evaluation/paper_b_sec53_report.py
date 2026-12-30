"""Reconstruct Paper B §5.3 from the two December 20 archives, without simulation.

Run with PYTHONPATH=src python -m crowd_control_agent.evaluation.paper_b_sec53_report.
Only the final JSON is written, after all row and denominator checks have passed.
"""

from __future__ import annotations

import csv
import gzip
import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from io import StringIO
from fractions import Fraction
from itertools import combinations, product
from math import isclose
from pathlib import Path
from statistics import mean, quantiles
from zipfile import ZipFile

from ..analysis.tango_paired import mcnemar_exact_p
from ..experiments.qualification_replay import binomial_upper
from ..provenance import read, sha, write
from . import paper_b_reporting as reporting
from .open_scene_metrics_v3 import Pair, Rule, pair_panel, soft_metrics

ROOT = Path(__file__).resolve().parents[3]
PROJECTION = Path("out/20261218-stage1/projection.json.gz")
OPPORTUNITY = Path("doc/record/assets/2026-12-20_双场景治理机会与七档预算复评.zip")
SWITCHING = Path("doc/record/assets/2026-12-20_固定措施失效与动态选措配对复核.zip")
OUTPUT = Path("Writing/figures/2026-12-20_ch5_sec53/sec53_standardized_metrics.json")
BUDGETS = (12, 16, 24, 32, 48, 64, 96)
TRACKS = ("n15", "n00")
SCENES = {"fzm": 24, "itw": 22}
METHODS = (
    "u0",
    "B1",
    "B2",
    "B3",
    "B4",
    "B5",
    "B5+Cert",
    "B6",
    "B7",
    "B3-Mitig",
    "B4-Mitig",
    "Fixed-always",
    "Fixed-sample",
    "Fixed-pairs",
    "Fixed-reviewed",
    "A4a",
    "A5o",
    "Ours-v2.2",
    "Ours-v3-hier",
)
ROTATION_METHODS = ("A5o", "A4a", "B4-Mitig", "Fixed-sample", "Fixed-reviewed", "v2.2", "v3-hier")
FIXED_IDS = {
    "Fixed-always": "Static-Always",
    "Fixed-sample": "Static-1D-5",
    "Fixed-pairs": "Static-1D-16",
    "Fixed-reviewed": "Static-1D-LOO",
}
HISTORY_FIELDS = ("grade", "EIR", "HAIR", "viol", "hard", "wes")
HARD_FIELDS = ("EIR", "HAIR", "viol", "hard")


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _member(archive, name):
    data = archive.read(name)
    expected = json.loads(archive.read("manifest.json"))["hashes"][name]
    _require(sha256(data).hexdigest() == expected, f"Archive checksum mismatch: {name}")
    return data


def _rows(archive, name):
    return list(csv.DictReader(StringIO(_member(archive, name).decode("utf-8-sig"))))


def _index(rows, *fields):
    result = {}
    for row in rows:
        key = tuple(row[k] for k in fields)
        _require(key not in result, f"Duplicate {fields}: {key}")
        result[key] = row
    return result


def _check(row, expected, label):
    """Exact raw field comparison. Allow roundoff only in derived summary means."""
    for field, value in expected.items():
        raw = row[field]
        if isinstance(value, float):
            valid = raw != "" and (
                float(raw) == value
                if field in ("wes", "cost", "baseline_cost")
                else isclose(float(raw), value, abs_tol=1e-10, rel_tol=1e-12)
            )
        else:
            valid = raw == ("" if value is None else str(value))
        _require(valid, f"{label}: {field} archived={raw!r}, replayed={value!r}")


def _agreement(fields, expected, matched):
    # Row comparisons raise immediately on disagreement. Also reject partial scans.
    _require(matched == expected > 0, f"Incomplete cross-check: {matched}/{expected}")
    return {
        "fields": list(fields),
        "rows_checked": expected,
        "matched": matched,
        "agreement_pct": _pct(matched, expected),
    }


def _catalog(contract):
    result = {}
    for name in METHODS:
        key = FIXED_IDS.get(name, name)
        result[name] = {
            "contract_id": key,
            "display_name": reporting.method_display_name(key, lang="en", contract=contract),
            "display_name_zh": reporting.method_display_name(key, lang="zh", contract=contract),
            "category": reporting.method_category(key, contract),
        }
    return result


@dataclass(frozen=True)
class Panel:
    pairs: dict[str, Pair]
    best: str
    choices: tuple[str, ...]


def _panel(history, config, tax, rule):
    orders, menu = history["truth"], history["menu"]
    _require(len(orders) == 5, "Expected five paired holdout replications")
    soft = soft_metrics(menu, config, tax)
    pairs = pair_panel(orders, config, soft)
    base = next(iter(pairs.values())).baseline
    for outcome in (base, *(p.action for p in pairs.values())):
        _require((outcome.events.keys() | outcome.missing) <= set(menu), "Unregistered monitor")
    grades = {a: p.classify(rule)[0] for a, p in pairs.items()}
    choices = tuple(a for a, grade in grades.items() if grade in ("C1", "C2"))
    _require(choices or "?" not in grades.values(), "Unresolved opportunity")
    best = "C1" if "C1" in grades.values() else "C2" if choices else "-"
    # Keep u0's physical outcomes, including any pre-existing hard exceedance.
    pairs["u0"] = Pair.compare(base, base, 0, soft, config["epsilon_loss"])
    return Panel(pairs, best, choices)


@dataclass(frozen=True, kw_only=True)
class Decision(reporting.DecisionRecord):
    scene: str
    action: str
    best: str
    baseline_violated: bool
    gain_pp: float
    search: int | None
    confirm: int | None
    conditional_issued: bool | None


def _decision(row, panel, rule):
    action = row["action"]
    pair = panel.pairs[action]
    view = reporting.project_pair(pair, rule)
    acted = action != "u0"
    base = pair.baseline
    _require(
        None
        not in (
            base.wes,
            view.max_exceedance_ratio,
            view.feasible,
            view.any_violated,
            view.hard_violated,
            view.degraded_vs_baseline,
            view.legacy_harm,
        ),
        f"Unresolved selected outcome: {row['history']}/{action}",
    )
    _require(
        row["triggered"] in ("True", "False") and row["issued"] in ("", "0", "1"), "Invalid trigger fields"
    )
    triggered = row["triggered"] == "True"
    _require(not triggered or (acted and row["issued"] != "0"), "Invalid conditional activation")
    queries, search, confirm = (int(row[k]) if row[k] else None for k in ("queries", "search", "confirm"))
    _require(queries is None or 0 <= queries <= int(row["budget"]), "Invalid query count")
    if search is not None or confirm is not None:
        _require(
            None not in (search, confirm) and min(search, confirm) >= 0 and search + confirm == queries,
            "Inconsistent query split",
        )
    return Decision(
        instance_id=row["history"],
        scene=row["scene"],
        action=action,
        acted=acted,
        has_opportunity=bool(panel.choices),
        best=panel.best,
        baseline_violated=base.violated,
        grade=view.grade if acted else "-",
        feasible=acted and view.feasible,
        hard_violated=view.hard_violated,
        any_violated=view.any_violated,
        degraded_vs_baseline=acted and view.degraded_vs_baseline,
        legacy_harm=acted and view.legacy_harm,
        max_exceedance_ratio=view.max_exceedance_ratio,
        gain_pp=100 * (base.wes - view.max_exceedance_ratio),
        baseline_cost=base.cost,
        actual_cost=pair.action.cost,
        queries_used=queries,
        search=search,
        confirm=confirm,
        conditional_triggered=triggered,
        conditional_issued=None if not row["issued"] else row["issued"] == "1",
    )


def _check_history(row, d, panel):
    _check(
        row,
        {
            "grade": d.grade if d.acted else "fallback",
            "EIR": int(d.feasible),
            "HAIR": int(d.legacy_harm),
            "viol": int(d.any_violated),
            "hard": int(d.hard_violated),
            "wes": d.max_exceedance_ratio,
            "cost": d.actual_cost,
            "baseline_cost": d.baseline_cost,
            "gain_pp": d.gain_pp,
            "best": d.best,
            "possible": int(d.has_opportunity),
            "choices": " ".join(panel.choices),
            "base_viol": int(d.baseline_violated),
            "acted": int(d.acted),
            "direct_hit": int(d.feasible and not d.conditional_triggered),
            "cond_hit": int(d.feasible and d.conditional_triggered),
            "miss": int(d.has_opportunity and not d.acted),
            "wrong": int(d.has_opportunity and d.acted and not d.feasible),
            "false_act": int(not d.has_opportunity and d.acted),
        },
        f"history.csv {d.scene}/{row['track']}/{row['budget']}/{d.instance_id}/{row['method']}",
    )


def _denominators(records):
    no_opp = [d for d in records if not d.has_opportunity]
    return {
        "n": len(records),
        "opportunities": len(records) - len(no_opp),
        "opportunity_C1": sum(d.best == "C1" for d in records),
        "opportunity_C2_only": sum(d.best == "C2" for d in records),
        "no_opportunity": len(no_opp),
        "baseline_safe": sum(not d.baseline_violated for d in no_opp),
        "baseline_violated": sum(d.baseline_violated for d in no_opp),
    }


def _complete_mean(values):
    return None if None in values else mean(values)


def _metrics(records, cohort):
    data = reporting.summarize_decisions(records)
    counts, physical = data["counts"], data["physical_outcomes"]
    quality = data["decision_quality"]
    n, ok = len(records), counts["n_feasible_acted"]
    degraded = counts["n_degraded_vs_baseline"]
    harm = data["legacy_audit_only"]["n_legacy_harm"]
    no_opp_acts = [d for d in records if not d.has_opportunity and d.acted]
    ratios = [100 * d.max_exceedance_ratio for d in records]
    return {
        **_denominators(records),
        "missing": cohort["n"] - n,
        "missing_opportunities": cohort["opportunities"] - counts["n_opportunity"],
        "acted": counts["n_acted"],
        "ok": ok,
        "C1": counts["n_c1_acted"],
        "C2": counts["n_c2_acted"],
        "direct_hit": ok - counts["n_conditional_feasible"],
        "cond_hit": counts["n_conditional_feasible"],
        "miss": sum(d.has_opportunity and not d.acted for d in records),
        "wrong": sum(d.has_opportunity and d.acted and not d.feasible for d in records),
        "false_act": counts["n_acted_without_opportunity"],
        "safe_base_act": sum(not d.baseline_violated for d in no_opp_acts),
        "viol_no_opp_act": sum(d.baseline_violated for d in no_opp_acts),
        "recall_pct": quality["intervention_recall_pct"],
        "precision_pct": quality["intervention_precision_pct"],
        "fpr_pct": quality["false_intervention_rate_pct"],
        "final_hard_exceedance_count": counts["n_hard_violated"],
        "active_hard_exceedance_count": sum(d.acted and d.hard_violated for d in records),
        "hard_exceedance_rate_pct": physical["hard_violation_rate_pct"],
        "total_exceedance_count": counts["n_any_violated"],
        "total_exceedance_rate_pct": physical["any_violation_rate_pct"],
        "degradation_rate_pct": quality["baseline_degradation_rate_pct"],
        "degraded_count": degraded,
        "degraded_upper95_pct": 100 * binomial_upper(degraded, n),
        "legacy_harm_count": harm,
        "legacy_harm_upper95_pct": 100 * binomial_upper(harm, n),
        "max_exceedance_ratio_mean_pct": physical["mean_max_exceedance_ratio_pct"],
        "max_exceedance_ratio_p95_pct": quantiles(ratios, n=20, method="inclusive")[-1]
        if n > 1
        else ratios[0],
        "max_exceedance_gain_pp": mean(d.gain_pp for d in records),
        "relative_cost_change_pct": physical["relative_cost_change_pct"],
        "mean_queries": data["computation"]["mean_sim_queries"],
        "mean_search_queries": _complete_mean([d.search for d in records]),
        "mean_confirm_queries": _complete_mean([d.confirm for d in records]),
    }


def _mcnemar(primary, other):
    common = primary.keys() & other.keys()
    _require(common, "Empty paired sample")
    result = {"n": len(common), "opportunities": sum(primary[k].has_opportunity for k in common)}
    for label, attr in (
        ("ok", "feasible"),
        ("degraded_vs_baseline", "degraded_vs_baseline"),
        ("legacy_harm", "legacy_harm"),
    ):
        pairs = [(getattr(primary[k], attr), getattr(other[k], attr)) for k in common]
        a, b = pairs.count((True, False)), pairs.count((False, True))
        result[label] = {"a5o_only": a, "other_only": b, "p_value": mcnemar_exact_p(a, b)}
    return result


def _scene_report(group, scene, summaries, track, *, hard=False):
    selected = {
        m: {k: d for k, d in group[m].items() if scene == "combined" or d.scene == scene} for m in METHODS
    }
    cohort = _denominators(selected["u0"].values())
    methods = {}
    for name, records in selected.items():
        stats = _metrics(list(records.values()), cohort)
        fields = {
            "n": stats["n"],
            "possible": stats["opportunities"],
            "EIR": stats["ok"],
            "HAIR": stats["legacy_harm_count"],
            "viol": stats["total_exceedance_count"],
            "hard": stats["final_hard_exceedance_count"],
            "gain_pp": stats["max_exceedance_gain_pp"],
            "mean_cost_increase_pct": stats["relative_cost_change_pct"],
            "harmful_upper95_pct": stats["legacy_harm_upper95_pct"],
            "mean_q": stats["mean_queries"],
        }
        for key in (
            "C1",
            "C2",
            "acted",
            "miss",
            "wrong",
            "false_act",
            "direct_hit",
            "cond_hit",
            "no_opportunity",
            "opportunity_C1",
            "opportunity_C2_only",
            "safe_base_act",
        ):
            fields[key] = stats[key]
        if hard:
            stats["degraded_vs_baseline_count"] = stats["degraded_count"]
            stats["hard_violated"] = {k: d.hard_violated for k, d in records.items()}
        else:
            fields.update(
                missing=stats["missing"],
                missing_possible=stats["missing_opportunities"],
                mean_search=stats["mean_search_queries"],
                mean_confirm=stats["mean_confirm_queries"],
            )
        key = (track, "both" if scene == "combined" else scene, "32", name)
        _check(summaries[key], fields, f"{'hard_summary' if hard else 'summary'}.csv {key}")
        methods[name] = stats
    return {
        "scene": scene,
        **cohort,
        "methods": methods,
        "mcnemar_vs_a5o": {m: _mcnemar(selected["A5o"], rows) for m, rows in selected.items() if m != "A5o"},
    }


def _matrix(group, panels):
    instances = []
    for hid, base in sorted(group["u0"].items()):
        if not base.has_opportunity:
            continue
        cells = {}
        for name in METHODS:
            d = group[name].get(hid)
            if d is None:
                cells[name] = {
                    "status": "missing_decision",
                    "action": None,
                    "grade": None,
                    "trigger": None,
                    "conditional_issued": None,
                    "conditional_triggered": None,
                    "hard_violated": None,
                    "degraded_vs_baseline": None,
                    "legacy_harm": None,
                    "max_exceedance_gain_pp": None,
                }
                continue
            cells[name] = {
                "status": "evaluated",
                "action": d.action,
                "grade": d.grade,
                "trigger": "conditional" if d.conditional_triggered else "direct" if d.acted else "hold",
                "conditional_issued": d.conditional_issued,
                "conditional_triggered": d.conditional_triggered,
                "hard_violated": d.hard_violated,
                "degraded_vs_baseline": d.degraded_vs_baseline,
                "legacy_harm": d.legacy_harm,
                "max_exceedance_gain_pp": d.gain_pp,
            }
        instances.append(
            {
                "scene": base.scene,
                "history": hid,
                "best": base.best,
                "feasible_actions": list(panels[base.scene, hid].choices),
                "methods": cells,
            }
        )
    _require(Counter(x["scene"] for x in instances) == {"fzm": 10, "itw": 3}, "Changed opportunities")
    return instances


def _coverage(archive, panels, rows):
    """Require every missing cell to be explicitly recorded, including reviewed fixed arms."""
    jobs = _index(
        json.loads(_member(archive, "validation_decisions.json")), "track", "budget", "scene", "history"
    )
    expected = {(t, b, s, h) for t, b in product(TRACKS, BUDGETS) for s, h in panels}
    _require(jobs.keys() == expected, "Incomplete validation job grid")
    keys = ("track", "budget", "scene", "history", "method")
    gaps = _index(_rows(archive, "gaps.csv"), *keys)
    completed = _index(rows, *keys)
    _require(completed.keys().isdisjoint(gaps), "Scored a missing decision")
    grid = {(t, str(b), s, h, m) for t, b, s, h in jobs for m in METHODS}
    _require(completed.keys() | gaps.keys() == grid, "Unaccounted history or decision")
    fixed = json.loads(archive.read("manifest.json"))["fixed"]
    for (track, budget, scene, hid), job in jobs.items():
        for m in ("A5o", "A4a", "B3-Mitig", "B4-Mitig", "Fixed-reviewed"):
            key = (track, str(budget), scene, hid, m)
            arm = "fixed-" + fixed[scene] if m == "Fixed-reviewed" else m
            _require(("gap" in job["decisions"][arm]) == (key in gaps), f"Ledger gap mismatch: {key}")
    return len(gaps)


def _replay(archive, panels, hard_panels, rule):
    rows = _rows(archive, "history.csv")
    missing = _coverage(archive, panels, rows)
    groups = defaultdict(lambda: defaultdict(dict))
    sensitivity = defaultdict(lambda: defaultdict(dict))
    verified = Counter()
    # history.csv incorporates archived B=32 anchors and the actual trigger result.
    # validation_decisions.json describes local replay, before the anchor substitution.
    for row in rows:
        track, budget, name = row["track"], int(row["budget"]), row["method"]
        scene, hid = row["scene"], row["history"]
        panel = panels[scene, hid]
        d = _decision(row, panel, rule)
        _check_history(row, d, panel)
        verified[track, budget] += 1
        groups[track, budget][name][hid] = d
        if budget == 32 and scene == "fzm":
            sensitivity[track][name][hid] = _decision(row, hard_panels[scene, hid], rule)

    fields = ("track", "scene", "budget", "method")
    summary = _index(_rows(archive, "summary.csv"), *fields)
    hard = _index(_rows(archive, "hard_summary.csv"), *fields)
    _require(set(hard) == set(product(TRACKS, ["fzm"], ["32"], METHODS)), "Tax-H grid mismatch")
    results = {}
    hard_verified = 0
    for track in TRACKS:
        group = groups[track, 32]
        results[f"main_b32_{track}"] = {
            s: _scene_report(group, s, summary, track) for s in (*SCENES, "combined")
        }
        tax_h = _scene_report(sensitivity[track], "fzm", hard, track, hard=True)
        hard_verified += len(tax_h["methods"])
        if track == "n15":
            results["tax_h_sensitivity_fzm"] = tax_h
    results["per_instance_matrix_13_opp"] = _matrix(groups["n15", 32], panels)
    results["budget_scaling"] = {
        "budgets": list(BUDGETS),
        "rotations": _rotations(_rows(archive, "rotation_summary.csv")),
        "common_46": _common(groups, summary, _rows(archive, "common.csv")),
    }
    overrides = _rows(archive, "anchor_differences.csv")
    for source in overrides:
        selected = groups[source["track"], int(source["budget"])][source["method"]][source["history"]]
        _check(
            source,
            {
                "archived": selected.action,
                "archived_grade": selected.grade,
                "archived_cost": selected.actual_cost,
            },
            "anchor_differences.csv",
        )
    audit = {
        "history.csv": {
            **_agreement(HISTORY_FIELDS, len(rows), verified.total()),
            "b32_rows_by_track": {t: verified[t, 32] for t in TRACKS},
        },
        "hard_summary.csv": {**_agreement(HARD_FIELDS, len(hard), hard_verified), "tracks": list(TRACKS)},
        "anchor_overrides": [
            {k: r[k] for k in ("scene", "history", "track", "method", "archived", "local")} for r in overrides
        ],
        "missing_decisions_all_budgets": missing,
    }
    return results, audit


def _pct(numerator, denominator):
    return 100 * numerator / denominator if denominator else None


def _rotations(rows):
    """Extract full folds. The rotation archive only counts hard events in active actions."""
    index = _index(rows, "scene", "n", "method", "budget")
    result = {}
    for scene, size, n, opp in (("fzm", 32, 192, 187), ("itw", 12, 240, 15)):
        ref = index[scene, str(size), "A5o", "32"]
        folds, unknown = int(ref["folds"]), int(ref["uncertain"])
        _require(folds * size == n, f"Unexpected rotation size for {scene}")
        curves = {}
        for method in ROTATION_METHODS:
            points = []
            for budget in BUDGETS:
                key = (scene, str(size), method, str(budget))
                r = index[key]
                _check(
                    r,
                    {
                        "states": n,
                        "possible": opp,
                        "folds": folds,
                        "uncertain": unknown,
                        "bank": ref["bank"],
                        "c2_only": ref["c2_only"],
                    },
                    f"rotation_summary.csv {key}",
                )
                hit, acted = int(r["hit"]), int(r["acted"])
                _require(
                    hit == int(r["direct_hits"]) + int(r["cond_hits"])
                    and acted == hit + int(r["failed"]) + int(r["unresolved"])
                    and int(r["queries"]) == int(r["search_q"]) + int(r["confirm_q"]),
                    f"Inconsistent rotation: {key}",
                )
                points.append(
                    {
                        "budget": budget,
                        "acted": acted,
                        "ok": hit,
                        "C1": hit - int(r["c2_hit"]),
                        "C2": int(r["c2_hit"]),
                        "direct_hit": int(r["direct_hits"]),
                        "cond_hit": int(r["cond_hits"]),
                        "miss": int(r["miss"]),
                        "wrong": int(r["bad_choice"]),
                        "false_act": int(r["false_act"]),
                        "unresolved": int(r["unresolved"]),
                        "recall_pct": _pct(hit, opp),
                        "precision_pct": _pct(hit, acted),
                        "fpr_pct": _pct(int(r["false_act"]), n - opp - unknown),
                        "legacy_harm_count": int(r["unsafe"]),
                        "unknown_harm": int(r["unknown_harm"]),
                        "active_hard_exceedance_count": int(r["hard"]),
                        "mean_queries": float(r["mean_q"]),
                        "mean_search_queries": int(r["search_q"]) / folds,
                        "mean_confirm_queries": float(r["mean_confirm"]),
                        "cost_change_ratio_of_sums_pct": float(r["cost_increase_pct"]),
                        "max_exceedance_gain_pp": float(r["gain_pp"]) if r["gain_pp"] else None,
                        "max_exceedance_gain_n": int(r["wes_n"]),
                    }
                )
            curves[method] = points
        result[scene] = {
            "bank": ref["bank"],
            "size": size,
            "folds": folds,
            "n": n,
            "opportunities": opp,
            "opportunity_C2_only": int(ref["c2_only"]),
            "unknown_opportunity": unknown,
            "no_opportunity": n - opp - unknown,
            "curves": curves,
        }
    return result


def _common(groups, summary, rows):
    """Distinguish each budget's completed decisions from the seven-way intersection."""
    common = _index(rows, "track", "scene", "budget", "method")
    result = {}
    for track in TRACKS:
        completed = {b: groups[track, b]["A5o"] for b in BUDGETS}
        shared = set.intersection(*(set(c) for c in completed.values()))
        intersection = {}
        for scene in (*SCENES, "combined"):
            records = [
                d
                for k, d in completed[32].items()
                if k in shared and (scene == "combined" or d.scene == scene)
            ]
            counts = {"n": len(records), "opportunities": sum(d.has_opportunity for d in records)}
            if scene != "combined":
                for b in BUDGETS:
                    key = (track, scene, str(b), "A5o")
                    _check(
                        common[key],
                        {"n": counts["n"], "possible": counts["opportunities"]},
                        f"common.csv {key}",
                    )
            intersection[scene] = counts
        curve = []
        for b, records in completed.items():
            key = (track, "both", str(b), "A5o")
            n = len(records)
            opp = sum(d.has_opportunity for d in records.values())
            ok = sum(d.feasible for d in records.values())
            harm = sum(d.legacy_harm for d in records.values())
            _check(
                summary[key],
                {
                    "n": n,
                    "possible": opp,
                    "missing": 46 - n,
                    "missing_possible": 13 - opp,
                    "EIR": ok,
                    "HAIR": harm,
                },
                f"summary.csv {key}",
            )
            curve.append(
                {
                    "budget": b,
                    "n": n,
                    "opportunities": opp,
                    "missing": 46 - n,
                    "missing_opportunities": 13 - opp,
                    "ok": ok,
                    "legacy_harm_count": harm,
                }
            )
        result[track] = {"method": "A5o", "per_budget": curve, "all_budgets": intersection}
    return result


def _switching(archive):
    """Keep each matched comparison intact. Reconcile the two disjoint partitions separately."""
    fields = ("sample", "scene", "size", "track", "tax", "axis", "level", "budget", "control")
    metrics = (
        "n",
        "opportunities",
        "unknown",
        "switch_required",
        "f_hit",
        "a_hit",
        "f_harm",
        "a_harm",
        "f_unknown_harm",
        "a_unknown_harm",
        "necessary_hit",
        "harm_avoided_hold",
        "net_hits",
        "net_harm",
    )
    totals = _index(_rows(archive, "summary.csv"), *fields)
    parts = {}
    for part in ("scope", "failure"):
        grouped = defaultdict(list)
        for key, r in _index(_rows(archive, f"by_{part}.csv"), *fields, part).items():
            grouped[key[:-1]].append(r)
        _require(grouped.keys() == {k for k in totals if k[1] != "both"}, f"Incomplete {part} groups")
        parts[part] = grouped

    regimes = {"switch_required==0": [], "switch_required>0": []}
    for key, row in totals.items():
        # "both" rows exist only in the summary. Recreate them from the two scene partitions.
        keys = [(key[0], s, *key[2:]) for s in SCENES] if row["scene"] == "both" else [key]
        values = {k: int(row[k]) for k in metrics}
        for part, groups in parts.items():
            sums = {m: sum(int(r[m]) for k in keys for r in groups[k]) for m in metrics}
            _check(row, sums, f"by_{part}.csv {key}")
        _require(
            values["net_hits"] == values["a_hit"] - values["f_hit"]
            and values["net_harm"] == values["a_harm"] - values["f_harm"],
            f"Incorrect paired difference: {key}",
        )
        item = {
            "sample": row["sample"],
            "scene": "combined" if row["scene"] == "both" else row["scene"],
            "size": int(row["size"]),
            "track": row["track"],
            "tax": row["tax"],
            "axis": row["axis"],
            "level": float(row["level"]),
            "budget": int(row["budget"]),
            "control": row["control"],
            **values,
        }
        required = [r for k in keys for r in parts["scope"][k] if r["scope"] == "switch_required"]
        _require(
            values["switch_required"] == sum(int(r["n"]) for r in required)
            and values["necessary_hit"] == sum(int(r["a_hit"]) for r in required),
            f"Incorrect switch-required subset: {key}",
        )
        if required:
            item["switch_required_subset"] = {
                m: sum(int(r[m]) for r in required)
                for m in (
                    "n",
                    "f_hit",
                    "a_hit",
                    "f_harm",
                    "a_harm",
                    "harm_avoided_hold",
                    "net_hits",
                    "net_harm",
                )
            }
            regimes["switch_required>0"].append(item)
        else:
            regimes["switch_required==0"].append(item)
    return {
        "dynamic_method": "A5o",
        "definitions": {
            "regime": "Each row covers the entire matched setting. The subset contains only opportunities requiring an arm change.",
            "net": "A5o minus fixed control. Harm uses the archived legacy flag.",
            "coverage": "Only archived comparisons are listed. Settings and combined rows overlap and must not be pooled.",
        },
        "by_regime": regimes,
    }


# Table 5-7 uses the three-scene V5.1 evaluation, not the historical
# two-scene projection in build_report. Only comparators come from the older CSV.
COMPARATORS = ("B1", "B2", "B3-Mitig", "B4", "B4-Mitig", "B6", "B7")
F1_BASELINES = Path("doc/record/assets/2026-12-27_论文B三场景七档预算硬约束超限消除机会召回率_逐例对照.csv")
DEGRADATION_PENALTY = 1


def intervention_comparison(workspace: Path = ROOT) -> dict:
    """Recount each method and check its rates against the original §5.3 summaries."""
    audit = reporting.validate_v5_1_freeze_alignment(workspace)
    _require(audit["sealed_archive_verified"], "Missing V5.1 archive")
    contract = reporting.load_contract(workspace)
    primary = audit["primary_method"]["internal_label"]
    pooled = (*COMPARATORS, primary)
    local = ("B5", "B5+Cert", "B3-Mitig", primary)
    keys = (*pooled, "B5", "B5+Cert", "u0", "Oracle")
    names = {k: reporting.method_display_name(k, lang="en", contract=contract) for k in keys}
    labels = {v: k for k, v in names.items() if k != primary}
    archive = workspace / "out/paper_b_v5_1_sealed_70h"
    original = workspace / "out/step0-20261224/step0-v4"

    def rows(path):
        with path.open(encoding="utf-8-sig", newline="") as stream:
            yield from csv.DictReader(stream)

    def main_track(r):
        return (r["track"], r["taxonomy"], r["mode"], r["delivery"]) == (
            "n15", "Tax-S", "M-Mitig", "含即时条件触发"
        )

    summaries = {}
    for folder in (original, archive):
        for r in rows(folder / "summary.csv"):
            if main_track(r) and (folder == original or r["variant"] == primary):
                key = primary if folder == archive else labels.get(r["method"])
                if key:
                    summaries[r["scene"], key, int(r["budget"])] = r

    groups = defaultdict(dict)
    cohort = {}
    opportunity_outcomes = {b: Counter() for b in BUDGETS}
    for r in rows(archive / "histories.csv"):
        if not main_track(r) or r["variant"] != primary:
            continue
        h, b = r["history"], int(r["budget"])
        _require(r["opportunity"] in ("True", "False"), f"Unknown opportunity: {h}")
        meta = r["scene"], r["opportunity"] == "True"
        _require(cohort.setdefault(h, meta) == meta, f"Changed opportunity: {h}")
        risk = json.loads(r["result"])["baseline_degradation_rate_pct"]
        _require(risk in (0, 100) and h not in groups[primary, b], f"Invalid decision: {h}")
        groups[primary, b][h] = r["action"], r["grade"], bool(risk)
        if meta[1]:
            if r["action"] == "u0":
                outcome = "status_quo"
            elif r["grade"] == "C1":
                _require(r["triggered"] in ("True", "False"), f"Unknown trigger: {h}")
                outcome = "conditional_c1" if r["triggered"] == "True" else "direct_c1"
            elif r["grade"] == "C2":
                outcome = "feasible_c2"
            else:
                outcome = "degraded" if risk else "nondegrading_miss"
            opportunity_outcomes[b][outcome] += 1
    for r in rows(workspace / F1_BASELINES):
        if r["方法"] not in labels:
            continue
        h = r["算例"]
        group = groups[labels[r["方法"]], int(r["预算"])]
        _require(h in cohort and h not in group and r["相对现状恶化"] in ("0", "1"), h)
        group[h] = r["实际措施"], r["可行等级"], r["相对现状恶化"] == "1"

    counts = {}
    for scope, methods, size, opportunities in (
        ("pooled", (*pooled, "u0", "Oracle"), 70, 25), ("lkf", local, 24, 12)
    ):
        ids = {h for h, (city, _) in cohort.items() if scope == "pooled" or city == scope}
        _require(len(ids) == size and sum(cohort[h][1] for h in ids) == opportunities, scope)
        for k, b in product(methods, BUDGETS):
            group = groups[k, b]
            _require(ids <= group.keys(), f"Incomplete cohort: {scope}/{k}/{b}")
            records = []
            for h in sorted(ids):
                action, grade, bad = group[h]
                acted = action != "u0"
                records.append(reporting.DecisionRecord(
                    instance_id=h, acted=acted, has_opportunity=cohort[h][1],
                    feasible=acted and grade in ("C1", "C2"), grade=grade,
                    hard_violated=None, any_violated=None, degraded_vs_baseline=bad,
                    legacy_harm=None,
                ))
            result = reporting.summarize_decisions(records)
            rates = result["decision_quality"]
            _check(summaries[scope, k, b], {
                "scored": size, "missing_histories": 0,
                **{m: x for m, x in rates.items() if m != "rule_density_pct"},
            }, f"{scope}/{k}/{b}")
            counts[scope, k, b] = result["counts"]

    # Fig. 5-5c covers only the opportunities, including those left at status quo.
    for b, outcomes in opportunity_outcomes.items():
        totals = counts["pooled", primary, b]
        _require(
            sum(outcomes.values()) == totals["n_opportunity"]
            and outcomes["direct_c1"] + outcomes["conditional_c1"] == totals["n_c1_acted"]
            and outcomes["feasible_c2"] == totals["n_c2_acted"],
            f"Inconsistent opportunity outcomes at budget {b}",
        )

    # Shared unrounded fractions for Table 5-7b and Figures 5-5d and 5-6a.
    scores = {}
    for key, values in counts.items():
        score = reporting.risk_adjusted_intervention_f1(values, DEGRADATION_PENALTY)
        _require(score is not None, f"Undefined risk-adjusted F1: {key}")
        scores[key] = score
    winners = {}
    for b in BUDGETS:
        best = max(scores["pooled", k, b] for k in pooled)
        winners[b] = tuple(k for k in pooled if scores["pooled", k, b] == best)
    return dict(names=names, counts=counts, scores=scores, winners=winners, primary=primary,
                opportunity_outcomes=opportunity_outcomes)


def penalty_sensitivity(comparison: dict) -> dict:
    """Fig. 5-5d. Reweight fixed decisions, excluding reference and LKF-only rows."""
    primary = comparison["primary"]
    methods = (primary, *COMPARATORS)
    rows = {(m, b): comparison["counts"]["pooled", m, b] for m, b in product(methods, BUDGETS)}

    def score(method, budget, weight):
        value = reporting.risk_adjusted_intervention_f1(rows[method, budget], weight)
        _require(value is not None, f"Undefined risk-adjusted F1: {method}/{budget}")
        return value

    weights = tuple(Fraction(i, 50) for i in range(101))
    curves = {(m, b): tuple(score(m, b, w) for w in weights) for m, b in rows}

    # Equal positive scores imply a linear equation in the weight. Check all
    # pairwise crossings, including ones that might occur between plotted samples.
    intervals = {}
    for b in BUDGETS:
        cuts = {weights[0], weights[-1]}
        for m, k in combinations(methods, 2):
            a, h = rows[m, b], rows[k, b]
            u, v = a["n_feasible_acted"], h["n_feasible_acted"]
            slope = u * h["n_degraded_vs_baseline"] - v * a["n_degraded_vs_baseline"]
            if slope:
                offset = v * (a["n_acted"] + a["n_opportunity"]) - u * (h["n_acted"] + h["n_opportunity"])
                root = Fraction(offset, slope)
                if weights[0] < root < weights[-1]:
                    cuts.add(root)
        cuts = sorted(cuts)
        spans = []
        for lo, hi in zip(cuts, cuts[1:]):
            winner = max(methods, key=lambda m: score(m, b, (lo + hi) / 2))
            if spans and spans[-1][2] == winner:
                spans[-1] = (spans[-1][0], hi, winner)
            else:
                spans.append((lo, hi, winner))
        intervals[b] = spans

    # An average of fractions is not a pooled fraction. Solve the crossover
    # between PhysRes-Active and the tiered MAP comparator on the seven means.
    def mean_gap(w):
        return mean(score(primary, b, w) - score("B3-Mitig", b, w) for b in BUDGETS)

    lo, hi = weights[0], weights[-1]
    _require(mean_gap(lo) < 0 < mean_gap(hi), "Seven-budget crossover not bracketed")
    for _ in range(32):
        mid = (lo + hi) / 2
        if mean_gap(mid) < 0:
            lo = mid
        else:
            hi = mid
    crossover = (lo + hi) / 2
    level = mean(score(primary, b, crossover) for b in BUDGETS)
    return dict(weights=weights, curves=curves, intervals=intervals, crossover=crossover, level=level)


def intervention_table(comparison: dict) -> str:
    """Section 5.3, Table 5-7b. Bold marks all highest risk-adjusted scores in the pooled panel."""
    primary = comparison["primary"]
    table = ["| 评测范围与方法 | " + " | ".join(map(str, BUDGETS)) + " |", "| --- |" + " ---: |" * len(BUDGETS)]
    for scope, methods in (
        ("三场景", ("u0", *COMPARATORS, primary, "Oracle")),
        ("兰桂坊", ("B5", "B5+Cert", "B3-Mitig", primary)),
    ):
        for k in methods:
            cells = []
            for b in BUDGETS:
                key = ("pooled" if scope == "三场景" else "lkf", k, b)
                c = comparison["counts"][key]
                score = comparison["scores"][key]
                cell = f"{float(score * 100):.2f} / {c['n_degraded_vs_baseline']}"
                if scope == "三场景" and k in comparison["winners"][b]:
                    cell = f"**{cell}**"
                cells.append(cell)
            table.append(f"| {scope} · {comparison['names'][k]} | " + " | ".join(cells) + " |")
    return "\n".join(table)


def build_report(workspace: Path = ROOT) -> dict:
    """Build and audit the complete report in memory, with no output side effects."""
    alignment = reporting.validate_freeze_alignment(workspace)
    _require(alignment["freeze_sources_verified"] == 8, "Unexpected frozen source count")
    contract = reporting.load_contract(workspace)
    freeze = read(workspace / reporting.FREEZE_RELPATH)
    system = freeze["evaluation_system"]
    _require(
        system["primary_mode"] == "M-Mitig"
        and system["primary_taxonomy"] == "Tax-S"
        and system["sensitivity_taxonomy"] == "Tax-H",
        "Unexpected evaluation protocol",
    )
    rule = Rule(**system["modes"][system["primary_mode"]])
    with gzip.open(workspace / PROJECTION, "rt", encoding="utf-8") as stream:
        projection = json.load(stream)
    _require(set(projection) == SCENES.keys(), "Unexpected development scenes")
    panels, hard_panels = {}, {}
    for scene, n in SCENES.items():
        config = freeze["scenes"][scene]
        histories = projection[scene]["histories"]
        _require(len(histories) == n == config["expected_histories"], f"Unexpected cohort: {scene}")
        for hid, history in histories.items():
            panels[scene, hid] = _panel(history, config, "Tax-S", rule)
            if scene == "fzm":
                hard_panels[scene, hid] = _panel(history, config, "Tax-H", rule)
    _require(len({hid for _, hid in panels}) == len(panels), "History identifiers must be unique")
    with ZipFile(workspace / OPPORTUNITY) as archive:
        report, checks = _replay(archive, panels, hard_panels, rule)
    report["tax_h_sensitivity_fzm"]["promoted_monitors"] = [
        f"{bridge}/occupancy_people" for bridge in freeze["scenes"]["fzm"]["bridge_occupancy"]
    ]
    with ZipFile(workspace / SWITCHING) as archive:
        source = json.loads(archive.read("manifest.json"))["protocol"]["inputs"]["opportunity"]
        _require(source["sha256"] == sha(workspace / OPPORTUNITY), "Mismatched paired archives")
        report["dynamic_switching_vs_fixed"] = _switching(archive)
    inputs = (reporting.CONTRACT_RELPATH, reporting.FREEZE_RELPATH, PROJECTION, OPPORTUNITY, SWITCHING)
    return {
        "schema": "paper_b_sec53_standardized_metrics_v1",
        "audit": {
            "simulation_runs": 0,
            "holdout_replications": 5,
            "freeze": alignment,
            **checks,
            "input_sha256": {str(path): sha(workspace / path) for path in inputs},
        },
        "method_catalog": _catalog(contract),
        "definitions": {
            "main": "Tax-S, M-Mitig. Use executed actions in history.csv including the archived B=32 anchors.",
            "tax_h_sensitivity_fzm": "Same n15 decisions, B=32, Tax-H. hard_violated is indexed by evaluated history.",
            "denominators": "Scene n is the full cohort. Method n counts completed decisions only. Null indicates unavailable data or a zero denominator.",
            "opportunities": "C1 takes precedence over C2. baseline_safe and baseline_violated partition the no-opportunity records.",
            "harm": "Final exceedances include holds. Degradation and legacy harm count active interventions only.",
            "upper95": "One-sided exact Clopper-Pearson upper limit on the evaluated sample.",
            "p95": "Inclusive linear interpolation at 0.95 * (n - 1).",
            "max_exceedance_gain_pp": "Mean baseline minus actual maximum exceedance in percentage points.",
            "relative_cost_change_pct": "Eq. 5.2, mean per-instance change. Positive is an increase. Rotation costs are ratios of sums.",
            "mcnemar_vs_a5o": "Unadjusted two-sided exact tests on shared instances. Each discordant count records the event occurring exclusively for that method.",
            "rotation_aliases": {"v2.2": "Ours-v2.2", "v3-hier": "Ours-v3-hier"},
        },
        **report,
    }


def main():
    report = build_report()
    write(ROOT / OUTPUT, report)
    for name in ("history.csv", "hard_summary.csv"):
        check = report["audit"][name]
        print(f"{name}: {check['matched']}/{check['rows_checked']} matched ({check['agreement_pct']}%)")
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    main()
