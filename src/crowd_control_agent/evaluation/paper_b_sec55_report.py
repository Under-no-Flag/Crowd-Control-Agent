"""Offline Paper B §5.5 ablations, residual levels and solver comparisons.

Run with PYTHONPATH=src python -m crowd_control_agent.evaluation.paper_b_sec55_report.
The only write is the final report, after all archive checks have succeeded.
"""

from __future__ import annotations

import csv
from collections import Counter, defaultdict
from itertools import product
from math import isclose, isfinite
from pathlib import Path
from statistics import mean

from ..analysis.tango_paired import mcnemar_exact_p, tango_paired_ci
from ..experiments.qualification_replay import binomial_upper
from ..provenance import digest, sha, write
from . import paper_b_reporting as reporting
from . import paper_b_sec54_report as sec54
from .paper_b_sec54_report import (
    ABLATION,
    ASSETS,
    FOLD,
    GROUP,
    HEADLINES,
    MAIN,
    ROOT,
    SUPP,
    Setting,
    _agreement,
    _check,
    _index,
    _parse,
    _require,
)

RESIDUALS = ASSETS / "2026-12-19_双场景分层残差逐次核验.csv"
TANGO = ASSETS / "2026-12-19_Stage25_Tango配对检验.csv"
SELECTION = ASSETS / "2026-12-19_Stage25_46段选型汇总.csv"
STAGE2 = ASSETS / "2026-12-18_Stage2分库消融汇总.csv"
OUTPUT = Path("Writing/figures/2026-12-20_ch5_sec55/sec55_standardized_metrics.json")

ITW, I21 = "itw21_m5_vdi", "i21_p2_dev"
MAIN_SETTINGS = (
    *(Setting(MAIN, pool, 1, *goal) for pool, goal in product((32, 96), HEADLINES)),
    Setting(ITW, 12, 1, "weighted", 1),
)
SUPP_SETTINGS = tuple(Setting(SUPP, 12, c, *goal) for c, goal in product((1, 2), HEADLINES))
# Three additional Itaewon settings are used only for the residual and Stage 2 audits.
AUDIT_SETTINGS = (
    *MAIN_SETTINGS,
    *SUPP_SETTINGS,
    Setting(ITW, 12, 2, "weighted", 1),
    *(Setting(I21, pool, 1, "weighted", 1) for pool in (32, 96)),
)
ROTATIONS = {MAIN: 6, ITW: 20, I21: 6, SUPP: 30}
COMPARISONS = {
    "full_minus_no_conditional": "A4a-direct",
    "full_minus_strict_c1": "A4a-C1",
    "full_minus_uniform": "uniform",
}
SUPP_METHODS = ("A4a", *COMPARISONS.values(), "v2.2-C1", "v2.2-C12")
MAIN_METHODS = (*SUPP_METHODS, "v3-hier-C12")
COUNTS = (
    "hit",
    "acted",
    "direct_hits",
    "cond_hits",
    "c2_hit",
    "c2_unique_hit",
    "failed",
    "contract_fail",
    "unsafe",
    "hard",
    "unresolved",
    "unknown_harm",
)
STAGE2_METHODS = ("A5", "A5-lin", "A5-noLR", "A4a", "A3a", "A0")
STAGE2_GROUPS = sorted({s[:3] for s in AUDIT_SETTINGS if s.bank != SUPP})
SELECTION_METHODS = ("A5o", "A4a", "A4a-lin", "A4a-noLR", "B3-Mitig", "B4-Mitig")
# The selection table contains event totals only. These are the §5.3 fixed Tax-S
# cohort sizes and opportunity counts verified in paper_b_sec53_report._matrix.
COHORT = {"fzm": (24, 10), "itw": (22, 3), "all": (46, 13)}
SINGLE, MULTI = "win_1thread_clean", "vdi_16threads"


def _catalog(contract):
    # Variants retain the contract name of the parent and a distinct study label.
    variants = {
        "A4a-direct": ("A4a", "No-Conditional"),
        "A4a-C1": ("A4a", "Strict-C1-Only"),
        "v2.2-C1": ("Ours-v2.2", "SK Strict-C1"),
        "v2.2-C12": ("Ours-v2.2", "Tiered-SK"),
        "v3-hier-C12": ("Ours-v3-hier", "Tiered Hier-RKHS"),
        "A4a-lin": ("A4a", "Linear approximation"),
        "A4a-noLR": ("A4a", "Without signed low-rank term"),
        "A5o-lin": ("A5o", "Linear approximation"),
        "A5": ("A5o", "Early focusing"),
        "A5-lin": ("A5o", "Early focusing, linear approximation"),
        "A5-noLR": ("A5o", "Early focusing without signed low-rank term"),
        "A0": ("Ours-v3-hier", "Stage 2 replay"),
    }
    catalog = {"uniform": dict(contract_id=None, display_name="Uniform sampling", category="archive_control")}
    for method in sorted(set(MAIN_METHODS + SELECTION_METHODS + STAGE2_METHODS + ("A5o-lin",)) - {"uniform"}):
        parent, variant = variants.get(method, (method, None))
        name = reporting.method_display_name(parent, lang="en", contract=contract)
        category = reporting.method_category(parent, contract)
        catalog[method] = dict(
            contract_id=parent,
            display_name=f"{name} · {variant}" if variant else name,
            category="ablation" if variant else category,
        )
    catalog["A4a"]["component_role"] = "Full Fixed-R reference"
    return catalog


def _csv(path, keep):
    # Filter on raw identifiers before converting any result fields.
    with path.open(encoding="utf-8-sig", newline="") as f:
        return [{k: _parse(v) for k, v in r.items()} for r in csv.DictReader(f) if keep(r)]


def _seed_checks(data, folds, results, seeds, audit):
    rows = data["random_seeds"]
    for row in rows:
        row["pool"] = row.pop("n")
    index = _index(rows, *GROUP, "method")
    _require(index.keys() == {(*s, m) for s in AUDIT_SETTINGS for m in seeds}, "Invalid seed grid")
    summaries = {}
    for s in AUDIT_SETTINGS:
        draws = [index[*s, seed] for seed in seeds]
        for row in draws:
            key = (*s, row["method"])
            steps = folds[key]
            values = {k: sum(f[k] for f in steps) for k in (*COUNTS, "possible", "states", "queries")}
            _check(
                row,
                dict(
                    **values,
                    folds=len(steps),
                    hit_rate=values["hit"] / values["possible"],
                    precision=values["hit"] / values["acted"] if values["acted"] else None,
                    mean_queries=values["queries"] / len(steps),
                ),
                key,
            )
        avg = {k: mean(r[k] for r in draws) for k in COUNTS}
        _check(results[*s, "uniform"], avg, s)
        hits = [r["hit"] for r in draws]
        denom = results[*s, "A4a"]["possible"]
        _require(all(r["possible"] == denom for r in draws), f"Seed denominators differ in {s}")
        summaries[s] = dict(
            **avg,
            seed_count=len(draws),
            min_hit=min(hits),
            max_hit=max(hits),
            seeds_with_harm=sum(r["unsafe"] > 0 for r in draws),
            seeds_with_hard=sum(r["hard"] > 0 for r in draws),
            min_recall_pct=100 * min(hits) / denom,
            max_recall_pct=100 * max(hits) / denom,
        )
    _agreement(audit, "ablation/random_seeds.csv", len(summaries) * len(seeds), len(rows))
    return summaries


def _project(steps, panel):
    """Check the reported counts against actual selected worlds, including unknown grades."""
    records = []
    extra = Counter()
    for step in steps:
        key = tuple(step[k] for k in (*GROUP, *FOLD))
        active = set(step["ids"])
        worlds = panel[key]
        _require(len(worlds) == step["pool"] and active <= worlds.keys(), f"Invalid panel {key}")
        for world, options in worlds.items():
            acted = world in active
            x = options[step["action"]] if acted else next(iter(options.values()))
            grade = x["grade"] if acted else "hold"
            opp = x["opportunity"]
            extra["failed"] += grade == "-"
            extra["c2_unique_hit"] += grade == "C2" and opp == "C2"
            extra["contract_fail"] += acted and x["fail"]
            extra["unresolved"] += grade == "?"
            extra["unknown_harm"] += acted and x["harm"] is None
            records.append(
                reporting.DecisionRecord(
                    instance_id=f"{step['method']}/{step['history']}/{step['search']}/{world}",
                    acted=acted,
                    has_opportunity=None if opp == "?" else opp in ("C1", "C2"),
                    feasible=None if grade == "?" else grade in ("C1", "C2"),
                    grade=grade,
                    hard_violated=x["hard"] if acted else None,
                    any_violated=None,
                    degraded_vs_baseline=None,
                    legacy_harm=x["harm"] if acted else None,
                    conditional_triggered=acted and bool(step["conditional"]),
                )
            )
    stats = reporting.summarize_decisions(records)
    c, q = stats["counts"], stats["decision_quality"]
    hit, cond = c["n_feasible_acted"], c["n_conditional_feasible"]
    counts = dict(
        **extra,
        acted=c["n_acted"],
        hit=hit,
        direct_hits=hit - cond,
        cond_hits=cond,
        c2_hit=c["n_c2_acted"],
        hard=c["n_hard_violated"],
        unsafe=stats["legacy_audit_only"]["n_legacy_harm"],
        states=c["n_evaluated"],
        possible=c["n_opportunity"],
        uncertain=c["n_opportunity_unknown"],
    )
    return counts, q["intervention_recall_pct"], q["intervention_precision_pct"]


def _delta(full, other, opportunities):
    # Every count is an integer or a mean of ten integers. Subtract in tenths.
    diff = {k: round(full[k] - other[k], 1) for k in COUNTS}
    diff["recall_pp"] = 100 * diff["hit"] / opportunities
    a, b = full["precision_pct"], other["precision_pct"]
    diff["precision_pp"] = None if a is None or b is None else a - b
    return diff


def _components(data, folds, results, seeds, audit):
    uniform = _seed_checks(data, folds, results, seeds, audit)
    panel = defaultdict(lambda: defaultdict(dict))
    for r in data["panel"]:
        panel[tuple(r[k] for k in (*GROUP, *FOLD))][r["world"]][r["action"]] = r

    def setting(s, methods):
        base = results[*s, "A4a"]
        expected = dict(
            folds=ROTATIONS[s.bank],
            states=s.pool * ROTATIONS[s.bank],
            possible=base["possible"],
            uncertain=base["uncertain"],
        )
        out = {}
        for m in methods:
            key = (*s, m)
            row = results[key]
            _check(row, expected, key)
            draws = seeds if m == "uniform" else (m,)
            counts, recall, precision = _project((step for draw in draws for step in folds[*s, draw]), panel)
            scaled = {k: v / len(draws) if len(draws) > 1 else v for k, v in counts.items()}
            _check(
                row,
                dict(
                    **scaled, hit_rate=recall / 100, precision=None if precision is None else precision / 100
                ),
                key,
            )
            values = uniform[s] if m == "uniform" else {k: row[k] for k in COUNTS}
            out[m] = dict(**values, recall_pct=recall, precision_pct=precision)
        return dict(
            s._asdict(),
            states=base["states"],
            opportunities=base["possible"],
            unknown_opportunities=base["uncertain"],
            methods=out,
        )

    main = [setting(s, MAIN_METHODS) for s in MAIN_SETTINGS]
    supp = [setting(s, SUPP_METHODS) for s in SUPP_SETTINGS]
    for r in main:
        methods = r["methods"]
        r["deltas"] = {
            k: _delta(methods["A4a"], methods[m], r["opportunities"]) for k, m in COMPARISONS.items()
        }
    summary = dict(
        settings=len(main),
        total_hard={m: sum(r["methods"][m]["hard"] for r in main) for m in ("A4a", "uniform")},
        uniform_hard_all_seeds=sum(round(r["methods"]["uniform"]["hard"] * len(seeds)) for r in main),
    )
    for k in COMPARISONS:
        lifts = [r["deltas"][k]["recall_pp"] for r in main]
        summary[k] = dict(
            wins=sum(v > 0 for v in lifts),
            ties=lifts.count(0),
            losses=sum(v < 0 for v in lifts),
            mean_recall_lift_pp=mean(lifts),
        )
    return dict(settings=main, summary=summary), dict(settings=supp)


def _usage(rows):
    counts = Counter(r["highest"] for r in rows)
    n = len(rows)
    result = dict(decisions=n)
    for i, level in enumerate(("joint_fit", "per_action_fixed_r", "per_action_expanded_r")):
        result[level + "_count"] = counts[i]
        result[level + "_pct"] = 100 * counts[i] / n
    result["expansion_by_component"] = {
        "H": sum(r["H"] == 2 for r in rows),
        "S": sum(r["S"] == 2 for r in rows),
        "both": sum(r["H"] == r["S"] == 2 for r in rows),
    }
    return result


def _residuals(path, traces, audit):
    rows = _csv(path, lambda r: r["bank"] in ROTATIONS)
    steps = _index(traces, *GROUP, *FOLD)
    by_key = _index(rows, "bank", "size", "reviews", "axis", "level", *FOLD)
    _require(by_key.keys() == steps.keys(), "Residual decisions differ from archived rotations")
    _require(
        Counter(k[:5] for k in by_key) == {s: ROTATIONS[s.bank] for s in AUDIT_SETTINGS},
        "Incomplete residual settings",
    )
    for key, r in by_key.items():
        trace = steps[key]
        dec = trace["decisions"]["A4a"]
        _check(
            r,
            dict(
                seed=trace["seeds"][r["search"]],
                search_queries=dec["search_q"],
                review_queries=dec["confirm_q"],
                result=dec["diagnostics"]["status"],
                highest=max(r["H"], r["S"]),
            ),
            key,
        )
        adjusted = defaultdict(list)
        for item in (r["adjusted"] or "").split("|"):
            if item:
                label, value = item.split("=")
                component, action = label.split("-")
                _require(
                    component in ("H", "S") and action in trace["actions"] and float(value) > 2,
                    f"Invalid expansion in {key}",
                )
                adjusted[component].append(float(value))
        for component in ("H", "S"):
            level = r[component]
            radii = adjusted[component]
            _require(level in (0, 1, 2) and (level == 2) == bool(radii), f"Invalid level in {key}")
            # The adjusted-action column is printed with eight significant digits.
            _require(
                isclose(max(radii, default=2), r[component + "_max_R"], abs_tol=5.1e-8),
                f"Expansion radius mismatch in {key}",
            )
    _agreement(audit, RESIDUALS.name, len(steps), len(rows))
    fzm = [r for r in rows if r["bank"] == MAIN]
    itw = [r for r in rows if r["bank"] in (ITW, I21)]
    supp = [r for r in rows if r["bank"] == SUPP]
    _require((len(fzm), len(itw), len(supp)) == (60, 52, 300), "Residual scope changed")
    return dict(
        total_decisions=len(rows),
        main_5d=dict(fzm_5d=_usage(fzm), itw_5d=_usage(itw), combined_5d=_usage(fzm + itw)),
        supplementary_2d=dict(fzm_2d=_usage(supp)),
    )


def _selection(path, audit):
    rows = _csv(
        path,
        lambda r: (
            (r["tax"], r["mode"], r["delivery"], r["tag"]) == ("Tax-S", "M-Mitig", "含即时条件触发", "n15")
            and r["scene"] in COHORT
            and r["method"] in SELECTION_METHODS
        ),
    )
    idx = _index(rows, "scene", "method")
    _require(idx.keys() == set(product(COHORT, SELECTION_METHODS)), "Incomplete Stage 2.5 grid")
    for m in SELECTION_METHODS:
        parts = [idx[scene, m] for scene in ("fzm", "itw")]
        totals = {
            k: sum(p[k] for p in parts) for k in ("n", "EIR", "ECR", "EMR", "saving", "HAIR", "hard", "viol")
        }
        for field in ("mean_solver_ms", "mean_queries"):
            totals[field] = sum(p[field] * p["n"] for p in parts) / totals["n"]
        _check(idx["all", m], totals, m)

    scenes = {}
    for scene, (n, opportunities) in COHORT.items():
        methods = {}
        for m in SELECTION_METHODS:
            r = idx[scene, m]
            ok, harm = r["EIR"], r["HAIR"]
            _check(
                r,
                dict(n=n, EIR=r["ECR"] + r["EMR"] + r["saving"], HAIR_upper=binomial_upper(harm, n)),
                (scene, m),
            )
            _require(
                0 <= ok <= opportunities
                and 0 <= harm <= n - ok
                and 0 <= r["mean_queries"] <= 32
                and 0 < r["mean_solver_ms"] < float("inf"),
                f"Invalid selection row {scene} {m}",
            )
            methods[m] = dict(
                n=n,
                ok=ok,
                recall_pct=100 * ok / opportunities,
                harm=harm,
                mean_queries=r["mean_queries"],
                mean_solver_ms=r["mean_solver_ms"],
            )
        scenes[scene] = dict(n=n, opportunities=opportunities, methods=methods)
    _agreement(audit, SELECTION.name, len(idx), len(rows))
    return scenes


def _tango(path, scenes, audit):
    rows = _csv(path, lambda r: r["timing_mode"] in (SINGLE, MULTI) and r["tag"] in ("n15", "n00"))
    idx = _index(rows, "tag", "simple", "timing_mode")
    expected = {("n15", "A5o-lin", SINGLE)}
    for m in ("A4a-lin", "A4a-noLR", "A5o"):
        expected.update({("n15", m, SINGLE), ("n15", m, MULTI), ("n00", m, MULTI)})
    _require(idx.keys() == expected, "Unexpected Tango coverage")
    paired = {"n15": {}, "n00": {}}
    all_methods = scenes["all"]["methods"]
    for (tag, m, timing), r in idx.items():
        ref = "A5o" if m == "A5o-lin" else "A4a"
        n, b, c = r["n"], r["b"], r["c"]
        lower, _ = tango_paired_ci(b, c, n)
        speed = r["median_speedup"]
        _require(isfinite(speed) and speed > 0, f"Invalid median speedup {tag} {m}")
        _check(
            r,
            dict(
                ref=ref,
                n=COHORT["all"][0],
                delta_eir=(b - c) / n,
                tango_lower_95=lower,
                mcnemar_p=mcnemar_exact_p(b, c),
            ),
            (tag, m, timing),
        )
        if m == "A5o-lin":
            # Zero discordances imply identical success flags on every history.
            # A zero total for harm also forces zero in each disjoint scene.
            _require(
                b == c == 0 and r["delta_hair"] == 0 and all_methods[ref]["harm"] == 0,
                "Scene-level linear outcomes cannot be inferred",
            )
            for scene in scenes.values():
                base = scene["methods"][ref]
                scene["methods"][m] = dict(
                    n=base["n"],
                    ok=base["ok"],
                    harm=0,
                    recall_pct=base["recall_pct"],
                    mean_queries=None,
                    mean_solver_ms=None,
                    source="paired_zero_discordance",
                )
        if tag == "n15":
            lhs, rhs = all_methods[m], all_methods[ref]
            _require(
                lhs["ok"] - rhs["ok"] == b - c and b <= lhs["ok"] and c <= rhs["ok"],
                f"Discordances inconsistent with selection for {m}",
            )
            _check(
                r,
                dict(
                    delta_hair=(lhs["harm"] - rhs["harm"]) / n,
                    simple_hair_upper_95=binomial_upper(lhs["harm"], n),
                    ref_hair_upper_95=binomial_upper(rhs["harm"], n),
                ),
                (m, timing),
            )
        else:
            _check(
                r,
                dict(
                    delta_hair=0.0,
                    simple_hair_upper_95=binomial_upper(0, n),
                    ref_hair_upper_95=binomial_upper(0, n),
                ),
                (tag, m),
            )
        verdict = (
            lower > -0.06
            and r["delta_hair"] <= 0
            and r["simple_hair_upper_95"] <= r["ref_hair_upper_95"] + 1e-12
            and speed >= 3
        )
        _check(r, dict(non_inferior=verdict), (tag, m, timing))
        # Preserve the archive's last digits after the independent inversion.
        common = dict(
            ref=ref,
            n=n,
            b=b,
            c=c,
            delta_ok_pp=100 * r["delta_eir"],
            delta_harm_pp=100 * r["delta_hair"],
            tango_lower_95=r["tango_lower_95"],
            tango_lower_95_pp=100 * r["tango_lower_95"],
            mcnemar_p=r["mcnemar_p"],
        )
        item = paired[tag].setdefault(
            m,
            dict(
                **common,
                single_thread_median_speedup=None,
                sixteen_thread_median_speedup=None,
                non_inferior={},
            ),
        )
        _check(item, common, (tag, m))
        field = "single_thread_median_speedup" if timing == SINGLE else "sixteen_thread_median_speedup"
        item[field] = speed
        item["non_inferior"][timing] = verdict
    _agreement(audit, TANGO.name, len(idx), len(rows))
    return paired


def _stage2(path, audit):
    scope = {(bank, str(pool), str(confirm)) for bank, pool, confirm in STAGE2_GROUPS}
    rows = _csv(
        path,
        lambda r: (
            (r["开发库"], r["状态数"], r["复核次序数"]) in scope
            and r["轨道"] == "A"
            and r["方法"] in STAGE2_METHODS
        ),
    )
    idx = _index(rows, "开发库", "状态数", "复核次序数", "方法")
    _require(
        idx.keys() == {(*s, m) for s in STAGE2_GROUPS for m in STAGE2_METHODS}, "Incomplete Stage 2 grid"
    )
    groups = []
    for bank, pool, confirm in STAGE2_GROUPS:
        methods = {}
        for m in STAGE2_METHODS:
            key = (bank, pool, confirm, m)
            r = idx[key]
            ok, harm, acted = r["合格状态数"], r["有害状态数"], r["触发状态数"]
            ms = r["平均决策毫秒"]
            _check(
                r,
                {
                    "合格状态数": r["消除越限或无事件降本C1"] + r["受控缓解C2"],
                    "轮换数": ROTATIONS[bank],
                    "评审泄露笔数": 0,
                },
                key,
            )
            _require(
                0 <= ok + harm <= acted <= pool * ROTATIONS[bank]
                and min(ok, harm) >= 0
                and 0 < ms
                and isfinite(ms),
                f"Invalid Stage 2 counts or timing {key}",
            )
            methods[m] = dict(
                ok=ok, harm=harm, mean_solver_ms=ms, acted=acted, unknown_harm=r["有害性未决状态数"]
            )
        before, after = methods["A5"]["harm"], methods["A5-noLR"]["harm"]
        groups.append(
            dict(
                bank=bank,
                pool=pool,
                confirm=confirm,
                rotations=ROTATIONS[bank],
                methods=methods,
                signed_low_rank_removal=dict(harm_before=before, harm_after=after, harm_delta=after - before),
            )
        )
    _agreement(audit, STAGE2.name, sum(len(g["methods"]) for g in groups), len(rows))
    # Bind only the admitted rows from this mixed archive.
    audit["selected_rows_sha256"] = {str(STAGE2): digest(rows)}
    return groups


DEFINITIONS = {
    "component_ablations": "A4a is the full Fixed-R reference. C1-only restricts search and verification. Held outcomes use C1 or C2.",
    "states": "Number of rotation-by-scenario records. Different goals reuse records.",
    "recall_pct": "100 × feasible interventions / known opportunities. Unknown opportunities are tracked separately.",
    "precision_pct": "100 × feasible interventions / all interventions, including unresolved outcomes. Null if none were issued.",
    "c2_unique_hit": "Feasible C2 interventions on records with no known C1 action.",
    "unsafe": "Known archived harm among active interventions. Unknown harm and baseline degradation are separate outcomes.",
    "hard": "Active interventions with a hard-constraint exceedance in the ablation scores.",
    "uniform": "Counts are means over ten seeds. Rates use pooled counts. Extrema are per-seed totals over all rotations.",
    "deltas": "Full minus comparator. Rate differences are percentage points. Summary lifts weight the 11 settings equally.",
    "total_hard": "Sum over settings, using seed means for uniform. uniform_hard_all_seeds sums all ten draws.",
    "hierarchy": "Highest of H (hard) and S (mitigable) per decision. Expansion counts decisions, even when multiple actions expand.",
    "stage25_n15": "Tax-S, M-Mitig, including immediate conditional triggers. Denominators follow the §5.3 per_instance_matrix_13_opp cohort (10/24 Fuzimiao and 3/22 Itaewon).",
    "ok": "Feasible interventions, counted by history in Stage 2.5 and by rotation-by-scenario record in Stage 2.",
    "harm": "Known archived harmful interventions, in the same units as ok.",
    "mean_solver_ms": "Mean decision time in the corresponding archive. A5o-lin has paired outcomes only. Its means are unavailable.",
    "tango": "Paired method minus reference, across all 46 histories. b and c count discordant successes. The one-sided 95% lower limit is a proportion, also given in percentage points. McNemar p is two-sided exact.",
    "speedup": "Median of paired reference / method solver times. Single thread uses win_1thread_clean and sixteen threads uses vdi_16threads. Missing comparisons and nulls indicate no archived estimate.",
    "stage2_5d": "A5 uses earlier focusing than A5o. Signed low-rank removal compares A5-noLR with A5 within one pool and confirmation setting.",
}


def build_report(workspace: Path = ROOT) -> dict:
    workspace = Path(workspace)
    freeze = reporting.validate_freeze_alignment(workspace)
    contract = reporting.load_contract(workspace)
    _require(freeze["freeze_sources_verified"] == 8, "Incomplete freeze")
    for scene in ("fzm", "itw", "fzm_2d"):
        main = scene != "fzm_2d"
        _check(
            reporting.scene_spec(scene, contract),
            dict(
                latent_dim=5 if main else 2,
                included_in_primary_tables=main,
                role="development_primary" if main else "supplementary_controlled_2d",
            ),
            scene,
        )

    inputs = (reporting.CONTRACT_RELPATH, reporting.FREEZE_RELPATH, ABLATION, RESIDUALS, TANGO, SELECTION)
    audit = dict(
        simulation_runs=0,
        freeze={"freeze_sources_verified": freeze["freeze_sources_verified"]},
        contract_version=contract["version"],
        input_sha256={str(p): sha(workspace / p) for p in inputs},
        csv_manifest_rows={},
        comparisons={},
        scope="ZIP manifest and fold-level checks reuse the §5.4 archive audit. Standalone CSV checks cover the selected rows only. Counts, ratios, group totals and paired tests are checked where available. Timings are archived measurements.",
    )
    # The same ZIP backs §5.4. Reuse its checksum, fold, pair and contrast
    # verification, then check the individual seed rows and the §5.5 projections.
    data = sec54._read_archive(
        workspace / ABLATION,
        "ablation",
        audit,
        ("results", "random_seeds", "contrasts", "paired", "folds", "panel", "selection"),
    )
    _require(
        {tuple(r[k] for k in ("bank", "n", "confirm", "axis", "level")) for r in data["results"]}
        == set(AUDIT_SETTINGS),
        "Unexpected ablation grid",
    )
    folds, results, seeds = sec54._ablation_audit(data, audit)
    main, supp = _components(data, folds, results, seeds, audit)
    hierarchy = _residuals(workspace / RESIDUALS, data["traces"], audit)
    scenes = _selection(workspace / SELECTION, audit)
    paired = _tango(workspace / TANGO, scenes, audit)
    stage2 = _stage2(workspace / STAGE2, audit)
    checks = audit["comparisons"].values()
    audit["csv_rows_compared"] = sum(c["rows_checked"] for c in checks)
    audit["csv_agreement_pct"] = 100 * sum(c["matched"] for c in checks) / audit["csv_rows_compared"]
    return dict(
        schema="paper_b_sec55_standardized_metrics_v1",
        audit=audit,
        method_catalog=_catalog(contract),
        definitions=DEFINITIONS,
        component_ablations_5d=main,
        hierarchical_uncertainty_usage=hierarchy,
        kernel_solver_efficiency=dict(stage25_n15=scenes, tango=paired, stage2_5d=stage2),
        supplementary_2d_ablation=supp,
    )


def main():
    report = build_report()
    write(ROOT / OUTPUT, report)
    for name, check in report["audit"]["comparisons"].items():
        print(f"{name}: {check['matched']}/{check['rows_checked']} ({check['agreement_pct']}%)")
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    main()
