import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_paper_b_residual_l3 import ROLES, assess_applicability


def resources():
    scene = "a" * 64
    shared = dict(scene_sha256=scene, source_sha256="b"*64, available_at_s=220)
    return dict(registered_regions=dict(shared, approved_mapping=True, areas_m2={"R": 40}),
                queue_limits=dict(shared, max_people={"R": 20}, basis="synthetic fixture protocol"),
                independent_queue_model=dict(shared, implementation_sha256="c"*64, configuration_sha256="d"*64,
                                             predicted_before_micro=True, region_ids=["R"]),
                within_cell_repeats=dict(shared, minimum_repeats=3, paired_with_default=True,
                                         training_inventory_sha256="e"*64))


def test_unbound_local_areas_cannot_certify_safety():
    result = assess_applicability("a"*64, 221, {})
    assert result["decision"] == "abstain" and result["action"] is None
    assert set(result["missing_or_invalid"]) == set(ROLES)
    evidence = resources()
    evidence["registered_regions"]["approved_mapping"] = False
    assert assess_applicability("a"*64, 221, evidence)["decision"] == "abstain"


@pytest.mark.parametrize(("role","replacement","reason"), [
    ("queue_limits", {"scene_sha256": "f"*64, "max_people": {"R": 180}}, "different_scene"),
    ("queue_limits", {"max_people": {"unrelated_area": 20}}, "unmatched_region_or_basis"),
    ("queue_limits", {"available_at_s": 222}, "not_available_at_issue"),
    ("independent_queue_model", {"predicted_before_micro": False}, "unverified_model_or_region"),
    ("within_cell_repeats", {"minimum_repeats": 1}, "no_paired_within_cell_noise_estimate"),
])
def test_scene_provenance_causality_and_repeats(role, replacement, reason):
    evidence = resources()
    evidence[role].update(replacement)
    result = assess_applicability("a"*64, 221, evidence)
    assert result["decision"] == "abstain" and result["missing_or_invalid"][role] == reason


def test_valid_evidence_only_routes_to_native_confirmation():
    result = assess_applicability("a"*64, 221, resources())
    assert result["decision"] == "ready_for_native_validation"
    assert result["action"] is None and not result["missing_or_invalid"]
