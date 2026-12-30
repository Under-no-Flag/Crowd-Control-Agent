"""Offline checks for the Paper B §5.3 archive projection and its denominators."""

import json
from collections import Counter
from fractions import Fraction
from zipfile import ZipFile

import pytest

from crowd_control_agent.evaluation import paper_b_sec53_report as sec53
from crowd_control_agent.evaluation.open_scene_metrics_v3 import Rule


@pytest.fixture(scope="module")
def report():
    return sec53.build_report()


def test_five_paired_replications_use_channel_maxima_and_mean_cost():
    config = {"soft": ["flow"], "bridge_occupancy": [], "hurdles": {"u1": 15}, "epsilon_loss": 0}
    rule = Rule(0.35, 0.15, 0.25, 0.4, 90)
    orders = [
        {
            "seed": i,
            "actions": {
                "u0": [100 + i, True, [["gate/flow", 20, 10, False, 80, 90]], []],
                "u1": [110 - i, True, [["gate/flow", 14 - i, 10, False, 10 + i, 22 - i]], []],
            },
        }
        for i in range(5)
    ]
    history = {"truth": orders, "menu": ["gate/flow"]}
    panel = sec53._panel(history, config, "Tax-S", rule)
    pair = panel.pairs["u1"]
    assert (pair.baseline.cost, pair.action.cost) == (102, 108)
    assert pair.action.events["gate/flow"] == (0.4, 14, 22)
    assert (panel.best, panel.choices) == ("C2", ("u1",))
    orders[-1]["seed"] = 0
    with pytest.raises(ValueError, match="repeated order"):
        sec53._panel(history, config, "Tax-S", rule)
    orders.pop()
    with pytest.raises(ValueError, match="five paired"):
        sec53._panel(history, config, "Tax-S", rule)


def test_archive_agreement_and_method_catalog(report):
    audit = report["audit"]
    assert audit["simulation_runs"] == 0
    assert audit["freeze"]["freeze_sources_verified"] == 8
    assert audit["history.csv"]["b32_rows_by_track"] == {"n15": 848, "n00": 851}
    for file, n in (("history.csv", 11321), ("hard_summary.csv", 38)):
        assert audit[file]["rows_checked"] == audit[file]["matched"] == n
        assert audit[file]["agreement_pct"] == 100
    catalog = report["method_catalog"]
    assert len(catalog) == 19
    assert catalog["A5o"]["display_name"] == "PhysRes-Active"
    assert catalog["Fixed-pairs"]["contract_id"] == "Static-1D-16"
    assert catalog["Fixed-reviewed"]["contract_id"] == "Static-1D-LOO"
    assert {k for k, v in catalog.items() if v["category"] == "ablation"} == {
        "A4a",
        "Ours-v2.2",
        "Ours-v3-hier",
    }


@pytest.mark.parametrize("track,reviewed", [("n15", (12, 8, 20)), ("n00", (11, 12, 23))])
def test_partitions_and_matched_only_denominators(report, track, reviewed):
    main = report[f"main_b32_{track}"]
    cohorts = [("fzm", 24, 8, 2, 6, 8), ("itw", 22, 3, 0, 5, 14), ("combined", 46, 11, 2, 11, 22)]
    for (scene, n, c1, c2_only, safe, violated), n_reviewed in zip(cohorts, reviewed, strict=True):
        group = main[scene]
        assert (group["n"], group["opportunity_C1"], group["opportunity_C2_only"]) == (n, c1, c2_only)
        assert (group["baseline_safe"], group["baseline_violated"]) == (safe, violated)
        assert group["methods"].keys() == report["method_catalog"].keys()
        assert group["mcnemar_vs_a5o"].keys() == group["methods"].keys() - {"A5o"}
        for name, m in group["methods"].items():
            assert m["n"] == (n_reviewed if name == "Fixed-reviewed" else n)
            assert m["n"] + m["missing"] == n
            assert m["opportunities"] + m["missing_opportunities"] == c1 + c2_only
            assert m["n"] == m["opportunities"] + m["no_opportunity"]
            assert m["opportunities"] == m["ok"] + m["miss"] + m["wrong"]
            assert m["acted"] == m["ok"] + m["wrong"] + m["false_act"]
            assert m["ok"] == m["direct_hit"] + m["cond_hit"] == m["C1"] + m["C2"]
            assert m["false_act"] == m["safe_base_act"] + m["viol_no_opp_act"]
            assert m["degradation_rate_pct"] == pytest.approx(100 * m["degraded_count"] / m["n"])
            if name != "A5o":
                assert group["mcnemar_vs_a5o"][name]["n"] == m["n"]


def test_main_physical_outcomes_interventions_and_queries(report):
    combined = report["main_b32_n15"]["combined"]["methods"]
    primary = combined["A5o"]
    assert (primary["acted"], primary["ok"], primary["direct_hit"], primary["cond_hit"]) == (6, 6, 4, 2)
    assert (primary["C1"], primary["C2"], primary["miss"]) == (5, 1, 7)
    assert primary["recall_pct"] == pytest.approx(600 / 13)
    assert primary["precision_pct"] == 100
    assert primary["fpr_pct"] == primary["degradation_rate_pct"] == 0
    assert primary["hard_exceedance_rate_pct"] == pytest.approx(1600 / 46)
    assert primary["active_hard_exceedance_count"] == 0
    assert primary["total_exceedance_rate_pct"] == pytest.approx(3000 / 46)
    assert primary["degraded_upper95_pct"] == pytest.approx(100 * (1 - 0.05 ** (1 / 46)))
    assert primary["max_exceedance_ratio_p95_pct"] == pytest.approx(1772.5)
    assert primary["max_exceedance_gain_pp"] == pytest.approx(4.267279821627648)
    assert primary["relative_cost_change_pct"] == pytest.approx(3.064476494407504)
    assert primary["mean_queries"] == pytest.approx(1338 / 46)
    assert primary["mean_search_queries"] + primary["mean_confirm_queries"] == pytest.approx(
        primary["mean_queries"]
    )
    assert combined["B5"]["mean_queries"] is None
    assert combined["B5+Cert"]["mean_queries"] is None
    assert combined["B3"]["mean_search_queries"] is None
    assert combined["u0"]["precision_pct"] is None
    assert combined["u0"]["mean_queries"] == 0
    assert combined["u0"]["final_hard_exceedance_count"] == 16
    assert combined["u0"]["legacy_harm_count"] == 0
    assert report["main_b32_n00"]["combined"]["methods"]["A5o"]["ok"] == 5


def test_exact_mcnemar_discordance_direction_and_partial_cohort(report):
    paired = report["main_b32_n15"]["combined"]["mcnemar_vs_a5o"]
    assert paired["Ours-v3-hier"]["ok"] == {"a5o_only": 6, "other_only": 0, "p_value": 0.03125}
    assert paired["Fixed-sample"]["ok"] == {"a5o_only": 0, "other_only": 4, "p_value": 0.125}
    assert paired["Fixed-reviewed"]["opportunities"] == 1
    assert paired["Fixed-reviewed"]["ok"] == {"a5o_only": 0, "other_only": 0, "p_value": 1}
    assert paired["B1"]["degraded_vs_baseline"]["other_only"] == 30
    assert paired["B1"]["legacy_harm"]["other_only"] == 31


def test_all_archived_b32_pairs_match_on_hit_and_legacy_harm(report):
    with ZipFile(sec53.ROOT / sec53.OPPORTUNITY) as archive:
        rows = [r for r in sec53._rows(archive, "paired.csv") if r["budget"] == "32"]
    assert len(rows) == 2 * 3 * 18
    for r in rows:
        scene = "combined" if r["scene"] == "both" else r["scene"]
        paired = report[f"main_b32_{r['track']}"][scene]["mcnemar_vs_a5o"][r["method"]]
        assert (paired["n"], paired["opportunities"]) == (int(r["n"]), int(r["opp"]))
        for event, suffix, p in (("ok", "", "p_raw"), ("legacy_harm", "_harm", "harm_p_raw")):
            assert paired[event] == {
                "a5o_only": int(r["only_A5o" + suffix]),
                "other_only": int(r["only_other" + suffix]),
                "p_value": float(r[p]),
            }


def test_tax_h_distinguishes_residual_hard_events_and_degradation(report):
    hard = report["tax_h_sensitivity_fzm"]
    assert (hard["n"], hard["opportunities"]) == (24, 8)
    assert set(hard["promoted_monitors"]) == {
        "wende/occupancy_people",
        "wenyuan/occupancy_people",
        "pingjiang/occupancy_people",
    }
    for name, h in hard["methods"].items():
        soft = report["main_b32_n15"]["fzm"]["methods"][name]
        assert h["n"] == soft["n"] == len(h["hard_violated"])
        assert h["acted"] == soft["acted"]
        assert sum(h["hard_violated"].values()) == h["final_hard_exceedance_count"]
        assert h["degraded_vs_baseline_count"] == soft["degraded_count"]
        assert h["max_exceedance_ratio_mean_pct"] == soft["max_exceedance_ratio_mean_pct"]
    fixed = hard["methods"]["Fixed-sample"]
    assert fixed["ok"] == 7
    assert fixed["final_hard_exceedance_count"] == 11
    assert fixed["active_hard_exceedance_count"] == fixed["legacy_harm_count"] == 3
    assert fixed["degraded_vs_baseline_count"] == 0
    assert fixed["degraded_upper95_pct"] < fixed["legacy_harm_upper95_pct"]
    assert hard["methods"]["A5o"]["final_hard_exceedance_count"] == 12


def test_instance_matrix_preserves_archived_anchor_and_distinguishes_missing_from_hold(report):
    matrix = report["per_instance_matrix_13_opp"]
    assert Counter(row["scene"] for row in matrix) == {"fzm": 10, "itw": 3}
    cells = {row["history"]: row["methods"] for row in matrix}
    assert all(row.keys() == report["method_catalog"].keys() for row in cells.values())
    assert cells["fzm1-v07"]["A5o"]["trigger"] == "conditional"
    assert cells["fzm1-v12"]["A5o"]["action"] == "u1"
    assert cells["fzm1-v12"]["A5o"]["grade"] == "C2"
    assert cells["fzm1-v12"]["A5o"]["trigger"] == "direct"
    assert cells["fzm1-v14"]["A5o"]["conditional_issued"] is True
    assert cells["fzm1-v14"]["A5o"]["trigger"] == "hold"
    assert cells["fzm1-v14"]["Fixed-reviewed"]["action"] is None
    assert cells["fzm1-v16"]["Fixed-reviewed"]["action"] == "u0"
    for name, stats in report["main_b32_n15"]["combined"]["methods"].items():
        assert sum(row[name]["grade"] in ("C1", "C2") for row in cells.values()) == stats["ok"]


def test_rotation_curves_and_common_history_are_different_denominators(report):
    scaling = report["budget_scaling"]
    fzm, itw = (scaling["rotations"][s] for s in ("fzm", "itw"))
    assert (fzm["size"], fzm["n"], fzm["opportunities"]) == (32, 192, 187)
    assert (itw["size"], itw["n"], itw["opportunities"], itw["unknown_opportunity"]) == (12, 240, 15, 6)
    for scene in (fzm, itw):
        assert len(scene["curves"]) == 7
        for points in scene["curves"].values():
            assert [p["budget"] for p in points] == [12, 16, 24, 32, 48, 64, 96]
    assert [p["ok"] for p in fzm["curves"]["A5o"]] == [59, 87, 112, 117, 141, 143, 139]
    assert [p["ok"] for p in itw["curves"]["A5o"]] == [0, 0, 2, 3, 3, 3, 3]
    assert itw["curves"]["A5o"][3]["max_exceedance_gain_pp"] is None
    assert itw["curves"]["A4a"][3]["fpr_pct"] == pytest.approx(100 / 219)
    common = scaling["common_46"]
    assert [r["n"] for r in common["n15"]["per_budget"]] == [37, 32, 38, 46, 32, 23, 20]
    assert common["n15"]["all_budgets"]["combined"] == {"n": 15, "opportunities": 1}
    assert common["n00"]["all_budgets"]["combined"] == {"n": 14, "opportunities": 1}


def test_switching_regimes_retain_whole_setting_and_switch_only_results(report):
    regimes = report["dynamic_switching_vs_fixed"]["by_regime"]
    none, some = regimes["switch_required==0"], regimes["switch_required>0"]
    assert (len(none), len(some)) == (226, 176)
    assert all(r["switch_required"] == r["necessary_hit"] == 0 for r in none)
    assert all(
        r["switch_required"] > 0 and r["switch_required_subset"]["a_hit"] == r["necessary_hit"] for r in some
    )
    rows = [r for r in none + some if r["scene"] == "fzm" and r["size"] == r["budget"] == 32]
    caps = {r["level"]: r for r in rows if r["axis"] == "time_cap" and r["control"] == "Fixed-sample"}
    assert [caps[t]["switch_required"] for t in (90, 105, 120, 150)] == [8, 82, 9, 0]
    assert (caps[105]["net_hits"], caps[105]["necessary_hit"]) == (14, 33)
    assert (caps[150]["net_hits"], caps[150]["net_harm"]) == (-34, -3)
    hard = next(
        r for r in rows if r["track"] == "n15" and r["tax"] == "Tax-H" and r["control"] == "Fixed-sample"
    )
    assert (hard["f_harm"], hard["a_harm"], hard["harm_avoided_hold"]) == (3, 0, 3)


@pytest.mark.parametrize("source,field", [("history.csv", "wes"), ("hard_summary.csv", "HAIR")])
def test_mismatch_stops_publication(monkeypatch, tmp_path, source, field):
    original = sec53._rows

    def altered(archive, name):
        rows = original(archive, name)
        if name == source:
            rows[0][field] = "999"
        return rows

    output = tmp_path / "previous.json"
    output.write_text("{}", encoding="utf-8")
    monkeypatch.setattr(sec53, "OUTPUT", output)
    monkeypatch.setattr(sec53, "_rows", altered)
    with pytest.raises(ValueError, match=rf"{source}.*{field} archived"):
        sec53.main()
    assert json.loads(output.read_bytes()) == {}


def test_cross_check_rejects_missing_record_even_if_other_rows_match():
    with ZipFile(sec53.ROOT / sec53.OPPORTUNITY) as archive:
        rows = sec53._rows(archive, "history.csv")
        panels = {(r["scene"], r["history"]) for r in rows}
        with pytest.raises(ValueError, match="Unaccounted history"):
            sec53._coverage(archive, panels, rows[1:])


@pytest.fixture(scope="module")
def intervention_comparison():
    for source in ("out/step0-20261224/step0-v4/summary.csv", "out/paper_b_v5_1_sealed_70h/histories.csv"):
        if not (sec53.ROOT / source).is_file():
            pytest.skip(f"Local three-scene evaluation unavailable: {source}")
    return sec53.intervention_comparison()


def test_opportunity_outcomes_by_budget(intervention_comparison):
    outcomes = intervention_comparison["opportunity_outcomes"]
    keys = ("direct_c1", "conditional_c1", "feasible_c2",
            "nondegrading_miss", "degraded", "status_quo")
    assert {b: tuple(row[k] for k in keys) for b, row in outcomes.items()} == {
        12: (3, 2, 1, 1, 0, 18),
        16: (4, 1, 1, 0, 0, 19),
        24: (3, 5, 1, 0, 0, 16),
        32: (3, 5, 1, 0, 0, 16),
        48: (4, 8, 0, 0, 0, 13),
        64: (4, 10, 0, 0, 1, 10),
        96: (4, 9, 0, 1, 1, 10),
    }


def test_risk_adjusted_f1_table_and_pooled_winners(intervention_comparison):
    result = intervention_comparison
    assert len(result["counts"]) == 14 * 7
    assert "B3" not in result["names"]
    assert result["names"]["B3-Mitig"] == "MAP-CRN (Tiered)"
    assert result["primary"] == "V5.1"
    assert sec53.DEGRADATION_PENALTY == 1
    for key, c in result["counts"].items():
        expected = 2 * c["n_feasible_acted"] / (
            c["n_acted"] + c["n_opportunity"] + c["n_degraded_vs_baseline"]
        )
        assert float(result["scores"][key]) == pytest.approx(expected)
    for b in sec53.BUDGETS:
        winner = "B7" if b <= 24 else "B3-Mitig" if b == 32 else "V5.1"
        assert result["winners"][b] == (winner,)
        assert result["counts"]["lkf", "B5+Cert", b]["n_evaluated"] == 24
    assert float(result["scores"]["pooled", "V5.1", 64]) == pytest.approx(28 / 41)
    assert float(result["scores"]["lkf", "B3-Mitig", 64]) == pytest.approx(12 / 21)
    manuscript = sec53.ROOT / "Writing/PaperB/Chinese/06_实验设计与结果分析.md"
    assert sec53.intervention_table(result) in manuscript.read_text(encoding="utf-8")


def test_penalty_sensitivity_matches_table_and_winner_switch(intervention_comparison):
    result = intervention_comparison
    data = sec53.penalty_sensitivity(result)
    methods = (*sec53.COMPARATORS, result["primary"])
    reference = data["weights"].index(sec53.DEGRADATION_PENALTY)
    for (method, budget), series in data["curves"].items():
        assert series[reference] == result["scores"]["pooled", method, budget]
        assert all(a >= b for a, b in zip(series, series[1:]))
    switch = Fraction(11, 9)
    for b in sec53.BUDGETS:
        spans = data["intervals"][b]
        if b == 32:
            assert spans == [(0, switch, "B3-Mitig"), (switch, 2, "V5.1")]
            for m in ("B3-Mitig", "V5.1"):
                row = result["counts"]["pooled", m, b]
                assert sec53.reporting.risk_adjusted_intervention_f1(row, switch) == Fraction(9, 17)
        else:
            assert spans == [(0, 2, "B7" if b < 32 else "V5.1")]
        for i, weight in enumerate(data["weights"]):
            best = max(data["curves"][m, b][i] for m in methods)
            assert all(data["curves"][m, b][i] == best for lo, hi, m in spans if lo <= weight <= hi)
    assert float(data["crossover"]) == pytest.approx(0.95274965, abs=1e-7)
    assert float(data["level"]) == pytest.approx(0.54116596, abs=1e-7)
