"""Synthetic regression tests for calibration and physical replay contracts."""

from copy import deepcopy

import numpy as np
import pytest
from scipy.optimize import linprog

from crowd_control_agent.evaluation import open_scene_metric_replay as replay
from crowd_control_agent.evaluation import urban_prefix_calibration as calibration
from crowd_control_agent.observations.urban_compatibility import _projection, compatible_pool


def test_box_projection_matches_analytical_minimum_and_original_lp_contract():
    bounds = np.array([[12, 180], [.46, .82], [0, .0168], [2, 8]])
    lo, span = bounds[:, 0], np.ptp(bounds, axis=1)
    A = np.diag([2., 3., 4., 5.]) / span
    target = lo + span * [-.2, .3, 1.1, .7]
    expected = np.clip(target, bounds[:, 0], bounds[:, 1])
    x, squared, lower, args = _projection(A, A @ target, np.empty((0, 4)), np.empty(0), bounds)
    np.testing.assert_allclose(x, expected, atol=1e-6)
    assert squared == pytest.approx(.32, abs=1e-10)
    assert lower == pytest.approx(squared, abs=1e-6)
    assert args["bounds"] is bounds and args["A_ub"] is None
    np.testing.assert_allclose(linprog([0, -1, 0, 0], **args).x[1], .82)


def test_multiscale_full_rank_pool_with_coupled_physical_constraint():
    bounds = np.array([[12, 180], [.46, .82], [0, .0168], [2, 8]])
    lo, span = bounds[:, 0], np.ptp(bounds, axis=1)
    A_z = np.array([[6., 1, 0, 1], [1, 5, 1, 0], [0, 1, 4, 1], [1, 0, 1, 5]])
    A = A_z / span
    G = np.array([[1., 1, 0, 0]]) / span
    upper = G @ lo + 1
    target = lo + span * [.75, .75, .4, .3]
    # The equality-constrained least-squares solution is interior to the box.
    inv = np.linalg.inv(A_z.T @ A_z)
    normal = G[0] * span
    expected_z = (target - lo) / span - inv @ normal * .5 / (normal @ inv @ normal)
    expected = lo + span * expected_z
    b = A @ target
    x, squared, lower, args = _projection(A, b, G, upper, bounds)
    np.testing.assert_allclose(x, expected, atol=1e-5)
    assert squared == pytest.approx(np.linalg.norm(A @ expected - b)**2, abs=1e-8)
    assert lower == pytest.approx(squared, abs=1e-6)
    np.testing.assert_array_equal(args["A_ub"], G)
    features = [f"f{i}" for i in range(4)]
    observables = [dict(channel=f"c{i}", observed_at=10) for i in range(4)]
    op = dict(feature_bounds=dict(zip(features, bounds)), observables=observables,
              offset=[0.] * 4, response=A, constraint_matrix=G, constraint_upper=upper,
              covariance=dict(observation=np.eye(4), discrepancy=np.zeros((4, 4)),
                              simulation=np.zeros((4, 4))))
    rows = [{**row, "available_at": 10, "value": value}
            for row, value in zip(observables, b, strict=True)]
    pool = compatible_pool(rows, 10, op, seed=13)
    assert pool["status"] == "nominal" and len(pool["worlds"]) == 96
    assert any(w["support"] == "f0/upper" for w in pool["worlds"])
    for world in pool["worlds"]:
        point = np.array(list(world["state"].values()))
        assert np.all(point >= bounds[:, 0]) and np.all(point <= bounds[:, 1])
        assert np.all(G @ point <= upper + 1e-7)
        assert world["distance"] <= pool["radius"] + 1e-7
    with pytest.raises(ValueError, match="no feasible state"):
        _projection(A, b, G, G @ lo - 1, bounds)


def _packet(values):
    return {"issue_time": 60, "observations": [
        {"camera": f"c{i}", "observed_at": 59, "available_at": 60,
         **dict(zip(calibration.FIELDS, values[i * 3:(i + 1) * 3], strict=True))}
        for i in range(len(values) // 3)]}


def _records():
    # Use the v1 stock key solely to compare the existing blocked estimator.
    names = (calibration.STOCK, "f1", "f2", "f3")
    bounds = {name: [10., 180.] for name in names}
    slopes = np.array([[1., .3, .1, .2], [.1, 1, .2, .1], [.2, .1, 1, .2],
                       [.2, .1, .1, 1], [.3, .4, .1, .2], [.1, .2, .4, .3]])
    rng = np.random.default_rng(41)
    records, forecasts, scales = [], {}, {}
    for h in range(4):
        history = f"h{h}"
        scale = .8 + .2 * h
        scales[history] = {"f2": scale}
        physical_center = np.array([50., 60., 70.]) + (np.eye(3)[h-1] * 30 if h else 0)
        for stock in (30, 90):
            for direction in (-1, 1):
                physical = np.r_[stock, physical_center + direction * np.array([3., 6., 12.])]
                native = physical / [1, 1, scale, 1]
                for rep in range(2):
                    values = 10 + slopes @ physical + rng.normal(0, .05, 6)
                    records.append(dict(history=history, seed=100 * h + stock + 2 * (direction == 1) + rep,
                                        state=dict(zip(names, native, strict=True)), packet=_packet(values),
                                        feature_scales=scales[history]))
        group = [r for r in records if r["history"] == history]
        forecasts[history] = {name: {"range": [min(r["state"][name] for r in group) - 1,
                                               max(r["state"][name] for r in group) + 1]}
                              for name in names}
    return records, bounds, forecasts, scales, names


def test_multivariate_fit_recovers_physical_operator_and_reduces_discrepancy():
    records, bounds, forecasts, scales, names = _records()
    old = calibration.fit(records, 60, bounds)
    new = calibration.fit_multivariate(records, 60, bounds,
                                       identifiability_thresholds={"max_disc_share": .01})
    assert new["varying_features"] == sorted(names)
    assert new["identifiability"]["effective_rank"] == 4
    assert new["identifiability"]["identifiability_pass"]
    assert np.trace(new["covariance"]["discrepancy"]) < .001 * np.trace(old["covariance"]["discrepancy"])
    assert new["response"] == new["response_physical"]
    for record in records:
        physical = [record["state"][name] * record["feature_scales"].get(name, 1)
                    for name in sorted(names)]
        predicted = np.array(new["offset"]) + np.array(new["response_physical"]) @ physical
        actual = [row["value"] for row in calibration.summarize(record["packet"], 60)]
        np.testing.assert_allclose(predicted, actual, atol=.2)
    for matrix in new["covariance"].values():
        np.testing.assert_allclose(matrix, np.array(matrix).T)
        assert np.linalg.eigvalsh(matrix).min() >= -1e-10
    assert np.linalg.eigvalsh(new["covariance"]["observation"]).min() >= .25 - 1e-10
    assert np.trace(new["covariance"]["simulation"]) > 0
    before = deepcopy(new)
    projected = calibration.project_operator_for_history(new, forecasts["h3"], feature_scales=scales["h3"])
    expected = np.array(new["response_physical"])
    expected[:, sorted(names).index("f2")] *= scales["h3"]["f2"]
    np.testing.assert_allclose(projected["response"], expected)
    assert projected["feature_bounds"] == {name: forecasts["h3"][name]["range"] for name in names}
    assert new == before
    # Common scales and per-record scales are equivalent when identical.
    unit = [{k: v for k, v in r.items() if k != "feature_scales"} for r in records]
    common = calibration.fit_multivariate(unit, 60, bounds, scale_features={"f2": 2})
    explicit = calibration.fit_multivariate([{**r, "feature_scales": {"f2": 2}} for r in unit], 60, bounds)
    np.testing.assert_allclose(common["response_physical"], explicit["response_physical"])
    np.testing.assert_allclose(np.array(common["response"])[:, sorted(names).index("f2")],
                               np.array(common["response_physical"])[:, sorted(names).index("f2")] * 2)


def test_multivariate_loo_has_high_coverage_and_fold_local_identifiability():
    records, bounds, forecasts, scales, _ = _records()
    # Exercise the history-scale input rather than relying on the embedded scales.
    records = [{k: v for k, v in r.items() if k != "feature_scales"} for r in records]
    cases, representative = calibration.audit_multivariate(
        records, 60, bounds, forecasts, feature_scales_by_history=scales)
    assert len(cases) == len(records) * 9
    assert set(representative) == set(forecasts)
    assert all(c["identifiability"]["effective_rank"] == 4 for c in cases)
    assert all(c["native_state_inside_accepted_region"] for c in cases if c["noise"] == 0)
    assert np.mean([c["native_state_inside_accepted_region"] for c in cases]) >= .85
    for history, pool in representative.items():
        assert set(pool["calibration"]["history_ids"]) == set(forecasts) - {history}
        assert len(pool["worlds"]) == 96
        for world in pool["worlds"]:
            assert all(forecasts[history][name]["range"][0] <= value <= forecasts[history][name]["range"][1]
                       for name, value in world["state"].items())


def test_discrepancy_shrinkage_preserves_trace_and_attenuates_off_diagonals():
    records, bounds, forecasts, _, _ = _records()
    base = calibration.fit_multivariate(records, 60, bounds)
    shrunk = calibration.fit_multivariate(records, 60, bounds, disc_shrinkage=.25)
    disc = np.array(base["covariance"]["discrepancy"])
    actual = np.array(shrunk["covariance"]["discrepancy"])
    off_diagonal = ~np.eye(len(disc), dtype=bool)
    assert np.max(np.abs(disc[off_diagonal])) > 1e-8
    np.testing.assert_allclose(np.trace(actual), np.trace(disc))
    np.testing.assert_allclose(np.diag(actual), np.diag(disc))
    np.testing.assert_allclose(actual[off_diagonal], .75 * disc[off_diagonal])
    np.testing.assert_array_equal(actual, actual.T)
    assert base["disc_shrinkage"] == 0.0 and shrunk["disc_shrinkage"] == .25
    assert base["identifiability"] == shrunk["identifiability"]
    for component in ("observation", "simulation"):
        assert base["covariance"][component] == shrunk["covariance"][component]
    diagonal = calibration.fit_multivariate(records, 60, bounds, disc_shrinkage=1.0)
    np.testing.assert_allclose(diagonal["covariance"]["discrepancy"], np.diag(np.diag(disc)))

    _, representative = calibration.audit_multivariate(
        records, 60, bounds, {"h3": forecasts["h3"]}, noises=(0.0,), disc_shrinkage=.25)
    fold = calibration.fit_multivariate([r for r in records if r["history"] != "h3"],
                                        60, bounds, disc_shrinkage=.25)
    audited = representative["h3"]["calibration"]
    assert audited["disc_shrinkage"] == .25
    np.testing.assert_allclose(audited["covariance"]["discrepancy"], fold["covariance"]["discrepancy"])
    for invalid in (-.01, 1.01, float("nan"), float("inf")):
        with pytest.raises(ValueError, match="disc_shrinkage"):
            calibration.fit_multivariate(records, 60, bounds, disc_shrinkage=invalid)
        with pytest.raises(ValueError, match="disc_shrinkage"):
            calibration.audit_multivariate(records, 60, bounds, forecasts, disc_shrinkage=invalid)


def test_probe_fit_forwards_history_feature_scales_and_discrepancy_shrinkage(monkeypatch):
    from crowd_control_agent.experiments import calibration_v2_probe as probe

    records = [{"history": "h0", "feature_scales": {"f1": 2.0}},
               {"history": "h1"}, {"history": "h0"}]
    original = deepcopy(records)
    forecasts = {history: {"south_lateral_people_min": {"a": {"point": a}, "b": {"point": b}}}
                 for history, a, b in (("h0", 10, 5), ("h1", 20, 7))}
    histories = {history: {"demand": {"future_forecast": forecast}}
                 for history, forecast in forecasts.items()}
    bounds = {"f0": [0, 1], "f1": [0, 1]}
    protocol = {"issue_s": 60, "feature_bounds": bounds}
    preset = {"identifiability_thresholds": {}, "disc_shrinkage": .25,
              "feature_scales_rule": {"f0": "sum_south_lateral_point"}}
    calls = {}

    def fit(rows, issue, feature_bounds, **kwargs):
        calls["fit"] = rows, issue, feature_bounds, kwargs
        return "fit"

    def audit(rows, issue, feature_bounds, future, **kwargs):
        calls["audit"] = rows, issue, feature_bounds, future, kwargs
        return "cases", "pools"

    monkeypatch.setattr(probe.calibration, "fit_multivariate", fit)
    monkeypatch.setattr(probe.calibration, "audit_multivariate", audit)
    assert probe._fit(records, histories, protocol, preset) == ("fit", "cases", "pools")
    expected = [{**r, "feature_scales": {**r.get("feature_scales", {}), "f0": scale}}
                for r, scale in zip(records, (15, 27, 15), strict=True)]
    assert calls["fit"] == (expected, 60, bounds, {"identifiability_thresholds": {}, "disc_shrinkage": .25})
    assert calls["audit"] == (expected, 60, bounds, forecasts,
                              {"feature_scales_by_history": {"h0": {"f0": 15}, "h1": {"f0": 27}},
                               "disc_shrinkage": .25})
    assert records == original
    assert all(row is not source for row, source in zip(calls["fit"][0], records, strict=True))

    probe._fit(records, histories, protocol, {"identifiability_thresholds": {}})
    assert calls["fit"] == (records, 60, bounds, {"identifiability_thresholds": {}, "disc_shrinkage": 0.0})
    assert calls["audit"] == (records, 60, bounds, forecasts,
                              {"feature_scales_by_history": {}, "disc_shrinkage": 0.0})
    for invalid in ({"f0": "unknown_rule"}, {"unknown_feature": "sum_south_lateral_point"}):
        with pytest.raises(ValueError, match="feature_scales_rule"):
            probe._fit(records, histories, protocol, {**preset, "feature_scales_rule": invalid})


def test_constant_columns_and_unreplicated_states_are_handled():
    records = [dict(history=f"h{i}", seed=i, state={"f0": i, "f1": 5},
                    packet=_packet([10 + i, 2 * i, 0])) for i in range(3)]
    bounds = {"f0": [0, 3], "f1": [0, 10]}
    result = calibration.fit_multivariate(records, 60, bounds)
    assert result["varying_features"] == ["f0"]
    assert result["identifiability"]["zero_sensitivity_dims"] == ["f1"]
    assert not result["identifiability"]["identifiability_pass"]
    assert np.count_nonzero(result["covariance"]["simulation"]) == 0
    assert np.count_nonzero(np.array(result["response_physical"])[:, 1]) == 0
    with pytest.raises(ValueError, match="three histories"):
        calibration.fit_multivariate(records[:2], 60, bounds)


def test_single_observable_covariance_uses_within_state_replicate_df(monkeypatch):
    def summarize(packet, issue, **kwargs):
        return [{"channel": "c0", "observed_at": issue, "available_at": issue,
                 "value": packet["value"]}]

    monkeypatch.setattr(calibration, "summarize", summarize)
    records = [dict(history=f"h{i}", seed=j, state={"f0": i},
                    packet={"value": 10 + 2 * i + delta})
               for i in range(3) for j, delta in enumerate((-.5, .5))]
    result = calibration.fit_multivariate(records, 60, {"f0": [0, 3]}, ridge=0)
    np.testing.assert_allclose(result["response_physical"], [[2.]])
    np.testing.assert_allclose(result["covariance"]["simulation"], [[.5]])
    np.testing.assert_allclose(result["covariance"]["discrepancy"], [[0.]], atol=1e-12)
    np.testing.assert_allclose(result["covariance"]["observation"], [[.25]])
    assert result["identifiability"]["identifiability_pass"]


def _queue_inputs(values, fps=5):
    values = np.asarray(values, dtype=int)
    state = np.zeros((2, len(values)), dtype=int)
    zero = {"peak_people": 0, "duration_s": 0., "person_s": 0.}
    archived = {"south_queue_beyond_boundary": zero,
                "station_queue_beyond_boundary": zero,
                "station_upstream_outside_domain": {
                    "peak_people": int(values.max()), "duration_s": np.count_nonzero(values) / fps,
                    "person_s": values.sum() / fps}}
    buffers = {"main_south_landing": {"nominal_people": 10},
               "station_exit_1_release": {"nominal_people": 20}}
    return state > 0, state, values, 100, fps, buffers, archived


def test_queue_v1_single_frame_and_v2_sustained_count_threshold():
    args = _queue_inputs([0, 1, 0])
    default = replay._queue_findings(*args)
    assert default == replay._queue_findings(*args, min_duration_s=0., min_people=1)
    event, = default[0]
    assert (event.extra, event.start_s, event.duration_s) == (1, 102 / 5, .2)
    assert replay._queue_findings(*args, min_people=3)[0] == []
    # A large transient peak, a 23-frame glitch, and two qualifying episodes.
    values = [9, 0] + [1] * 23 + [0] + [8] * 24 + [0] + [3] * 25 + [2] + [4] * 26
    args = _queue_inputs(values)
    event, = replay._queue_findings(*args, min_duration_s=5., min_people=3)[0]
    assert (event.extra, event.pct, event.start_s, event.duration_s) == (4, 20., (101 + 77) / 5, 5.2)
    assert replay._queue_findings(*_queue_inputs([1] * 23), min_duration_s=5., min_people=3)[0] == []
    assert replay._queue_findings(*_queue_inputs([3] * 25), min_duration_s=5., min_people=3)[0][0].duration_s == 5.
    assert replay._queue_findings(*_queue_inputs([3] * 24 + [2] + [3] * 24),
                                  min_duration_s=5., min_people=3)[0] == []
    assert replay._queue_findings(*_queue_inputs([3] * 25),
                                  min_duration_s=5.01, min_people=3)[0] == []
    args[-1]["station_upstream_outside_domain"]["peak_people"] += 1
    with pytest.raises(ValueError, match="Changed native spillback"):
        replay._queue_findings(*args, min_duration_s=5., min_people=3)


@pytest.mark.parametrize("duration,people", [(-1, 1), (float("nan"), 1), (float("inf"), 1),
                                            (True, 1), (0, 0), (0, 1.5), (0, True)])
def test_invalid_spillback_thresholds(duration, people):
    with pytest.raises(ValueError, match="Spillback thresholds"):
        replay._queue_findings(*_queue_inputs([1]), min_duration_s=duration, min_people=people)


@pytest.mark.parametrize("speed_possible", [False, True])
def test_violated_replay_bounds_each_edge_metric(monkeypatch, speed_possible):
    from unittest.mock import Mock
    from crowd_control_agent.evaluation import urban_gate2_replay, urban_route_construction

    eligible, state, outside, cut, fps, buffers, archived = _queue_inputs([0] * 25)
    edge, junction = "western_bypass", "north_t_junction"
    monkeypatch.setattr(replay.urban_capacity, "native_loads",
                        lambda *args: ({edge: []}, eligible, state, outside))
    rolling = {"peak_window": {}, "thresholds": {"1.0": {"exceeds": False, "facility_summary": {}}}}
    monkeypatch.setattr(replay.urban_capacity, "flow_redline", lambda *args, **kwargs: rolling)
    monkeypatch.setattr(urban_gate2_replay, "registered_grids", lambda *args: [])
    possible = {junction: dict(density_event_possible=True, low_speed_event_possible=False),
                edge: dict(density_event_possible=False, low_speed_event_possible=speed_possible)}
    bound = Mock(return_value=dict(unknown_person_frames=1, safe_under_worst_case_assignment=False,
                                   possible_events=possible))
    monkeypatch.setattr(urban_route_construction, "grid_upper_bounds", bound)
    event = dict(location=junction, unit="people_m2", extra=1., pct=25., start_s=21., duration_s=5.)
    rows = {name: dict(density_limit_people_m2=4, density_event=event if name == junction else None,
                       low_speed_lock_event=None, facility_summary=[
                           dict(facility=name, metric=metric, grid_complete=name == junction,
                                exceedance=name == junction and metric == "density_people_m2")
                           for metric in ("density_people_m2", "low_speed_m_s")])
            for name in (edge, junction)}
    measured = dict(A=rows, A_exceeded=True, B=archived, B_exceeded=False, A_unmapped_person_frames={edge: 1})
    before = deepcopy(measured)
    scene = {"zones": {"A": dict(density_duration_s=5, low_speed_duration_s=5, slope_density_people_m2=4)}}
    flow = dict(one_way_people_min_m=40, balanced_people_min_m=30, window_s=60,
                diagnostic_window_s=10, sensitivity_factors=[1.])
    args = (None, dict(issue_frame=cut, fps=fps, control_duration_s=5), {}, scene,
            dict(flat_density_people_m2=4, facility_exceedance_summary=True), {edge: {}}, buffers, flow, measured)
    assert replay._physical_replay(*args)["grid_exact_or_bounded"] is False
    bound.assert_not_called()
    storage = {"spillback_min_people": 2}
    result = replay._physical_replay(*args, queue_storage=storage)
    assert result["space_safe"] is False
    assert result["facility_summary"][0]["grid_complete"] is True
    assert result["facility_summary"][1]["grid_complete"] is (not speed_possible)
    assert result["grid_exact_or_bounded"] is (not speed_possible)
    assert result["wes_pct"] == (None if speed_possible else 25.)
    assert result["observed_wes_lower_bound_pct"] == 25.
    assert measured == before
    bound.return_value["unknown_person_frames"] = 2
    with pytest.raises(ValueError, match="edge-coverage recount disagrees"):
        replay._physical_replay(*args, queue_storage=storage)
    cached = dict(measured, grid_coverage_bound=bound.return_value,
                  A_unmapped_person_frames={edge: 1, "unregistered": 1})
    assert replay._physical_replay(*args[:-1], cached, queue_storage=storage)["grid_exact_or_bounded"] is False
    assert bound.call_count == 2


def test_physical_replay_recomputes_sustained_flags_but_checks_v1_archive(monkeypatch):
    eligible, state, outside, cut, fps, buffers, archived = _queue_inputs([1] * 23)
    monkeypatch.setattr(replay.urban_capacity, "native_loads",
                        lambda *args: ({}, eligible, state, outside))
    scene = {"zones": {"A": {"density_duration_s": 5, "low_speed_duration_s": 5,
                              "slope_density_people_m2": 3}}}
    measured = {"A": {"north_t_junction": {"density_limit_people_m2": 3,
                                            "density_event": None, "low_speed_lock_event": None}},
                "A_exceeded": False, "B_exceeded": True, "B": archived, "A_unmapped_person_frames": {}}
    args = (None, {"issue_frame": cut, "fps": fps}, {}, scene, {"flat_density_people_m2": 3},
            {}, buffers, {"one_way_people_min_m": 40, "balanced_people_min_m": 30}, measured)
    assert replay._physical_replay(*args)["space_safe"] is False
    sustained = replay._physical_replay(*args, queue_storage={"spillback_min_duration_s": 5.,
                                                             "spillback_min_people": 3})
    assert sustained["space_safe"] is True and sustained["B_events"] == []
    measured["B_exceeded"] = False
    with pytest.raises(ValueError, match="flags disagree"):
        replay._physical_replay(*args)
    measured["A_exceeded"] = True
    with pytest.raises(ValueError, match="flags disagree"):
        replay._physical_replay(*args, queue_storage={"spillback_min_people": 3})

@pytest.mark.parametrize("storage,unmapped,recount_error", [
    ({"spillback_min_duration_s": 5.}, 1, False),
    ({"spillback_min_people": 2}, 1, False),
    ({"spillback_min_people": 2}, 4, False),
    ({"spillback_min_people": 2}, 1, True),
])
def test_physical_replay_bounds_missing_grid_after_filtering_legacy_spillback(
        tmp_path, monkeypatch, storage, unmapped, recount_error):
    import gzip
    from unittest.mock import Mock

    from shapely.geometry import box, Polygon
    from crowd_control_agent.evaluation import urban_gate2_replay, urban_route_construction

    eligible, state, outside, cut, fps, buffers, archived = _queue_inputs([0, 1] + [0] * 23)
    monkeypatch.setattr(replay.urban_capacity, "native_loads",
                        lambda *args: ({}, eligible, state, outside))
    scene = {"zones": {"A": {"density_duration_s": 5, "low_speed_duration_s": 5,
                              "slope_density_people_m2": 3, "low_speed_m_s": .2}}}
    settings = {"flat_density_people_m2": 3, "minimum_lock_walkers": 2,
                "facility_exceedance_summary": True}
    job = {"issue_frame": cut, "fps": fps, "duration_frames": cut + len(outside),
           "control_duration_s": 5}
    grid = urban_gate2_replay.analysis_grid("north_t_junction", ("generic-floor",),
                                           box(0, 0, 1, 1), 3, .5, (), Polygon())
    grids = [grid]
    register = Mock(return_value=grids)
    bound = Mock(wraps=urban_route_construction.grid_upper_bounds)
    monkeypatch.setattr(urban_gate2_replay, "registered_grids", register)
    monkeypatch.setattr(urban_route_construction, "grid_upper_bounds", bound)
    # Walkers outside the grid on each frame must be counted by the real upper-bound replay.
    with gzip.open(tmp_path / "trajectories.csv.gz", "wt", encoding="utf-8") as stream:
        stream.write("frame,object,x_m,y_m,speed_m_s,activity\n")
        for frame in range(cut + 1, job["duration_frames"] + 1):
            for _ in range(unmapped):
                stream.write(f"{frame},generic-floor,2,2,1,walking\n")
    measured = {"safe": False, "A_exceeded": False, "B_exceeded": True, "B": archived,
                "A_unmapped_person_frames": {"north_t_junction": unmapped * len(outside) + int(recount_error)},
                "A": {"north_t_junction": {"density_limit_people_m2": 3,
                                            "density_event": None, "low_speed_lock_event": None,
                                            "facility_summary": [{"facility": "north_t_junction",
                                                                  "exceedance": False, "grid_complete": False}]}}}
    before = deepcopy(measured)
    args = (tmp_path, job, {}, scene, settings, {}, buffers,
            {"one_way_people_min_m": 40, "balanced_people_min_m": 30}, measured)
    legacy = replay._physical_replay(*args)
    assert legacy == replay._physical_replay(*args, queue_storage={"spillback_min_duration_s": 0.,
                                                                  "spillback_min_people": 1})
    assert legacy["space_safe"] is False and legacy["B_events"]
    assert legacy["grid_exact_or_bounded"] is False and not legacy["facility_summary"][0]["grid_complete"]
    register.assert_not_called()
    bound.assert_not_called()
    if recount_error:
        with pytest.raises(ValueError, match="edge-coverage recount disagrees"):
            replay._physical_replay(*args, queue_storage=storage)
    else:
        sustained = replay._physical_replay(*args, queue_storage=storage)
        safe = unmapped == 1
        assert sustained["space_safe"] is (True if safe else None)
        assert sustained["grid_exact_or_bounded"] is safe
        assert sustained["wes_pct"] == (0. if safe else None)
        assert sustained["A_events"] == sustained["B_events"] == []
        assert sustained["facility_summary"][0]["grid_complete"] is safe
        assert not any(row["exceedance"] for row in sustained["facility_summary"])
    register.assert_called_once_with(job, scene, settings)
    bound.assert_called_once_with(tmp_path, job, grids, scene["zones"]["A"], settings)
    assert measured == before


def _run_grid_replays(tmp_path, monkeypatch, grids, frames, **overrides):
    """Replay synthetic trajectory rows through both real grid reducers."""
    import csv
    import gzip

    from crowd_control_agent.evaluation import urban_gate2_replay, urban_route_construction

    cut = 10
    job = {"issue_frame": cut, "duration_frames": cut + len(frames), "fps": 1,
           "roster": [{} for _ in range(max(map(len, frames), default=0))],
           "control_duration_s": len(frames)}
    zone = {"density_duration_s": 1, "low_speed_duration_s": 1, "low_speed_m_s": .2}
    settings = {"transfer_links": [], "walking_reference_m_s": 1.,
                "queue_confirmation_s": 1, "minimum_lock_walkers": 2,
                "facility_exceedance_summary": True, **overrides}
    job["control_layout"] = {"queue_areas": {
        key: {"floor": "unrelated", "polygon": [(0, 0), (1, 1)], "spillback_y_m": 0}
        for key in ("station_exit_1_release", "main_south_landing")}}
    settings["south_approach_flows"] = []
    monkeypatch.setattr(urban_gate2_replay, "timing",
                        lambda *args: (np.array(list(map(len, frames))),
                                       np.zeros((3, len(frames)), dtype=int), 0, set()))
    with gzip.open(tmp_path / "trajectories.csv.gz", "wt", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["frame", "roster_index", "flow", "x_m", "y_m", "z_m",
                         "speed_m_s", "object", "zone", "activity"])
        for tick, rows in enumerate(frames, cut + 1):
            for person, (surface, x, y, speed, activity) in enumerate(rows):
                writer.writerow([tick, person, "flow", x, y, 0, speed, surface, "A", activity])
    measured = urban_gate2_replay.replay_branch(tmp_path, job, {}, {"zones": {"A": zone}},
                                                settings, grids)
    bound = urban_route_construction.grid_upper_bounds(tmp_path, job, grids, zone, settings)
    assert bound["unknown_person_frames"] == sum(measured["A_unmapped_person_frames"].values())
    return measured, bound


def test_grid_boundary_snap_includes_density_walking_and_speed(tmp_path, monkeypatch):
    from shapely.geometry import box
    from crowd_control_agent.evaluation.urban_gate2_replay import analysis_grid

    grid = analysis_grid("grid", ("own",), box(0, 0, 1, 2), 2., .5,
                         ("adjacent",), box(1.06, 0, 2, 1))
    # Both outside walkers and one dweller snap to the lower cell. The
    # adjacent landing has precedence over snapping, even within 10 cm.
    rows = [("own", 1.03, .25, .05, "walking"),
            ("own", 1.05, 1., .15, "walking"),  # exact tie: lower cell index
            ("own", 1.04, .75, 0., "voluntary_dwell"),
            ("own", 1.08, .25, 1., "walking"),
            ("adjacent", 1.04, 1.5, 1., "walking")]
    measured, bound = _run_grid_replays(tmp_path, monkeypatch, [grid], [rows])
    assert measured["A_unmapped_person_frames"] == {"grid": 0}
    assert measured["A_transition_frames_on_adjacent_surfaces"] == {"grid": 1}
    risk = measured["A"]["grid"]
    assert risk["peak_people_m2"] == pytest.approx(3.)
    assert risk["density_event"]["cell_lower_left"] == [0, 0]
    assert risk["density_exposed_person_s"] == 3.
    assert risk["mobile_exposed_person_s"] == 2.
    assert risk["low_speed_lock_person_s"] == 2.
    assert risk["low_speed_lock_event"]["cell_lower_left"] == [0, 0]
    assert risk["facility_summary"][1]["value"] == pytest.approx(.1)
    assert all(row["grid_complete"] for row in risk["facility_summary"])
    assert bound["possible_events"]["grid"] == {"density_event_possible": True,
                                                 "low_speed_event_possible": True}
    assert bound["simultaneous_unmapped_peak"] == 0


@pytest.mark.parametrize("snap,expected", [(.0, 4), (.10, 2), (.25, 1)])
def test_grid_boundary_snap_distance_and_recount_agree(tmp_path, monkeypatch, snap, expected):
    from shapely.geometry import Polygon, box
    from crowd_control_agent.evaluation.urban_gate2_replay import analysis_grid

    grid = analysis_grid("grid", ("own",), box(0, 0, 1, 1), 10., .5, (), Polygon())
    rows = [("own", x, y, 1., "walking") for x, y in
            [(1.03, .5), (1.05, .5), (1.25, .5), (2., 2.)]]
    measured, bound = _run_grid_replays(tmp_path, monkeypatch, [grid], [rows, rows],
                                       grid_boundary_snap_m=snap)
    assert measured["A_unmapped_person_frames"] == {"grid": expected * 2}
    assert measured["A"]["grid"]["peak_people_m2"] == 4 - expected
    assert bound["unknown_person_frames"] == expected * 2
    assert bound["simultaneous_unmapped_peak"] == expected


def test_grid_corner_sliver_fallback_uses_unbuffered_cell_distance():
    from shapely import union_all
    from shapely.geometry import Polygon, box
    from crowd_control_agent.evaluation.urban_gate2_replay import analysis_grid

    # A tiny clipped fragment is below the minimum area used to create cells,
    # yet its buffered support intersects the sample.
    area = union_all([box(0, 0, 1, 1), box(1.02, .5, 1.0201, .5001)])
    grid = analysis_grid("grid", ("own",), area, 3., .5, (), Polygon())
    x, y = np.array([1.02005]), np.array([.50005])
    assert grid.lookup(x, y).tolist() == [-1]
    for tolerance, expected in ((.01, -1), (.10, 0)):
        cell, transition, missing = grid.map_points(x, y, np.array([True]),
                                                    boundary_snap_m=tolerance)
        assert cell.tolist() == [expected]
        assert transition.tolist() == [False]
        assert missing.tolist() == [expected < 0]
    for invalid in (-.01, .251, float("nan"), float("inf")):
        with pytest.raises(ValueError, match="grid_boundary_snap_m"):
            grid.map_points(x, y, np.array([True]), boundary_snap_m=invalid)


def test_grid_snap_uses_exact_distance_at_cutoff(tmp_path, monkeypatch):
    from shapely.geometry import Point, Polygon, box
    from crowd_control_agent.evaluation.urban_gate2_replay import analysis_grid

    grid = analysis_grid("grid", ("own",), box(0, 0, 1, 1), 10., .5, (), Polygon())
    # Use adjacent representable floats at the cutoff, plus a corner sample
    # within the axis-aligned tolerance but outside the Euclidean tolerance.
    xs = [np.nextafter(1.101, -np.inf), 1.101, np.nextafter(1.101, np.inf)]
    xy = [(x, .5) for x in xs] + [(1.08, 1.08)]
    missing = sum(Point(x, y).distance(grid.footprint) > .1 for x, y in xy)
    assert 0 < missing < len(xy)
    rows = [("own", x, y, 1., "walking") for x, y in xy]
    measured, bound = _run_grid_replays(tmp_path, monkeypatch, [grid], [rows])
    assert measured["A_unmapped_person_frames"] == {"grid": missing}
    assert bound["simultaneous_unmapped_peak"] == missing


def test_grid_upper_bounds_isolates_unmapped_by_grid(tmp_path, monkeypatch):
    from shapely.geometry import Polygon, box
    from crowd_control_agent.evaluation.urban_gate2_replay import analysis_grid

    a = analysis_grid("a", ("a-floor",), box(0, 0, 1, 1), 1.5, .5, (), Polygon())
    b = analysis_grid("b", ("b-floor",), box(10, 0, 11, 1), 1.5, .5, (), Polygon())
    off_a = ("a-floor", 2., 2., 1., "walking")
    off_b = ("b-floor", 12., 2., 1., "walking")
    on_b = ("b-floor", 10.5, .5, .3, "walking")
    frames = [[off_a, off_a, on_b], [off_b], [off_a, off_b]]
    measured, bound = _run_grid_replays(tmp_path, monkeypatch, [a, b], frames)
    assert measured["A_unmapped_person_frames"] == {"a": 3, "b": 2}
    assert bound["unknown_person_frames"] == 5
    assert bound["simultaneous_unmapped_peak"] == 2
    assert bound["possible_events"] == {
        "a": {"density_event_possible": True, "low_speed_event_possible": True},
        "b": {"density_event_possible": False, "low_speed_event_possible": False}}
    # Verify both individual recounts also match their replay's missing tally.
    for grid in (a, b):
        _, single = _run_grid_replays(tmp_path, monkeypatch, [grid], frames)
        assert single["unknown_person_frames"] == measured["A_unmapped_person_frames"][grid.name]
        assert single["possible_events"][grid.name] == bound["possible_events"][grid.name]
    _, empty = _run_grid_replays(tmp_path, monkeypatch, [], frames)
    assert empty == {"unknown_person_frames": 0, "simultaneous_unmapped_peak": 0,
                     "possible_events": {}, "safe_under_worst_case_assignment": True}


def test_ill_conditioned_rank_deficient_box_projection_and_pool():
    bounds = np.array([[12., 180.], [.46, .82], [1., 4.], [10., 25.], [0., 1.]])
    lo, span = bounds[:, 0], np.ptp(bounds, axis=1)
    # Rotated singular vectors couple otherwise dissimilar physical coordinates.
    rng = np.random.default_rng(824)
    Q, _ = np.linalg.qr(rng.normal(size=(5, 5)))
    A_z = np.diag([300., .7, .6, .006, 0.]) @ Q.T
    A = A_z / span
    target = lo + span * [.25, .55, .6, .7, .5]
    b = A @ target
    x, squared, lower, _ = _projection(A, b, np.empty((0, 5)), np.empty(0), bounds)
    assert squared < 1e-16 and lower == pytest.approx(squared, abs=1e-12)
    np.testing.assert_allclose(A @ x, b, atol=1e-8)
    offset = np.full(5, 1000.)
    channels = [dict(channel=f"c{i}", observed_at=10) for i in range(5)]
    op = dict(feature_bounds=dict(zip("abcde", bounds)), observables=channels,
              offset=offset, response=A, covariance=dict(observation=np.eye(5),
              discrepancy=np.zeros((5, 5)), simulation=np.zeros((5, 5))))
    rows = [{**row, "available_at": 10, "value": value}
            for row, value in zip(channels, b+offset, strict=True)]
    pool = compatible_pool(rows, 10, op, seed=13)
    assert pool["status"] == "nominal" and len(pool["worlds"]) == 96
    assert pool["minimum_squared"] < 1e-16
    assert all(w["distance"] <= pool["radius"] + 1e-7 for w in pool["worlds"])


def test_probe_history_validation_and_plan(tmp_path, monkeypatch):
    from argparse import Namespace
    from crowd_control_agent.experiments import calibration_v2_probe as probe
    from crowd_control_agent.provenance import write, sha

    records, bounds, forecasts, _, _ = _records()
    histories = [{"id": name, "split": "calibration", "search_seeds": [123],
                  "demand": {"future_forecast": forecast}} for name, forecast in forecasts.items()]
    splits = {"calibration": histories, "validation": [{"id": "held", "split": "validation"}]}
    protocol = {"issue_s": 60, "feature_bounds": bounds}
    scene = {"id": "generic", "geometry_sha256": "geometry", "control_assumptions": {"control_duration_s": 30}, "actions": [{"id": "u0"}, {"id": "a"}]}
    monkeypatch.setattr(probe.urban_acceptance, "candidate",
                        lambda *args: (scene, protocol, splits, {}, {}))
    write(tmp_path/"accept.json", {"candidate_archive": "candidate"})
    write(tmp_path/"scene.json", scene)
    write(tmp_path/"capacity.json", {"scene_id": "generic", "control_layout_id": "layout", "queue_storage": {"spillback_min_duration_s": 5, "spillback_min_people": 3}})
    write(tmp_path/"protocol.json", protocol)
    model = tmp_path/"native/model/controls.mm"
    model.parent.mkdir(parents=True)
    model.write_bytes(b"model")
    write(model.parent/"build_files.json", {"controls.mm": sha(model)})
    write(tmp_path/"native/release.json", {"native_threads": 8, "layout": {"id": "layout"}})
    prefix = tmp_path/"prefix/release.json"
    write(prefix, {})
    monkeypatch.setattr(probe, "_archive_prefix", lambda *args: (records, protocol, prefix))
    monkeypatch.setattr(probe.urban_gate1, "run_trial", lambda *args: pytest.fail("plan launched native engine"))
    monkeypatch.setattr(probe.resident_placement, "run_prepared", lambda *args: pytest.fail("plan launched native engine"))
    preset = {"id": "probe", "scene_config": "scene.json", "capacity_config": "capacity.json",
              "protocol": "protocol.json", "acceptance_preset": "accept.json", "native_archive": "native",
              "prefix_archive": "prefix", "identifiability_thresholds": {}, "action_band_thresholds": {},
              "scoring": {}, "probe_cases": [{"history_id": "h0", "order_index": 0,
              "states": [{"id": "state", "state": records[0]["state"]}]}]}
    args = Namespace(stage="plan", workspace=tmp_path, out=tmp_path/"out", workers=2)
    result = probe.command(args, preset)
    assert result["planned_native_branches"] == 2 and result["histories"] == ["h0"]
    assert result["threads_per_branch"] == 8 and not result["formal_benchmark_allowed"]
    assert not (tmp_path/"out").exists()
    # Exercise index selection against the representative calibration LOO pool.
    explicit = preset["probe_cases"][0].pop("states")
    preset["probe_cases"][0]["world_indices"] = [0, 1]
    indexed = probe.command(args, preset)
    assert indexed["planned_native_branches"] == 4
    del preset["probe_cases"][0]["world_indices"]
    preset["probe_cases"][0]["states"] = explicit
    # Test the complete release lifecycle using in-memory synthetic measurements;
    # the real engine entry points remain replaced by test doubles.
    preset["initial_resident_method"] = "native_default"
    def branch_job(root, folder, scene, protocol, history, state, seed, layout, action):
        return {"history_id": history["id"], "seed": seed, "action": action,
                "simulation_threads": 8, "control_duration_s": scene["control_assumptions"]["control_duration_s"]}

    def verify_trial(folder):
        job = probe.read(folder/"gate1_job.json")
        return {**job, "success": True, "sqlite_quick_check": "ok", "max_mass_residual": 0, "exit_errors": 0}

    def run_trial(folder, job):
        write(folder/"gate1_job.json", job)
        write(folder/"gate1_launch.json", {"mock": True})
        write(folder/"gate1_files.json", {"mock": True})
        return verify_trial(folder)

    def score_group(folder, inputs, history, seed, source):
        scene, _, _, _, capacity, _, contract = inputs
        assert scene["control_assumptions"]["control_duration_s"] == 30
        assert capacity["queue_storage"] == {"spillback_min_duration_s": 5, "spillback_min_people": 3}
        assert contract["scoring"]["facility_exceedance_summary"] is True
        row = {"facility": "generic", "metric": "count", "value": 0, "threshold": 3,
               "exceedance": False, "first_exceed_s": None, "max_continuous_s": 0,
               "cumulative_s": 0, "phase": "none", "grid_complete": True}
        actions = {}
        for arm in ("u0", "a"):
            action = {"space_safe": True, "physical_effect": arm != "u0",
                      "J_person_s": 10., "facility_summary": [row]}
            cache = folder/"evaluation"/"measurements"/history["id"]/str(seed)/(arm+".json")
            if not cache.exists():
                write(cache, action)
            actions[arm] = probe.read(cache)
        return {"paired_preissue": True, "actions": actions}

    monkeypatch.setattr(probe.urban_native_controls, "branch_job", branch_job)
    monkeypatch.setattr(probe.urban_gate1, "run_trial", run_trial)
    monkeypatch.setattr(probe.urban_gate1, "verify_trial", verify_trial)
    monkeypatch.setattr(probe.scoring, "_score_group", score_group)
    args.stage = "register"
    probe.command(args, preset)
    args.stage = "run"
    assert probe.command(args, preset)["sealed_native_branches"] == 2
    args.stage, args.reference = "evaluate", tmp_path/"out/probe/registration.json"
    probe.command(args, preset)
    args.stage, args.reference = "verify", tmp_path/"out/probe/release.json"
    assert probe.command(args, preset)["verified"]
    report = probe.read(tmp_path/"out/probe/probe_report.json")
    assert report["states"][0]["actions"]["a"]["safe"] is True
    assert report["loo_coverage"] and not report["formal_benchmark_allowed"]
    report["states"][0]["actions"]["a"]["dJ"] = 100
    write(tmp_path/"out/probe/probe_report.json", report)
    with pytest.raises(ValueError, match="Changed calibration probe report"):
        probe.command(args, preset)
    args.stage = "plan"
    preset["probe_cases"][0]["history_id"] = "held"
    with pytest.raises(ValueError, match="calibration split"):
        probe.command(args, preset)
    preset["probe_cases"][0]["history_id"] = "h0"
    histories[0]["split"] = "validation"
    with pytest.raises(ValueError, match="calibration history"):
        probe.command(args, preset)


def test_probe_facility_summary_and_action_savings():
    from crowd_control_agent.analysis.facility_exceedance import facility_record
    from crowd_control_agent.experiments.calibration_v2_probe import facility_summary, summarize_group

    values = [0, 4, 4, 0, 5, 5, 5]
    row = facility_record("generic-facility", "count", values, 3, np.array(values) >= 3,
                          first_sample_s=10, fps=1, control_start_s=10, control_duration_s=2)
    assert row == {"facility": "generic-facility", "metric": "count", "value": 5., "threshold": 3.,
                   "exceedance": True, "first_exceed_s": 11., "max_continuous_s": 3.,
                   "cumulative_s": 5., "phase": "during_control", "grid_complete": True}
    measurement = {"facility_summary": [row]}
    assert facility_summary(measurement) == [row]
    baseline = {**measurement, "space_safe": False, "physical_effect": False, "J_person_s": 20.}
    treated = {**measurement, "space_safe": True, "physical_effect": True, "J_person_s": 22.}
    result = summarize_group({"actions": {"u0": baseline, "a": treated}})
    assert result["a"]["rescue"] is True and result["a"]["dJ"] == -2
    with pytest.raises(ValueError, match="Missing facility"):
        facility_summary({"facility_summary": [{"facility": "generic"}]})

def test_constrained_projection_falls_back_to_trust_constr_before_failing(monkeypatch):
    from scipy.optimize import OptimizeResult
    from crowd_control_agent.observations import urban_compatibility as compatibility

    real_minimize = compatibility.minimize
    methods = []
    def minimize(fun, x, **kwargs):
        methods.append(kwargs["method"])
        if kwargs["method"] == "SLSQP":
            # Deliberately return the feasible but nonoptimal starting witness.
            return OptimizeResult(x=x)
        return real_minimize(fun, x, **kwargs)

    monkeypatch.setattr(compatibility, "minimize", minimize)
    A = np.eye(4)
    x, value, lower, _ = _projection(A, np.full(4, 2.), np.ones((1, 4)),
                                      np.array([1.]), [(0., 1.)]*4)
    assert methods == ["SLSQP", "trust-constr"]
    np.testing.assert_allclose(x, np.full(4, .25), atol=1e-6)
    assert value == pytest.approx(12.25, abs=1e-6)
    assert lower == pytest.approx(value, abs=1e-6)
