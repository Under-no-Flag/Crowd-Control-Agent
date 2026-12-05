import pytest

from crowd_control_agent.observations.urban_compatibility import compatible_pool
from crowd_control_agent.evaluation.urban_compatibility_diagnosis import case_diagnosis


def fixture():
    return {
        "feature_bounds": {name: [0, 10] for name in ("stock", "dwell", "pulse", "share")},
        "constraint_matrix": [[1, 0, 1, 0]], "constraint_upper": [11],
        "observables": [{"channel": name, "observed_at": 10} for name in ("south", "north")],
        "offset": [0, 0], "response": [[1, 0, 0, 0], [0, 0, 1, 0]],
        "covariance": {"observation": [[.5, 0], [0, .5]], "discrepancy": [[.5, 0], [0, .5]],
                       "simulation": [[0, 0], [0, 0]]},
    }


def test_diagnosis_distinguishes_physical_domain_residual_and_empty_pool():
    op = fixture()
    rows = [{"channel": "south", "observed_at": 10, "available_at": 12, "value": 4}]
    state = dict.fromkeys(op["feature_bounds"], 0)
    pool = compatible_pool(rows, 12, op, seed=17)
    def check(point):
        return case_diagnosis(rows, 12, op, point, pool, 1.5)

    assert check(state)["reason"] == "reference_residual_above_radius"
    assert check({**state, "stock": 4})["reference_covered"]
    assert check({**state, "stock": 4, "pulse": 8})["reason"] == "reference_outside_physical_domain"
    rows[0]["value"] = 50
    pool = compatible_pool(rows, 12, op, seed=17)
    assert check(state)["reason"] == "certified_minimum_above_cap"
    pool["lower_bound_squared"] = 0
    assert check(state)["reason"] == "unresolved_at_cap"
    rows = []
    pool = compatible_pool(rows, 12, op, seed=17)
    assert check(state)["reason"] == "no_released_observation"


def test_project_frozen_physical_domain_with_camera_mask():
    at_issue = [{"channel": "south", "observed_at": 10, "available_at": 12, "value": 5}]
    late = [{"channel": "north", "observed_at": 10, "available_at": 14, "value": 1000}]
    result = compatible_pool(at_issue, 12, fixture(), seed=17)
    assert result == compatible_pool(at_issue + late, 12, fixture(), seed=17)
    assert result["lambda_star"] == 1 and result["visible_dimension"] == 1
    assert len(result["worlds"]) == 96 and result["sample_shortfall"] == 0
    assert all(w["state"]["stock"] + w["state"]["pulse"] <= 11 + 1e-7 for w in result["worlds"])
    assert max(w["distance"] for w in result["worlds"]) <= result["radius"] + 1e-7


def test_minimum_relaxation_uses_physical_constraints_and_rejects_impossible_counts():
    rows = [{"channel": k, "observed_at": 10, "available_at": 12, "value": 9.5} for k in ("south", "north")]
    result = compatible_pool(rows, 12, fixture(), seed=19)
    assert result["minimum_squared"] == pytest.approx(32)
    assert result["lower_bound_squared"] == pytest.approx(32)
    assert result["status"] == "severe_mismatch" and result["worlds"] == []
