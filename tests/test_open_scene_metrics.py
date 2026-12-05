import pytest

from crowd_control_agent.evaluation.open_scene_metrics import (
    NativeOrder, Redline, clearance_window, combine_safety, common_regret_difference, paired_facts,
    sampled_window, score_task, service_cost, summarize, sustained,
)


def test_sustained_wes_uses_valid_episode_in_the_same_location():
    slope = Redline("slope cell 9", "people/m²", 3.0, 10)
    branch = sustained(slope, [9, 0, *([4] * 10), 3])
    assert branch.worst.location == "slope cell 9"
    assert branch.worst.extra == 1
    assert branch.worst.pct == pytest.approx(100 / 3)
    assert branch.worst.duration_s == 10
    assert branch.worst.start_s == 2
    assert sustained(slope, [9, 0, *([4] * 9)]).wes_pct == 0
    left = sustained(slope, [*([9] * 5), *([0] * 5)])
    right = sustained(Redline("next cell", "people/m²", 3, 10), [*([0] * 5), *([9] * 5)])
    assert combine_safety([left, right]).wes_pct == 0
    assert sustained(slope, [*([4] * 5), None, *([4] * 5)]).violated is None


def test_service_and_buffer_hard_redline_are_distinct():
    rule = Redline("protected boundary", "people", 90, 1)
    assert sustained(rule, [80, 90, 65]).wes_pct == 0
    assert sustained(rule, [80, 91, 65]).violated
    assert service_cost(30, 6, 5, 1) == 101
    assert service_cost(30, 6, 5, 1, tail_weight_s=0) == 41
    with pytest.raises(ValueError):
        service_cost(30, 6, 5, -1)


def _facts(baseline, alternative, fail_once=False):
    rule = Redline("A", "people", 3, 1)
    clear, violated = sustained(rule, [0]), sustained(rule, [4])
    seeds = range(1, 6)
    usual = [NativeOrder(i, f"roster-{i}", clear, baseline) for i in seeds]
    intervention = [NativeOrder(i, f"roster-{i}", violated if fail_once and i == 2 else clear, alternative)
                    for i in seeds]
    return paired_facts({"u0": usual, "u1": intervention}, seeds)


def _task(facts, chosen="u1", regime="I", **kwargs):
    args = {"physically_effective": chosen != "u0", "certified_baseline": False, "alert": False,
            "epsilon_loss": 5, "hurdles": {"u0": 0, "u1": 10}, "queries": 12,
            "first_counterexample": None, "wall_s": 0.24}
    return score_task(facts, chosen, regime, **{**args, **kwargs})


def test_any_of_five_violations_disqualifies_cheap_selected_action():
    facts = _facts(120, 20, fail_once=True)
    task = _task(facts, first_counterexample=9)
    assert facts["u1"].cost == 20
    assert task["violated_orders"] == 1
    assert task["adverse"] and task["active_spatial_failure"]
    assert task["regret"] is None
    assert not task["hit"]
    assert summarize([task])["budget"]["qfc_detected_mean"] == 9


def test_aggregate_uses_physical_effect_and_total_gain_denominator():
    positive = _facts(100, 60)
    light = _facts(0, 10)
    dormant = _task(positive, physically_effective=False)
    assert not dormant["hit"]
    light_task = _task(light, regime="0")
    assert light_task["npr_pct"] is None and light_task["regret"] == 10
    rates = summarize([_task(positive), light_task, _task(light, "u0", regime="0", certified_baseline=True)])
    assert rates["AIAR"]["pct"] == 100 / 3
    assert rates["SEAR"]["pct"] == 100
    assert rates["OIR"]["pct"] == 50
    assert rates["baseline_certified"]["pct"] == 50
    assert rates["cost"]["RDR_agg_pct"] == 30


def test_missing_replicate_or_changed_paired_roster_is_inadmissible():
    seeds = range(1, 6)
    safety = sustained(Redline("A", "people", 4, 1), [0])
    usual = [NativeOrder(i, f"roster-{i}", safety, 0) for i in seeds]
    with pytest.raises(ValueError, match="evaluation seed"):
        paired_facts({"u0": usual, "u1": usual[:-1]}, seeds)
    changed = [*usual[:-1], NativeOrder(5, "different roster", safety, 0)]
    with pytest.raises(ValueError, match="arrival roster"):
        paired_facts({"u0": usual, "u1": changed}, seeds)


def test_common_regret_preserves_shared_scorable_history_set():
    left = {"h1": {"regret": 30}, "h2": {"regret": None}, "h3": {"regret": 10}}
    right = {"h1": {"regret": 50}, "h2": {"regret": 0}, "h3": {"regret": None}}
    assert common_regret_difference(left, right) == {"registered": 3, "common": 1, "paired_difference": -20}
    with pytest.raises(ValueError, match="registered histories"):
        common_regret_difference(left, {"other": {"regret": 50}})


def test_right_edge_frame_at_cutoff_does_not_complete_post_issue_episode():
    rule = Redline("alley throat", "people/m²", 3, 10)
    observed = [(i, 4) for i in range(9, 21)]
    assert sampled_window(rule, observed, 10, 19, 1).wes_pct == 0
    assert sampled_window(rule, observed, 10, 20, 1).worst.duration_s == 10
    assert sampled_window(rule, observed[:-2], 10, 20, 1).violated is None


def test_clearance_and_counterexample_censor_at_observed_endpoints():
    assert clearance_window(100, 180, 35, 25, 240, 300, 0) == {
        "required_eval_end_s": 240, "main_window_long_enough": True, "cleared": True,
    }
    short = clearance_window(100, 180, 35, 25, 239, 300, None)
    assert short["cleared"] is None and not short["main_window_long_enough"]
    rows = [_task(_facts(20, 10), queries=4), _task(_facts(20, 10), queries=9, first_counterexample=8)]
    budget = summarize(rows)["budget"]
    assert budget["qfc_detected_mean"] == 8 and budget["qfc_censored_at_calls"] == [4]


def test_alert_uses_empty_feasible_set_even_when_baseline_receives_no_intervention():
    unsafe = sustained(Redline("A", "people", 3, 1), [4])
    seeds = range(1, 6)
    orders = [NativeOrder(i, f"roster-{i}", unsafe, 120) for i in seeds]
    overloaded = paired_facts({"u0": orders, "u1": orders}, seeds)
    alert = _task(overloaded, "u0", regime="IV", alert=True)
    miss = _task(overloaded, "u0", regime="IV")
    false_alert = _task(_facts(120, 20), "u0", regime="I", alert=True)
    assert alert["regret"] is None and alert["empty_feasible"] is True
    assert summarize([alert, miss, false_alert])["alert"] == {"f1": .5, "tp": 1, "fp": 1, "fn": 1, "unknown": 0}
    assert summarize([alert])["CHR"]["pct"] is None


@pytest.mark.parametrize("weight", [0, 30, 60, 120])
def test_terminal_weight_increments_only_residual_people(weight):
    assert service_cost(30, 6, 5, 0, tail_weight_s=weight) == 41
    assert service_cost(30, 6, 5, 2, tail_weight_s=weight) == 41 + 2 * weight
