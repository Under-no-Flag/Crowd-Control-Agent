"""Synthetic, scene-independent regression coverage for the v2 public API."""

from copy import deepcopy
from itertools import product
from random import Random

import pytest

from crowd_control_agent.evaluation.urban_oracle import (
    build_facility_exceedance_summary,
    classify_history,
    classify_history_v2,
    classify_panel_v2,
    score_decision_dual,
    summarize_dual_evaluation,
    validate_facility_exceedance_summary,
)


ACTIONS = tuple(f"a{i}" for i in range(6))
HURDLES = {a: 0 if a == "a0" else 5 for a in ACTIONS}
SEEDS = tuple(range(5))


def row(safe=False, cost=10, effective=True):
    return {"margin": -1 if safe else 1, "J": cost, "effective": effective}


def panel(n, baseline_safe=False):
    return {w: {**{a: row() for a in ACTIONS[1:]},
                "a0": row(baseline_safe, 100, False)} for w in range(n)}


def classify(p, centre=0, verification=None, **kwargs):
    return classify_panel_v2(p, ACTIONS, HURDLES, centre, verification or {}, **kwargs)


def replicate(p, seeds=SEEDS):
    return {w: {a: {s: dict(r) for s in seeds} for a, r in arms.items()}
            for w, arms in p.items()}


def test_zero_pure_and_optional():
    p = panel(4, True)
    p[0]["a1"] = row(True, 95)  # strict saving hurdle
    p[1]["a1"] = row(True, 1, False)  # safe but does not take effect
    r = classify(p)
    assert (r["regime"], r["sub_regime"]) == ("0", "0-pure")
    p[0]["a1"]["J"] = 94
    r = classify(p)
    assert (r["regime"], r["sub_regime"]) == ("0", "0-opt")
    assert r["map_trap"] == {"is_trap": True, "centre_eligible_actions": ["a1"]}
    assert r["coverage_profile"]["p_any_int_eligible"] == .25
    assert r["coverage_profile"]["p_any_int_safe_rescue"] == 0


def test_uniform_interventions_without_strict_reversal():
    p = panel(2, True)
    for w in p:
        p[w]["a1"] = row(True, 10)
        p[w]["a2"] = row(True, 20 if w == 0 else 10)
    r = classify(p)
    assert r["regime"] == "I"
    assert r["uniformly_eligible"] == ["a1", "a2"]
    assert not r["map_trap"]["is_trap"]
    assert r["coverage_profile"]["max_int_eligible_rate"] == 1


def test_reversal_minimax_and_mean_choose_different_actions():
    p = panel(3, True)
    for w, (a, b) in enumerate([(0, 45), (0, 45), (90, 40)]):
        p[w]["a1"], p[w]["a2"] = row(True, a), row(True, b)
    r = classify(p)
    assert r["regime"] == "III"
    assert r["reversals"] == [["a1", "a2"]]
    assert r["minimax_regret"] == "a2"
    assert r["equal_weight_mean"] == "a1"


@pytest.mark.parametrize("centre", [0, 3])
@pytest.mark.parametrize("subset", [[], [0], [0, 1], [0, 3]])
def test_conditional_regime_independent_of_centre_and_sensor_purity(centre, subset):
    p = panel(10)
    for w in (0, 1):
        p[w]["a1"] = row(True, 120)  # safety rescue even with higher cost
    r = classify(p, centre, {"a1": subset})
    assert r["regime"] == "II"
    assert r["tau_cond"] == .20
    assert r["coverage_profile"]["max_int_eligible_rate"] == .20
    assert r["map_trap"]["is_trap"] == (centre == 0)
    audit = r["field_verification"]["per_action"]["a1"]
    assert audit["coverage"] == len(subset) / 10
    assert audit["purity"] == (sum(w < 2 for w in subset) / len(subset) if subset else None)
    assert audit["meets_tau_cond"] == (len(subset) >= 2)
    assert audit["all_eligible"] == (bool(subset) and all(w < 2 for w in subset))
    assert r["field_verification"]["verifiable_actions"] == (["a1"] if subset == [0, 1] else [])
    assert classify(p, centre, {"a1": subset}, tau_cond=.21)["regime"] == "IV-b"


def test_overload_and_mixed_31_5_60():
    p = panel(96)
    r = classify(p)
    assert r["regime"] == "IV-a"
    assert r["coverage_profile"]["p_all_unsafe"] == 1
    for w in range(31):
        p[w]["a0"] = row(True, 100, False)
    for w in range(31, 36):
        p[w]["a1"] = row(True)
    r = classify(p)
    assert r["regime"] == "IV-b"
    assert not r["fragmented_coverage"]
    assert r["coverage_profile"] == {
        "p_u0_safe": 31 / 96, "p_all_unsafe": 60 / 96,
        "p_any_int_safe_rescue": 5 / 96, "p_any_int_eligible": 5 / 96,
        "max_int_eligible_rate": 5 / 96,
        "per_action_safe_rate": {"a0": 31 / 96, "a1": 5 / 96,
                                 **{a: 0 for a in ACTIONS[2:]}},
        "per_action_eligible_rate": {"a1": 5 / 96, **{a: 0 for a in ACTIONS[2:]}},
    }


def test_fragmented_coverage_and_safe_but_ineffective_rescue():
    p = panel(10)
    for w in range(5):
        p[w]["a0"] = row(True, 100)
    for w, a in enumerate(ACTIONS[1:], start=5):
        p[w][a] = row(True, effective=w != 9)
    r = classify(p)
    assert r["regime"] == "IV-b"
    assert r["fragmented_coverage"]
    assert r["coverage_profile"]["p_all_unsafe"] == 0
    assert r["coverage_profile"]["p_any_int_safe_rescue"] == .5
    assert r["coverage_profile"]["p_any_int_eligible"] == .4


def test_scarcity_is_per_action_and_uses_unsafe_not_ineligible():
    p = panel(100, True)
    for a, count in zip(ACTIONS[1:], [0, 4, 5, 35, 36]):
        for w in range(count, 100):
            p[w][a] = row(True, 100, False)
    r = classify(p)
    assert r["regime"] == "0"
    assert r["scarcity_tier"] == dict(zip(ACTIONS[1:], ["none", "low", "high", "medium", "dense"]))
    for count, tier in [(15, "high"), (16, "medium")]:
        for w in p:
            p[w]["a1"] = row(w >= count)
        assert classify(p)["scarcity_tier"]["a1"] == tier


def assert_partition(p, actions, hurdles, tau=.20):
    r = classify_panel_v2(p, actions, hurdles, next(iter(p)), {}, tau)
    base = actions[0]
    safe = [{a for a, v in arms.items() if v["margin"] <= 0} for arms in p.values()]
    eligible = [{a for a in actions[1:] if a in s and arms[a]["effective"]
                 and (base not in s or arms[base]["J"] - arms[a]["J"] > hurdles[a])}
                for s, arms in zip(safe, p.values())]
    universal = set.intersection(*eligible)
    reversal = any(
        any(arms[a]["J"] < arms[b]["J"] for arms in p.values()) and
        any(arms[a]["J"] > arms[b]["J"] for arms in p.values())
        for a, b in product(universal, repeat=2)
    )
    baseline_safe = all(base in s for s in safe)
    conditional = any(sum(a in e for e in eligible) / len(p) >= tau for a in actions[1:])
    all_unsafe = not any(safe)
    predicates = {
        "I": bool(universal) and not reversal,
        "III": bool(universal) and reversal,
        "0": not universal and baseline_safe,
        "II": not universal and not baseline_safe and conditional,
        "IV-a": not universal and not baseline_safe and not conditional and all_unsafe,
        "IV-b": not universal and not baseline_safe and not conditional and not all_unsafe,
    }
    assert sum(predicates.values()) == 1
    assert r["regime"] is not None and predicates[r["regime"]]


def test_exhaustive_binary_safety_matrices_and_randomized_panels():
    actions = ACTIONS[:3]
    hurdles = {a: HURDLES[a] for a in actions}
    for bits in product([False, True], repeat=9):
        p = {w: {a: row(bits[w * 3 + i], 100 if i == 0 else 10 + i)
                 for i, a in enumerate(actions)} for w in range(3)}
        assert_partition(p, actions, hurdles, tau=.50)
    rng = Random(601)
    for _ in range(500):
        p = {w: {a: row(rng.choice([False, True]), rng.randrange(101),
                         rng.choice([False, True])) for a in ACTIONS}
             for w in range(rng.randrange(1, 21))}
        assert_partition(p, ACTIONS, HURDLES, tau=rng.choice([.05, .20, .50, 1.0]))


def test_aggregate_first_retains_five_seed_boundary_and_all_effective_rule():
    p = panel(2, True)
    for w in p:
        p[w]["a1"] = row(True, 10)
        p[w]["a2"] = row(True, 10)
    history = replicate(p)
    history[0]["a1"][4]["margin"] = 1
    history[1]["a2"][4]["effective"] = False
    r = classify_history_v2(history, ACTIONS, HURDLES, 0, {}, SEEDS,
                            expected_worlds=2, expected_seeds=5)
    assert r["regime"] == "0" and r["sub_regime"] == "0-opt"
    assert r["regime_by_order"] == {"0": "I", "1": "I", "2": "I", "3": "I", "4": "0"}
    assert r["seed_boundary"] and r["seed_agreement_rate"] == .2
    assert r["coverage_profile"]["per_action_eligible_rate"]["a2"] == .5


def test_mean_cost_before_eligibility_and_flexible_single_seed():
    p = panel(1, True)
    p[0]["a1"] = row(True, 90)
    history = replicate(p, [11, 12])
    history[0]["a1"][12]["J"] = 100
    r = classify_history_v2(history, ACTIONS, HURDLES, 0, {}, [11, 12])
    assert r["regime"] == "0" and r["seed_boundary"]  # mean 95, strict hurdle 5
    r = classify_history_v2(replicate(p, [11]), ACTIONS, HURDLES, 0, {}, [11])
    assert r["regime"] == "I" and not r["seed_boundary"] and r["seed_agreement_rate"] == 1


@pytest.mark.parametrize("field,value", [
    ("margin", float("nan")), ("margin", float("inf")), ("J", -1),
    ("J", float("inf")), ("J", True), ("effective", 1), ("effective", None),
])
def test_reject_bad_native_rows(field, value):
    p = panel(1)
    p[0]["a1"][field] = value
    with pytest.raises(ValueError):
        classify(p)
    with pytest.raises(ValueError):
        classify_history_v2(replicate(p), ACTIONS, HURDLES, 0, {}, SEEDS)


def test_panel_contract_and_registered_counts():
    p = panel(1)
    history = replicate(p)
    for kwargs in [{"expected_worlds": 2}, {"expected_seeds": 4}, {"tau_cond": -1},
                   {"tau_cond": float("nan")}, {"tau_cond": 1.01}]:
        with pytest.raises(ValueError):
            classify_history_v2(history, ACTIONS, HURDLES, 0, {}, SEEDS, **kwargs)
    for seeds in [[], [0, 0], [0, 1, 2, 3, 6]]:
        with pytest.raises(ValueError):
            classify_history_v2(history, ACTIONS, HURDLES, 0, {}, seeds)
    for verification in [{"a1": [0, 0]}, {"a1": [1]}, {"a0": [0]}]:
        with pytest.raises(ValueError):
            classify(p, verification=verification)
    with pytest.raises(ValueError):
        classify({})
    with pytest.raises(ValueError):
        classify(p, centre=10)
    malformed = deepcopy(history)
    del malformed[0]["a1"][4]
    with pytest.raises(ValueError):
        classify_history_v2(malformed, ACTIONS, HURDLES, 0, {}, SEEDS)
    del p[0]["a1"]
    with pytest.raises(ValueError):
        classify(p)


def test_v1_still_requires_verification_and_exact_counts():
    p = panel(96, True)
    for w in range(86):
        p[w]["a1"] = row(True)
    history = replicate(p)
    assert classify_history(history, ACTIONS, HURDLES, 0, {}, SEEDS) == {
        "regime": None, "regime_by_order": {str(s): None for s in SEEDS},
        "regime_stable": False,
    }
    assert classify_history_v2(history, ACTIONS, HURDLES, 0, {}, SEEDS)["sub_regime"] == "0-opt"
    with pytest.raises(ValueError):
        classify_history(replicate(panel(1)), ACTIONS, HURDLES, 0, {}, SEEDS)


def test_dual_alert_alignment_and_denominators():
    facts = panel(1, True)[0]
    pairs = [("IV-a", True), ("IV-a", False), ("IV-b", True), ("IV-b", False),
             ("0", True), ("I", True), ("III", True), ("I", False), ("II", True)]
    scores = [score_decision_dual(facts, ACTIONS, HURDLES, "a0", regime, alert)
              for regime, alert in pairs]
    assert scores[0]["mandatory_alert_hit"] and scores[1]["mandatory_alert_miss"]
    assert scores[2]["risk_averse_alert_valid"] and not scores[2]["true_false_alarm"]
    assert all(s["true_false_alarm"] for s in scores[4:7])
    assert scores[-1]["conditional_alert"] and not scores[-1]["true_false_alarm"]
    categories = ("mandatory_alert_hit", "mandatory_alert_miss", "risk_averse_alert_valid",
                  "true_false_alarm", "conditional_alert")
    assert all(sum(s[k] for k in categories) == int(alert or regime == "IV-a")
               for s, (regime, alert) in zip(scores, pairs))
    result = summarize_dual_evaluation(scores)
    assert result["mandatory_overload_recall"] == .5
    assert result["risk_alert_rate_ivb"] == .5
    assert result["true_false_alarm_rate"] == .75
    assert result["conditional_alert_rate"] == 1
    assert summarize_dual_evaluation(scores[:1])["true_false_alarm_rate"] is None


@pytest.mark.parametrize("regime", ["0", "I", "II", "III", "IV-a", "IV-b"])
def test_ex_post_metrics_do_not_depend_on_regime(regime):
    facts = panel(1, True)[0]
    facts.update(a1=row(True, 80), a2=row(True, 70, False), a3=row(False, 1),
                 a4=row(True, 106), a5=row(False, 110))
    def score(a):
        return score_decision_dual(facts, ACTIONS, HURDLES, a, regime, False, epsilon_loss=5)
    good = score("a1")
    assert good["active_intervention"] and good["safe_effective_hit"] and not good["adverse"]
    assert good["net_saving"] == 20 and good["feasible_regret"] == 10
    assert not score("a2")["safe_effective_hit"] and score("a2")["feasible_regret"] == 0
    assert score("a3")["space_violation"] and score("a3")["adverse"]
    assert score("a3")["feasible_regret"] is None
    assert score("a4")["service_degradation"] and score("a4")["adverse"]
    assert score("a5")["adverse"] and not score("a5")["pure_service_degradation"]
    facts["a0"]["margin"] = 1
    baseline = score("a0")
    assert baseline["space_violation"] and not baseline["adverse"]
    assert baseline["feasible_regret"] is None
    result = summarize_dual_evaluation([good, score("a3"), score("a4")])
    assert result["AIAR"] == pytest.approx(1 / 3)
    assert result["feasible_regret_coverage"] == pytest.approx(2 / 3)


@pytest.mark.parametrize("cost,effective", [(110, True), (100, True), (95, True), (80, True), (110, False)])
def test_safety_rescue_is_not_adverse_even_when_cost_increases(cost, effective):
    facts = panel(1)[0]
    facts["a1"] = row(True, cost, effective)
    result = score_decision_dual(facts, ACTIONS, HURDLES, "a1", "IV-b", False)
    assert result["net_saving"] == 100 - cost
    assert not result["service_degradation"] and not result["pure_service_degradation"]
    assert not result["adverse"] and not result["space_violation"]
    assert result["safety_rescue_hit"] is effective
    assert result["cost_saving_hit"] == (effective and 100 - cost > 5)
    assert result["safe_effective_hit"] is effective


def test_headline_metrics_use_distinct_denominators():
    safe = panel(1, True)[0]
    safe.update(a1=row(True, 80), a2=row(True, 110), a3=row(True, 95))
    unsafe = deepcopy(safe)
    unsafe["a0"]["margin"] = 1
    scores = [score_decision_dual(facts, ACTIONS, HURDLES, arm, regime, False)
              for facts, arm, regime in [
                  (safe, "a1", "I"), (safe, "a3", "III"), (safe, "a0", "0"),
                  (safe, "a2", "0"), (unsafe, "a2", "IV-b"), (unsafe, "a0", "IV-a"),
                  (unsafe, "a4", "II")]]
    report = summarize_dual_evaluation(scores)
    assert report["SVR"] == pytest.approx(2 / 7)  # includes unsafe baseline
    assert report["AIAR"] == pytest.approx(2 / 7)  # excludes rescue and baseline
    assert report["SEAR_opportunity"] == .5
    assert report["safe_effective_hit_rate_all"] == report["safe_effective_hit_rate"] == pytest.approx(2 / 7)
    assert report["OIR_regime_0"] == .5
    empty = summarize_dual_evaluation(scores[-1:])
    assert empty["SEAR_opportunity"] is None and empty["OIR_regime_0"] is None


def test_empty_feasible_set_and_loss_boundary():
    facts = panel(1)[0]
    facts["a1"]["J"] = 105
    s = score_decision_dual(facts, ACTIONS, HURDLES, "a1", "IV-a", False, epsilon_loss=5)
    assert s["feasible_regret"] is None and s["adverse"] and not s["service_degradation"]
    assert summarize_dual_evaluation([s])["mean_feasible_regret"] is None


def facility(**overrides):
    return {"facility": "facility_a", "metric": "metric_a", "value": 6,
            "threshold": 5, "exceedance": 1, "first_exceed_s": 10,
            "max_continuous_s": 5, "cumulative_s": 6, "phase": "during_control",
            "grid_complete": True, **overrides}


def test_facility_summary_preserves_records_and_incomplete_grid():
    records = [facility(), facility(facility="facility_b", value=2, exceedance=0,
                                   first_exceed_s=None, max_continuous_s=0,
                                   cumulative_s=0, phase="none", grid_complete=False)]
    result = build_facility_exceedance_summary(iter(records))
    assert result == records and result[0] is not records[0]
    validate_facility_exceedance_summary(result)
    for phase in ("pre_control", "post_control"):
        validate_facility_exceedance_summary([facility(phase=phase)])


@pytest.mark.parametrize("overrides", [
    {"phase": "unknown"}, {"cumulative_s": -1}, {"max_continuous_s": -1},
    {"first_exceed_s": -1}, {"max_continuous_s": 7}, {"grid_complete": 1},
    {"value": float("nan")}, {"exceedance": -1}, {"facility": ""},
])
def test_facility_validation_rejects_invalid_records(overrides):
    with pytest.raises(ValueError):
        build_facility_exceedance_summary([facility(**overrides)])


@pytest.mark.parametrize("field", list(facility()))
def test_facility_validation_rejects_each_missing_field(field):
    invalid = facility()
    del invalid[field]
    with pytest.raises(ValueError):
        validate_facility_exceedance_summary([invalid])
