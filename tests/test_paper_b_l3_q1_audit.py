import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from audit_paper_b_l3_q1 import A, BAND, LIMIT, bounds, diagnostics, paired_changes


def study_pair(peak):
    # A background difference shifts all absolute costs in the second world.
    costs = {"first": [1000, 500, 1000+BAND], "second": [6000, 6001+BAND, 6000+BAND]}
    return {w: {a: dict(total_J=c, peaks=[peak, peak]) for a,c in zip(A, values, strict=True)}
            for w,values in costs.items()}


def test_q1_service_and_space_boundaries():
    matrix = study_pair(LIMIT)
    worlds = list(matrix)
    assert bounds(matrix, worlds, A[1]) == (-500, 5001+BAND, 1+BAND)
    assert bounds(matrix, worlds, A[2]) == (BAND, 5000+BAND, BAND)
    result = diagnostics({"h": matrix}, worlds)
    assert result["nondefault_cells"] == result["unmatched_strictly_wider"] == 2
    assert result["point_service_false_accept"] == result["point_joint_false_accept"] == 1
    assert result["unmatched_service_false_reject"] == result["unmatched_joint_false_reject"] == 1


def test_common_spatial_failure_does_not_count_as_a_q1_decision_effect():
    matrix = study_pair(LIMIT+1)
    result = diagnostics({"h": matrix}, list(matrix))
    assert result["point_service_false_accept"] == result["unmatched_service_false_reject"] == 1
    assert result["point_joint_false_accept"] == result["unmatched_joint_false_reject"] == 0
    assert result["all_worlds_all_spatially_exceed"] == 1


def test_paired_peak_contrasts_distinguish_new_and_preexisting_exceedances():
    matrix = study_pair(LIMIT)
    matrix["first"][A[1]]["peaks"] = [LIMIT-2, LIMIT+1]
    matrix["second"][A[0]]["peaks"] = [LIMIT+2, LIMIT-1]
    matrix["second"][A[1]]["peaks"] = [LIMIT+1, LIMIT]
    result = paired_changes({"h": matrix})
    assert result["comparisons"] == 4
    assert (result["peak_lower"], result["peak_equal"], result["peak_higher"]) == (2, 1, 1)
    assert (result["newly_over"], result["back_within"]) == (1, 1)
    assert result["peak_delta_people"] == [-2, 1]
    assert result["service_loss_beyond_band"] == 1


def test_revised_limit_changes_joint_q1_but_preserves_service_bounds():
    revised = 4 * LIMIT
    matrix = study_pair(revised)
    cells = {"h": matrix}
    old = diagnostics(cells, list(matrix))
    new = diagnostics(cells, list(matrix), limit=revised)
    assert (old["point_joint_false_accept"], old["unmatched_joint_false_reject"]) == (0, 0)
    assert (new["point_joint_false_accept"], new["unmatched_joint_false_reject"]) == (1, 1)
    assert old["unmatched_excess_mean"] == new["unmatched_excess_mean"]
    matrix["second"][A[2]]["peaks"][1] += 1
    assert diagnostics(cells, list(matrix), limit=revised)["unmatched_joint_false_reject"] == 0
    assert paired_changes(cells, limit=revised)["newly_over"] == 1


def test_spatial_retest_scores_the_incumbent_after_abstention():
    from run_paper_b_l3_order_bank import ROOT, paths

    protocol, _, _, _ = paths()
    if not (ROOT / protocol["work_panel"] / "registration.json").is_file():
        pytest.skip("The native L3 scorer requires the local work-panel registration")
    from evaluate_paper_b_l3_full import W
    from score_paper_b_l3_spatial_retest import panel_score

    matrix = dict(zip(W, study_pair(100).values(), strict=True))
    matrix[W[1]][A[0]]["peaks"] = [101, 99]
    decision = dict(action=None, menu=[], status="no_common")
    policies = dict(q1=[], decisions=[dict(history="h", method="residual", budget="limited",
                                           decision=decision, calls=dict(total=0))])
    result = panel_score({"h": matrix}, policies, 100, {"joint": W})
    summary = result["summary"]["limited/residual"]
    assert (summary["issued"], summary["new_den"], summary["density_exceed"], summary["worlds"]) == (0, 0, 1, 2)
    assert result["default_pass"] == 1
