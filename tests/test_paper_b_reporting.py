"""Tests for the single-source Paper B reporting contract and projection layer."""

from __future__ import annotations

import json
from hashlib import sha256
from pathlib import Path

import pytest

from crowd_control_agent.analysis.v4_cal_radius import (
    compute_scene_cal_radius,
    summarize_rates,
)

from crowd_control_agent.evaluation.open_scene_metrics_v3 import Outcome, Pair, Rule
from crowd_control_agent.evaluation.paper_b_reporting import (
    DecisionRecord,
    canonical_method_id,
    load_contract,
    method_category,
    method_display_name,
    project_pair,
    scene_spec,
    summarize_decisions,
    validate_freeze_alignment,
)


def test_freeze_alignment_and_sha256_invariance():
    report = validate_freeze_alignment()
    assert report["freeze_sources_verified"] == 8
    assert report["scenes_verified"] == ["bund", "fzm", "itw", "lkf"]
    assert report["primary_method"]["internal_label"] == "A5o"
    assert report["primary_method"]["paper_en"] == "PhysRes-Active"


def test_method_aliases_and_categories():
    contract = load_contract()
    assert canonical_method_id("Ours-v4-hier", contract) == "A5o"
    assert canonical_method_id("标定半径", contract) == "A5o"
    assert method_display_name("A5o", lang="en", contract=contract) == "PhysRes-Active"
    assert method_category("A5o", contract) == "primary"

    assert canonical_method_id("分级成组抽样", contract) == "B4-Mitig"
    assert method_display_name("B4-Mitig", lang="en", contract=contract) == "CVaR-SAA (Tiered)"
    assert method_category("B4-Mitig", contract) == "fair_criterion_baseline"

    assert canonical_method_id("固定半径", contract) == "A4a"
    assert method_display_name("A4a", lang="en", contract=contract) == "PhysRes-Active (Fixed-R)"
    assert method_category("A4a", contract) == "ablation"

    with pytest.raises(KeyError):
        canonical_method_id("unknown_method_xyz", contract)


def test_scene_roles_isolate_2d_supplementary_variant():
    contract = load_contract()
    assert scene_spec("fzm", contract)["included_in_primary_tables"] is True
    assert scene_spec("fuzimiao_qinhuai_track_a_v1", contract)["latent_dim"] == 5
    assert scene_spec("itw", contract)["included_in_primary_tables"] is True
    assert scene_spec("lkf", contract)["role"] == "prospective_blind_holdout"
    assert scene_spec("bund", contract)["role"] == "prospective_blind_holdout"
    assert scene_spec("fzm_2d", contract)["included_in_primary_tables"] is False
    assert scene_spec("fzm_2d", contract)["role"] == "supplementary_controlled_2d"


def test_project_pair_separates_hard_violation_from_baseline_degradation():
    """Reducing a hard violation from 102% to 36% violates hard limit but does NOT degrade baseline."""
    rule = Rule(rescue=0.35, mitigation=0.15, reduction=0.25, peak=0.40, duration=90.0, allow_relief=True)
    soft = frozenset({"wende/rolling_flow"})

    base = Outcome(
        cost=300.0,
        effective=False,
        events={"wende/occupancy_people": (1.0267, 120.0, 200.0)},
        missing=frozenset(),
    )
    improved_but_still_hard = Outcome(
        cost=320.0,
        effective=True,
        events={"wende/occupancy_people": (0.36, 40.0, 60.0)},
        missing=frozenset(),
    )
    pair = Pair.compare(base, improved_but_still_hard, hurdle=15.0, soft=soft, loss_tolerance=0.0)
    proj = project_pair(pair, rule)

    assert proj.grade == "-"
    assert proj.feasible is False
    assert proj.hard_violated is True
    assert proj.degraded_vs_baseline is False
    assert proj.legacy_harm is True
    assert proj.max_exceedance_ratio == pytest.approx(0.36)


def test_project_pair_flags_true_degradation_on_new_exceedance_or_safe_cost_increase():
    rule = Rule(rescue=0.35, mitigation=0.15, reduction=0.25, peak=0.40, duration=90.0, allow_relief=True)
    soft = frozenset({"wende/rolling_flow"})

    safe_base = Outcome(cost=200.0, effective=False, events={}, missing=frozenset())
    costlier_action = Outcome(cost=210.0, effective=True, events={}, missing=frozenset())
    proj_cost = project_pair(
        Pair.compare(safe_base, costlier_action, hurdle=15.0, soft=soft, loss_tolerance=0.0),
        rule,
    )
    assert proj_cost.hard_violated is False
    assert proj_cost.degraded_vs_baseline is True
    assert proj_cost.legacy_harm is True

    spillback_action = Outcome(
        cost=180.0,
        effective=True,
        events={"wenyuan/rolling_flow": (0.20, 30.0, 30.0)},
        missing=frozenset(),
    )
    proj_new = project_pair(
        Pair.compare(safe_base, spillback_action, hurdle=15.0, soft=soft, loss_tolerance=0.0),
        rule,
    )
    assert proj_new.degraded_vs_baseline is True
    assert "new_event" in proj_new.reasons


def test_summarize_decisions_computes_standard_confusion_and_physical_metrics():
    records = [
        # 1. Opportunity, acted & feasible C1 (conditional)
        DecisionRecord(
            instance_id="h1",
            acted=True,
            has_opportunity=True,
            feasible=True,
            grade="C1",
            hard_violated=False,
            any_violated=False,
            degraded_vs_baseline=False,
            legacy_harm=False,
            max_exceedance_ratio=0.0,
            baseline_cost=200.0,
            actual_cost=220.0,
            delay_increase_s=20.0,
            exposure_reduction_s=30.0,
            queries_used=28,
            conditional_triggered=True,
        ),
        # 2. Opportunity, missed (status quo kept)
        DecisionRecord(
            instance_id="h2",
            acted=False,
            has_opportunity=True,
            feasible=False,
            grade="-",
            hard_violated=True,
            any_violated=True,
            degraded_vs_baseline=False,
            legacy_harm=False,
            max_exceedance_ratio=0.50,
            baseline_cost=300.0,
            actual_cost=300.0,
            delay_increase_s=0.0,
            exposure_reduction_s=0.0,
            queries_used=32,
        ),
        # 3. No opportunity, wrongly acted (still hard-violated, not degraded)
        DecisionRecord(
            instance_id="h3",
            acted=True,
            has_opportunity=False,
            feasible=False,
            grade="-",
            hard_violated=True,
            any_violated=True,
            degraded_vs_baseline=False,
            legacy_harm=True,
            max_exceedance_ratio=0.30,
            baseline_cost=400.0,
            actual_cost=420.0,
            delay_increase_s=20.0,
            exposure_reduction_s=10.0,
            queries_used=30,
        ),
        # 4. No opportunity, correctly abstained (safe status quo)
        DecisionRecord(
            instance_id="h4",
            acted=False,
            has_opportunity=False,
            feasible=False,
            grade="-",
            hard_violated=False,
            any_violated=False,
            degraded_vs_baseline=False,
            legacy_harm=False,
            max_exceedance_ratio=0.0,
            baseline_cost=100.0,
            actual_cost=100.0,
            delay_increase_s=0.0,
            exposure_reduction_s=0.0,
            queries_used=26,
        ),
    ]
    out = summarize_decisions(records)
    assert out["decision_quality"]["intervention_recall_pct"] == pytest.approx(50.0)
    assert out["decision_quality"]["intervention_precision_pct"] == pytest.approx(50.0)
    assert out["decision_quality"]["false_intervention_rate_pct"] == pytest.approx(50.0)
    assert out["decision_quality"]["baseline_degradation_rate_pct"] == pytest.approx(0.0)
    assert out["decision_quality"]["rule_density_pct"] == pytest.approx(100.0)
    assert out["physical_outcomes"]["hard_violation_rate_pct"] == pytest.approx(50.0)
    assert out["physical_outcomes"]["mean_max_exceedance_ratio_pct"] == pytest.approx(20.0)
    assert out["physical_outcomes"]["relative_cost_change_pct"] == pytest.approx(3.75)
    assert out["computation"]["mean_sim_queries"] == pytest.approx(29.0)
    assert out["legacy_audit_only"]["legacy_eir_pct"] == pytest.approx(25.0)
    assert out["legacy_audit_only"]["legacy_hair_pct"] == pytest.approx(25.0)


ROOT = Path(__file__).resolve().parents[1]
PROTOCOLS = ROOT / "config/experiments/protocols"
FREEZE = PROTOCOLS / "paper_b_v4_evaluation_and_method_freeze.json"
ADDENDUM = PROTOCOLS / "paper_b_v4_bund_addendum.json"
V2 = "64dc1b83e1170de45d5268127c75ce1ddb11ffb70edda71a0dfe0e6a5ae8c981"
V1 = "21bb7728e2b52ed0a44e2e5d9e376a2a3247dae15aa9739a7b38a4e3a9d9d1a4"


def test_frozen_sources():
    raw = FREEZE.read_bytes()
    assert b"\r" not in raw and sha256(raw).hexdigest() == V2
    sources = json.loads(raw)["frozen_sources"]
    assert len(sources) == 8
    assert sources["config/experiments/protocols/paper_b_primary_method_freeze.json"] == V1
    for path, expected in sources.items():
        assert sha256((ROOT / path).read_bytes()).hexdigest() == expected, path


def test_bund_addendum():
    raw = ADDENDUM.read_bytes()
    assert b"\r" not in raw and raw.endswith(b"\n")
    doc = json.loads(raw)
    assert doc["schema"] == "paper_b_v4_bund_addendum_v1"
    assert doc["frozen_date"] == "2026-12-22"
    assert doc["source_freeze_v2_path"] == FREEZE.relative_to(ROOT).as_posix()
    assert doc["source_freeze_v2_sha256"] == V2
    assert doc["source_freeze_v1_sha256"] == V1
    assert doc["scene"] == "bund"
    spec = json.loads(FREEZE.read_bytes())["scenes"]["bund"]
    assert doc["scene_id"] == spec["scene_id"] == "bund_v2041_r4_track_a_v1"
    assert 0 < doc["calibrated_radius"] <= 4
    fields = (
        "expected_monitor_count",
        "soft",
        "hard_metrics",
        "facility_registry",
        "actions",
        "hurdles",
        "epsilon_loss",
        "cost_unit",
        "cost_formula",
    )
    assert doc["monitors_and_actions"] == {k: spec[k] for k in fields}
    assert (
        sum(len(r["facilities"]) for r in spec["facility_registry"]) == spec["expected_monitor_count"] == 31
    )
    assert len(spec["actions"]) == 6
    flags = doc["holdout_blind_attestation"]
    assert set(flags) == {
        "bund_validation_or_truth_viewed",
        "lkf_validation_or_truth_viewed",
        "gate5_released_for_holdout",
    }
    assert all(value is False for value in flags.values())
    audit = doc["calibration_audit"]
    assert audit["cal_archive"] == "native_banks/bund_ta_cal"
    assert (
        audit["cal_evaluation_sha256"] == "2578e882546f1fe7c2f3d17b14ab9068b1d3c70a40ccb450611ad699bf0d22d1"
    )
    assert audit["histories"] == len(audit["per_history_loo_radii"]) == 10
    assert audit["total_cells"] == audit["grid_complete_cells"] == 1920
    assert audit["missing_cells"] == 0
    assert audit["loo_covered_cells"] == 1719
    assert audit["loo_coverage_rate"] == 1719 / 1920


def test_higher_and_history_loo():
    # Pooled index ceil(0.9 * 11) = 10. The second fold includes a tie at 1.
    result = summarize_rates({"a": [1] * 8, "b": [1, 2, 3, 4]}, 8)
    assert result["calibrated_radius"] == 3
    assert result["per_history_loo_radii"] == {"a": 4, "b": 1}
    assert result["missing_cells"] == 4
    assert result["loo_covered_cells"] == 9
    assert result["loo_coverage_rate"] == 9 / 12


def test_reject_other_archives():
    with pytest.raises(ValueError, match="scene calibration archive"):
        compute_scene_cal_radius(ROOT, "bund", "native_banks/lkf_ta_cal")


@pytest.mark.parametrize("scene", ["lkf", "bund"])
def test_local_calibration(scene):
    bank = ROOT / "native_banks" / f"{scene}_ta_cal"
    if not bank.is_dir():
        pytest.skip("Local calibration bank unavailable")
    result = compute_scene_cal_radius(ROOT, scene)
    assert result["grid_complete_cells"] == 1920
    assert result["missing_cells"] == 0
    if scene == "lkf":
        assert abs(result["calibrated_radius"] - 0.5937941758227137) <= 1e-12
        assert result["loo_covered_cells"] == 1716
        assert result["loo_coverage_rate"] == 0.89375
    else:
        doc = json.loads(ADDENDUM.read_bytes())
        audit = doc["calibration_audit"]
        raw = (bank / "track_a_evaluation.json").read_bytes()
        assert sha256(raw).hexdigest() == audit["cal_evaluation_sha256"]
        assert json.loads(raw)["prefix_calibration_sha256"] == audit["prefix_calibration_sha256"]
        assert abs(result.pop("calibrated_radius") - doc["calibrated_radius"]) <= 1e-12
        assert result.pop("per_history_loo_radii") == pytest.approx(
            audit["per_history_loo_radii"], abs=1e-12, rel=0
        )
        for key, value in result.items():
            assert audit[key] == value


def test_intervention_f1_counts_and_empty_denominators():
    from crowd_control_agent.evaluation.paper_b_reporting import intervention_f1

    def counts(acted, ok, degraded, opp=25):
        return dict(n_evaluated=70, n_opportunity=opp, n_opportunity_unknown=0,
                    n_acted=acted, n_feasible_acted=ok, n_degraded_vs_baseline=degraded)

    assert intervention_f1(counts(0, 0, 0)) == 0
    assert intervention_f1(counts(0, 0, 0, opp=0)) is None
    assert intervention_f1(counts(3, 0, 1, opp=0)) == 0
    assert intervention_f1(dict(counts(5, 1, 0), n_opportunity_unknown=1)) is None


def test_risk_adjusted_f1_extra_cost_and_boundary_cases():
    from fractions import Fraction
    from crowd_control_agent.evaluation.paper_b_reporting import (
        intervention_f1, risk_adjusted_intervention_f1 as score,
    )

    row = dict(n_evaluated=70, n_acted=15, n_feasible_acted=14,
               n_opportunity=25, n_opportunity_unknown=0, n_degraded_vs_baseline=1)
    assert score(row, 0) == score(dict(row, n_degraded_vs_baseline=0)) == intervention_f1(row)
    assert score(row) == Fraction(28, 41)
    assert score(row, 2) == Fraction(2, 3)
    assert score(row, 0) > score(row, Fraction(1, 2)) > score(row) > score(row, 2)
    assert score(dict(row, n_opportunity_unknown=1)) is None
    empty = dict(row, n_acted=0, n_feasible_acted=0, n_degraded_vs_baseline=0)
    assert score(empty) == 0
    assert score(dict(empty, n_opportunity=0)) is None
    with pytest.raises(ValueError, match="penalty"):
        score(row, -1)
    with pytest.raises(ValueError, match="degraded"):
        score(dict(row, n_degraded_vs_baseline=16))
