import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from paper_b_physical_queue import constant_rate_interval, overflow_lower_bound, predict_queue


def receiver(**changes):
    # One row with a one-step approach and a one-step exit at 16 m/s gives an
    # exactly checkable queue clock. The real geometry and speed are tested below.
    cfg = json.loads((ROOT / "config/paper_b_service_receiver_native.json").read_text(encoding="utf8"))
    cfg.pop("queue_feedback_measure")
    cfg.pop("transferable_slots_per_s")
    cfg.update(grid_rows=1, grid_columns=6600, grid_spacing_m=2, cutoff_s=2, evaluation_s=4,
               internal_request_window_s=2, external_arrival_window_s=0, receiver_strip_depth_m=15,
               world_requests_per_s={"twin": [3, 1]}, admission_capacity_per_s={"baseline": [1, 1]},
               queue_limit_per_direction_people=5)
    cfg.update(changes)
    return cfg


def test_queue_peak_cost_and_cutoff_convention():
    cfg = receiver()
    forecast = predict_queue(cfg, "twin", "baseline", free_speed_m_s=16, return_frames=True)
    assert [f["queues"] for f in forecast["frames"]] == [[0,0], [3,1], [5,1], [4,0], [3,0]]
    assert forecast["peaks"] == [5, 1]
    assert forecast["g"] == [0, -4]
    assert forecast["J"] == 17
    assert forecast["pending"] == 3


def test_warmup_arrival_order_and_mass_balance_with_external_spawns():
    cfg = receiver(history_rates_per_side=[2], remaining_dwell_s={"twin": 1},
                   external_arrival_window_s=1, external_people_per_direction_per_s=1,
                   internal_request_window_s=1, admission_capacity_per_s={"baseline": [0, 0]})
    forecast = predict_queue(cfg, "twin", "baseline", free_speed_m_s=16, return_frames=True)
    history, first, second, *tail = forecast["frames"]
    assert history["second"] == 2 and history["queues"] == [2, 2]
    assert first["approaching"] == [1, 1] and first["queues"] == history["queues"]
    assert second["queues"] == [6, 4]
    assert forecast["J"] == sum(f["pending"] for f in [first, second, *tail])
    for f in forecast["frames"]:
        for side in (0, 1):
            assert f["requests"][side] == sum(f[k][side] for k in ("approaching", "queues", "walking", "completed"))


def test_known_actuation_interval_uses_baseline_between_deliveries():
    cfg = receiver(history_rates_per_side=[2], internal_request_window_s=0,
                   admission_capacity_per_s={"baseline": [1, 1], "rigid": [3, 0]},
                   extra_service_interval_by_world={"twin": 2})
    forecast = predict_queue(cfg, "twin", "rigid", free_speed_m_s=16, return_frames=True)
    assert [f["queues"] for f in forecast["frames"]] == [[2,2], [0,2], [0,1], [0,1], [0,0]]


def test_realistic_geometry_preserves_symmetry_and_seed_independence():
    cfg = json.loads((ROOT / "config/paper_b_service_receiver_native.json").read_text(encoding="utf8"))
    a = predict_queue(cfg, "prefer_a", "support_a", return_frames=True)
    b = predict_queue(dict(cfg, seed=123, postcutoff_order_seed=456), "prefer_b", "support_b")
    assert a["J"] == b["J"] and a["g"] == b["g"][::-1]
    assert a["peaks"] == b["peaks"][::-1]
    assert a["pending"] == pytest.approx(a["frames"][-1]["pending"])
    with pytest.raises(ValueError, match="open-loop"):
        predict_queue(cfg, "prefer_a", "queue_feedback")
    with pytest.raises(ValueError, match="action"):
        predict_queue(cfg, "prefer_a", "unregistered")
    with pytest.raises(ValueError, match="speed"):
        predict_queue(cfg, "prefer_a", "support_a", free_speed_m_s=float("nan"))


def test_constant_rate_duration_and_physical_applicability():
    args = dict(arrival_rate_s=70/60, initial_upper=40, queue_limit=100, downstream_max_rate_s=55/60,
                duration_s=180, continuously_supplied=True, receiving_unblocked=True, no_diversion=True)
    result = constant_rate_interval(**args)
    assert result["applicable"] and result["feasible"]
    assert result["min_rate_s"] * 60 == pytest.approx(50)
    assert result["max_rate_s"] * 60 == pytest.approx(55)
    assert result["max_duration_s_at_max_rate"] == pytest.approx(240)
    endpoint = constant_rate_interval(**dict(args, duration_s=240))
    assert endpoint["feasible"] and endpoint["min_rate_s"] == endpoint["max_rate_s"]
    assert not constant_rate_interval(**dict(args, duration_s=300))["feasible"]
    assert constant_rate_interval(**dict(args, receiving_unblocked=False))["feasible"] is None
    assert constant_rate_interval(**dict(args, initial_upper=101))["feasible"] is None
    unlimited = constant_rate_interval(**dict(args, downstream_max_rate_s=2))
    assert unlimited["max_duration_s_at_max_rate"] is None


def test_conservative_queue_lower_bound_needs_strict_witness():
    args = dict(initial_lower=10, arrivals_lower=[0,5,10], admissions_upper=[0,2,3],
                diversions_upper=[0,1,2], queue_limit=15)
    at_limit = overflow_lower_bound(**args)
    assert at_limit["lower_bounds"] == [10,12,15]
    assert not at_limit["certified_overflow"] and at_limit["first_witness_s"] is None
    exceeded = overflow_lower_bound(**dict(args, queue_limit=14))
    assert exceeded["first_witness_s"] == 2 and exceeded["certified_overflow"]
    with pytest.raises(ValueError):
        overflow_lower_bound(**dict(args, admissions_upper=[0,2,1]))
    rounded = overflow_lower_bound(initial_lower=.1, arrivals_lower=[0,.2],
                                   admissions_upper=[0,0], diversions_upper=[0,0], queue_limit=.3)
    assert not rounded["certified_overflow"]
