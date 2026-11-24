import sys
from pathlib import Path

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
