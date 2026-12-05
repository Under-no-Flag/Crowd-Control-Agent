from copy import deepcopy

import pytest

from crowd_control_agent.evaluation.urban_oracle import classify_history


ACTIONS = ("u0", "u1a", "u1b", "u2", "u3", "u4")
HURDLES = {action: 5 if action != "u0" else 0 for action in ACTIONS}
SEEDS = (991, 992, 993, 994, 995)


def cell(margin, cost, effective=True):
    return {s: {"margin": margin, "J": cost, "effective": effective} for s in SEEDS}


def test_rare_counterexamples_require_independently_verifiable_subset():
    worlds = {
        w: {**{action: cell(1, 30) for action in ACTIONS}, "u0": cell(-1, 30, False),
            "u1a": cell(1 if w >= 86 else -1, 10)} for w in range(96)
    }
    mapped = classify_history(worlds, ACTIONS, HURDLES, 0, {"u1a": list(range(48))}, SEEDS)
    assert mapped["regime"] == "II" and mapped["regime_stable"]
    assert mapped["verified_actions"]["u1a"]["scarcity"] == "high"
    assert classify_history(worlds, ACTIONS, HURDLES, 0, {}, SEEDS)["regime"] is None


def test_missing_oracle_order_and_unstable_native_seed_are_visible():
    worlds = {w: {**{action: cell(-1, 40) for action in ACTIONS}, "u0": cell(-1, 30, False)} for w in range(96)}
    worlds[0]["u0"][SEEDS[-1]]["margin"] = 1
    result = classify_history(worlds, ACTIONS, HURDLES, 0, {}, SEEDS)
    assert result["regime_by_order"][str(SEEDS[0])] == "0"
    assert not result["regime_stable"]
    absent = deepcopy(worlds)
    absent[0]["u0"].pop(SEEDS[-1])
    with pytest.raises(ValueError, match="Invalid native orders"):
        classify_history(absent, ACTIONS, HURDLES, 0, {}, SEEDS)
