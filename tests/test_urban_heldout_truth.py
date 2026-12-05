from copy import deepcopy

from crowd_control_agent.evaluation.urban_heldout_truth import _task
from crowd_control_agent.experiments.urban_gate2_reversal import forecast_support
from crowd_control_agent.experiments.urban_heldout_truth import draw_hidden_state


def test_truth_draw_respects_forecast_and_ignores_desired_regime():
    history = {"id": "holdout", "history_seed": 924, "evaluation_seeds": [1, 2, 3, 4, 5],
               "target_regime": "II",
               "demand": {"future_forecast": {"station_pulse_people": {"range": [21, 22]},
                           "station_share_to_north_west": {"range": [.61, .625]},
                           "south_lateral_people_min": {"Q1": {"point": 10, "range": [8, 11]},
                                                        "Q2": {"point": 20, "range": [18, 22]}}}}}
    bounds = {"north_blind_stock_people": [12, 180], "north_residual_dwell_s": [15, 150],
              "station_pulse_people": [20, 160], "station_share_to_north_west": [.3, .85],
              "south_horizontal_rate_multiplier": [.65, 1.45]}
    first = draw_hidden_state(history, bounds, "frozen")
    assert draw_hidden_state({**history, "target_regime": "IV"}, bounds, "frozen") == first
    actual = first["state"]
    assert actual["station_pulse_people"] == 21
    assert actual["station_share_to_north_west"] == 13 / 21
    assert not forecast_support(actual, history)


def test_one_independent_violation_disqualifies_a_cheap_action():
    event = {"location": "west", "unit": "people/min", "extra": 1, "pct": .7, "start_s": 244, "duration_s": 2}
    baseline = {"safety": {"complete": True, "worst": None}, "J_person_s": 600, "physical_effect": False,
                "initial_residents_unplaced_at_issue": 0}
    candidate = {**baseline, "physical_effect": True}
    groups = [{"history": "h", "seed": i, "roster_sha256": "roster", "public_prefix_sha256": f"public-{i}",
               "paired_preissue": True,
               "actions": {"u0": deepcopy(baseline), "u1a": {**deepcopy(candidate), "J_person_s": 100 * i}}}
              for i in range(1, 6)]
    groups[2]["actions"]["u1a"]["safety"] = {"complete": False, "worst": event}
    summary = _task(groups, ["u0", "u1a"])
    fact = summary["five_seed_results"]["u1a"]
    assert fact["space_safe"] is False and fact["violated_orders"] == 1 and fact["cost"] == 300
    assert summary["best_feasible_action"] == "u0"
    assert summary["quality"]["point_truth_admissible"]


def test_invalid_initialization_masks_reference_results_but_keeps_diagnostics():
    baseline = {"safety": {"complete": True, "worst": None}, "J_person_s": 10, "physical_effect": False,
                "initial_residents_unplaced_at_issue": 0}
    groups = [{"history": "fixture", "seed": i, "roster_sha256": "roster", "paired_preissue": True,
               "public_prefix_sha256": f"prefix-{i}", "actions": {"u0": deepcopy(baseline),
                   "u1a": {**deepcopy(baseline), "J_person_s": 1, "physical_effect": True}}}
              for i in range(5)]
    groups[2]["actions"]["u1a"]["initial_residents_unplaced_at_issue"] = 1
    result = _task(groups, ["u0", "u1a"])
    assert result["quality"]["reasons"] == ["initialization_unplaced"]
    assert not result["quality"]["point_truth_admissible"] and not result["quality"]["full_pool_label_eligible"]
    assert result["best_feasible_action"] is None and result["safe_actions"] == []
    assert set(result["unknown_actions"]) == {"u0", "u1a"}
    assert all(row["space_safe"] is None and row["cost"] is None for row in result["five_seed_results"].values())
    assert result["diagnostic_five_seed_results"]["u1a"]["cost"] == 1


def test_missing_initialization_or_service_cost_cannot_yield_a_best_action():
    branch = {"safety": {"complete": True, "worst": None}, "J_person_s": 10, "physical_effect": False,
              "initial_residents_unplaced_at_issue": 0}
    groups = [{"history": "fixture", "seed": i, "roster_sha256": "roster", "paired_preissue": True,
               "public_prefix_sha256": f"prefix-{i}", "actions": {"u0": deepcopy(branch), "u1a": deepcopy(branch)}}
              for i in range(5)]
    groups[0]["actions"]["u0"]["initial_residents_unplaced_at_issue"] = None
    groups[-1]["actions"]["u1a"]["J_person_s"] = None
    result = _task(groups, ["u0", "u1a"])
    assert result["quality"]["reasons"] == ["incomplete_cost", "initialization_unverified"]
    assert result["best_feasible_action"] is None


def test_missing_safety_only_is_unknown_not_a_valid_reference():
    branch = {"safety": {"complete": True, "worst": None}, "J_person_s": 10, "physical_effect": False,
              "initial_residents_unplaced_at_issue": 0}
    groups = [{"history": "fixture", "seed": i, "roster_sha256": "roster", "paired_preissue": True,
               "public_prefix_sha256": f"prefix-{i}", "actions": {"u0": deepcopy(branch), "u1a": deepcopy(branch)}}
              for i in range(5)]
    groups[0]["actions"]["u0"].pop("safety")
    result = _task(groups, ["u0", "u1a"])
    assert result["quality"]["reasons"] == ["incomplete_safety"]
    assert result["quality"]["initialization_complete"]
    assert result["best_feasible_action"] is None and result["safe_actions"] == []
