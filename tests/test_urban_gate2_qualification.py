from copy import deepcopy

import pytest

from crowd_control_agent.evaluation.urban_gate2_qualification import assess_panel
from crowd_control_agent.experiments.urban_frontage_panel import reschedule_future_arrivals


def test_retime_only_future_cohort_and_refresh_roster_order():
    roster = [{"route": flow, "arrival_frame": tick, "initial": initial, "roster_index": i}
              for i, (flow, tick, initial) in enumerate([("old", 1, True), ("west", 61, False),
                                                         ("west", 71, False), ("north", 90, False)])]
    job = {"issue_frame": 60, "duration_frames": 300, "fps": 5, "roster": deepcopy(roster)}
    reschedule_future_arrivals(job, {"west": {"start_after_issue_s": 6, "arrival_window_s": 20}})
    assert job["roster"][0] == roster[0]
    assert [(row["route"], row["arrival_frame"], row["roster_index"]) for row in job["roster"]] == [
        ("old", 1, 0), ("north", 90, 1), ("west", 115, 2), ("west", 165, 3)]
    with pytest.raises(ValueError, match="registered future cohort"):
        reschedule_future_arrivals(job, {"old": {"start_after_issue_s": 6, "arrival_window_s": 20}})
    tail = {"issue_frame": 60, "duration_frames": 300, "fps": 5, "roster": deepcopy(roster)}
    reschedule_future_arrivals(tail, {"west": {"from_after_issue_s": 2, "start_after_issue_s": 6, "arrival_window_s": 20}})
    assert [row["arrival_frame"] for row in tail["roster"] if row["route"] == "west"] == [61, 140]


def native_arm(safe, cost, arm, roster="roster-a", exceeds=False):
    rates = {"main_slope": 132 if arm == "u0" else 90, "western_bypass": 85 if arm == "u0" else 110}
    return {"seed": 1, "effective": True, "cost_person_s": cost, "roster_sha256": roster,
            "space_safe": safe, "unserved_at_end": 0, "B_wait_person_s": 12, "A_events": [],
            "safety": {"worst": None},
            "sections": {name: {"thresholds": {"1.0": {"exceeds": exceeds and name == "main_slope"}},
                                "peak_window": {"people_min": rate}} for name, rate in rates.items()}}


def test_current_space_safety_governs_gate2_even_when_old_pair_passed():
    old_world = {"forecast_outside_band": {}, "initial_residents_unplaced_at_issue": 0,
                 "actions": {arm: {"congestion_slowdown_person_s": 120} for arm in ("u0", "u1a", "u1b")}}
    pair = {"same_microscopic_prefix": True, "different_public_observation_rows": 0, "proof_exclusions": [],
            "worlds": ["north", "south"], "opposed_actions": ["u1a", "u1b"], "safety_reversal": True}
    old = {"worlds": {"north": old_world, "south": old_world}, "seed": 1, "paired_reversals": [pair]}
    north = {"u0": native_arm(False, 200, "u0", exceeds=True), "u1a": native_arm(False, 140, "u1a"),
             "u1b": native_arm(True, 150, "u1b")}
    south = {arm: native_arm(safe, cost, arm, "roster-b") for arm, safe, cost in
             [("u0", True, 200), ("u1a", True, 180), ("u1b", False, 240)]}
    measured = {"north": north, "south": south}
    hurdles = {"u1a": 240, "u1b": 360}
    positives, pairs, transfers = assess_panel("development", old, measured, hurdles)
    assert [row["action"] for row in positives] == ["u1b"]
    assert positives[0]["clears_baseline_A_event"] is True
    assert pairs[0]["safety_reversal"] and transfers
    north["u1b"]["space_safe"] = False
    positives, pairs, _ = assess_panel("development", old, measured, hurdles)
    assert not positives and not pairs[0]["safety_reversal"]
