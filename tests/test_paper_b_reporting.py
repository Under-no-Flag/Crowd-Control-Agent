"""Paper B freeze integrity and calibration-only reporting checks."""

import json
from hashlib import sha256
from pathlib import Path

import pytest

from crowd_control_agent.analysis.v4_cal_radius import (
    compute_scene_cal_radius,
    summarize_rates,
)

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
