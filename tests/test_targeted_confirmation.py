from itertools import product

from crowd_control_agent.methods.assessment.targeted_confirmation import confirm_panel


def test_targeted_audit_spends_eight_calls_over_two_high_risk_worlds():
    worlds = list(range(96))
    actions = ("u0", "u1")
    panel = {w: {"u0": {"spatial_upper": .1, "delta_lower": 0, "delta_upper": 0},
                 "u1": {"spatial_upper": -.2 + w / 1000, "delta_lower": -12, "delta_upper": -8}}
             for w in worlds}
    calls = []

    def query(w, action, seed):
        calls.append((w, action, seed))
        return {"spatial": 1 if action == "u0" else -.2, "J": 10 if action == "u0" else 0, "effective": True}

    result = confirm_panel(panel, actions, {"u0": 0, "u1": 5}, query, (810, 811), cap=8, calibrated=True)
    assert result["action"] == "u1" and result["used"] == 8
    assert set(calls) == set(product((94, 95), actions, (810, 811)))


def test_rejected_alternatives_allow_independent_safe_baseline_audit():
    panel = {w: {"u0": {"spatial_upper": -.3, "delta_lower": 0, "delta_upper": 0},
                 "u1": {"spatial_upper": .3, "delta_lower": -1, "delta_upper": 5}} for w in range(4)}

    def query(w, action, seed):
        assert action == "u0"
        return {"spatial": -.2, "J": 10}

    result = confirm_panel(panel, ("u0", "u1"), {"u0": 0, "u1": 2}, query, (810, 811), cap=8, calibrated=True)
    assert result["status"] == "baseline_safe_optimal" and result["used"] == 4
    panel[0]["u0"]["spatial_upper"] = 1
    result = confirm_panel(panel, ("u0", "u1"), {"u0": 0, "u1": 2}, query, (810, 811), cap=8, calibrated=True)
    assert result["status"] == "unresolved" and result["action"] is None


def test_overload_needs_lower_bound_for_all_actions_and_independent_confirmation():
    actions = ("u0", "u1")
    panel = {w: {a: {"spatial_upper": 1, "spatial_lower": .1 + w / 20 + (a == "u0") / 10,
                     "delta_lower": 0, "delta_upper": 9} for a in actions} for w in range(4)}

    def query(w, action, seed):
        return {"spatial": .3, "J": 20}

    args = (panel, actions, {"u0": 0, "u1": 2}, query, (810, 811))
    assert confirm_panel(*args, cap=8, calibrated=True)["status"] == "overload_confirmed"
    assert confirm_panel(*args, cap=8, calibrated=False)["action"] is None
    panel[3]["u1"].pop("spatial_lower")
    assert confirm_panel(*args, cap=8, calibrated=True)["action"] is None
