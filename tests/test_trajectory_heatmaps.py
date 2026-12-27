import csv
import io

import numpy as np
import pytest

from crowd_control_agent.analysis.bridge_heatmaps import density, flow
from crowd_control_agent.analysis.trajectory_grid import bin_tracks


def test_world_origin_and_empty_seconds():
    frames = [["1", "5", "-0.1", "1.9", "0", "1", "link", "travel", ""]]
    live = [{"frame": 1, "live": 1}, {"frame": 2, "live": 0}]
    bins = bin_tracks(iter(frames), live, 5, 2, csv.writer(io.StringIO()))
    assert bins == {(1, -1, 0): 1}
    grid = np.array([[1, -1, 1, 1], [3, -1, 1, 2], [4, -1, 1, 8]])
    np.testing.assert_allclose(density(grid, end=3, seconds=2, cell=2, fps=5), [[-1, 1, 0.05]])
    assert density(grid, 6, 2, 2, 5).shape == (0, 3)
    with pytest.raises(ValueError, match="ledger"):
        bin_tracks(iter(frames), [], 5, 2, csv.writer(io.StringIO()))


def test_crossing_window_counts_deck_entries_once():
    events = [dict(event="transition", to="route_wende_deck_n", frame=i) for i in [1, 3, 5]]
    events.append(dict(event="transition", to="route_wende_deck_s", frame=2))
    assert flow(events, "wende", frames=6, width=3).tolist() == [0, 0, 2, 1, 2, 1]


def test_reflected_smoothing_preserves_counts_and_separates_banks():
    from shapely.geometry import box
    from crowd_control_agent.analysis.walkable_density import WalkableField

    land = box(-4, -2, -1, 2).union(box(1, -2, 4, 2))
    field = WalkableField(land, cell=2, divisions=8, bandwidth=2.4)
    # Four people in a cell only half covered by pavement. No path across the gap.
    out, meta = field.smooth(np.array([[-1, -1, 1.0]]))
    assert meta["integrated_mean_people"] == pytest.approx(4.0)
    assert out[field.xy[:, 0] > 0].max() == 0
    assert out[field.xy[:, 0] < 0].min() > 0
    assert field.smooth(np.empty((0, 3)))[0].sum() == 0
