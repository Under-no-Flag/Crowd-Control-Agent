import numpy as np
import pandas as pd
import pytest

from crowd_control_agent.analysis.urban_capacity import Section, crossing_counts, flow_redline
from crowd_control_agent.evaluation.open_scene_metric_replay import _queue_findings, audit_gate3


def test_count_opposite_directions_at_one_bounded_section():
    section = Section("ramp", (0, 0), (1, 0), 3.2, 9, .8)
    samples = pd.DataFrame(
        [(2, 0, -.2, 0), (3, 0, 0, 0), (4, 0, .2, 0),
         (3, 1, .2, 1), (4, 1, -.2, 1),
         (2, 2, -.2, 2), (3, 2, .2, 2),
         (2, 3, -.2, 0), (4, 3, .2, 0),
         (1, 4, -.2, 0), (2, 4, .2, 0)],
        columns=["frame", "roster_index", "x_m", "y_m"],
    )
    assert crossing_counts(samples, section, cut=2, end=4).tolist() == [[1, 0], [0, 1]]


def test_rolling_capacity_uses_complete_windows_and_the_same_direction_mix():
    section = Section("ramp", (0, 0), (1, 0), 3.2, 9, .8)
    counts = np.zeros((2, 64), dtype=int)
    counts[:, 0] = 52
    counts[0, -1] = 125
    result = flow_redline(counts, section, cut=180, fps=1, seconds=60, one_way=50, balanced=40)
    assert result["peak_window"]["people_min"] == 125
    event = result["thresholds"]["1.0"]["worst_event"]
    assert event["limit_people_min"] == pytest.approx(102.4)
    assert event["window"]["south_to_north"] == event["window"]["north_to_south"] == 52
    assert event["window"]["from_s"] == 180
    assert event["duration_s"] == 1
    with pytest.raises(ValueError, match="rolling capacity"):
        flow_redline(counts[:, :59], section, 180, 1, 60, 50, 40)


def test_queue_counts_and_spillback_episode_are_separate():
    state = np.array([[3, 3, 4, 4, 3, 4], [3, 3, 4, 4, 3, 0], [1, 1, 1, 1, 1, 1]])
    recorded = {"south_queue_beyond_boundary": {"peak_people": 2, "duration_s": 3, "person_s": 5},
                "station_queue_beyond_boundary": {"peak_people": 0, "duration_s": 0, "person_s": 0},
                "station_upstream_outside_domain": {"peak_people": 0, "duration_s": 0, "person_s": 0}}
    buffers = {"main_south_landing": {"nominal_people": 1}, "station_exit_1_release": {"nominal_people": 2}}
    events, storage = _queue_findings(state > 0, state, np.zeros(6), 180, 1, buffers, recorded)
    assert storage == {"main_south_landing": 2, "station_exit_1_release": 1}
    event, = events
    assert (event.extra, event.start_s, event.duration_s) == (2, 183, 2)


def test_scene_without_registered_local_evidence_does_not_pass(tmp_path):
    result = audit_gate3(tmp_path, tmp_path, {"id": "single_scene"}, None)
    assert result["scene_id"] == "single_scene"
    assert result["pass_gate"] is False
