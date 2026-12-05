import numpy as np
import pytest

from crowd_control_agent.evaluation.urban_compatibility_projection import project_operator, project_readings
from crowd_control_agent.evaluation.urban_prefix_calibration import STOCK, audit, fit, summarize
from crowd_control_agent.evaluation.prefix_noise_calibration import models, paired_errors, summarize_metrics


BOUNDS = {STOCK: [12, 150], "north_residual_dwell_s": [15, 150], "station_pulse_people": [20, 120],
          "station_share_to_north_west": [.3, .85], "south_horizontal_rate_multiplier": [.65, 1.45]}


def reading(camera, observed, available, people):
    return dict(camera=camera, observed_at=observed, available_at=available, occupancy_people=people,
                forward_crossings_people=people, reverse_crossings_people=0)


def test_prefix_summaries_ignore_late_counts_and_preserve_a_zero_channel():
    packet = {"issue_time": 180, "observations": [reading("a", 176, 179, 5), reading("b", 176, 178, 0)]}
    expected = summarize(packet, 180, noise=.15, seed=8)
    packet["observations"].append(reading("a", 178, 181, 9999))
    assert summarize(packet, 180, noise=.15, seed=8) == expected
    assert all(row["channel"].startswith("a/") for row in summarize(packet, 180, dropout="b"))
    assert any(row["channel"].startswith("b/") and row["value"] == 0 for row in expected)


def test_covariance_and_forecast_pool_keep_future_coordinates_unobservable():
    records = []
    forecast = {"station_pulse_people": {"range": [25, 95]}, "station_share_to_north_west": {"range": [.4, .7]},
                "south_lateral_people_min": {"Q1": {"point": 50, "range": [35, 65]}}}
    state = {"north_residual_dwell_s": 75, "station_pulse_people": 50,
             "station_share_to_north_west": .5, "south_horizontal_rate_multiplier": 1.0}
    forecasts = {}
    for history in range(4):
        name = f"cal-{history}"
        forecasts[name] = forecast
        for stock in (30, 90):
            for order in range(2):
                packet = {"issue_time": 180, "observations": [reading("south", 176, 178, history + order + stock / 10),
                                                               reading("mouth", 176, 179, history + order)]}
                records.append({"history": name, "packet": packet, "state": {**state, STOCK: stock},
                                "seed": 100 * history + order})
    calibration = fit(records, 180, BOUNDS)
    index = list(calibration["feature_bounds"]).index(STOCK)
    response = np.array(calibration["response"])
    assert np.any(response[:, index]) and np.count_nonzero(np.delete(response, index, axis=1)) == 0
    cases, pools = audit(records, 180, BOUNDS, forecasts)
    assert len(cases) == len(records) * 9 and set(pools) == set(forecasts)
    assert all(len(pool["worlds"]) == 96 for pool in pools.values())
    assert all(25 <= world["state"]["station_pulse_people"] <= 95 for pool in pools.values() for world in pool["worlds"])


def test_whole_prefix_uses_the_same_covariance_projection_and_keeps_dropped_channels_missing():
    obs = [{"channel": f"south/{minute}/{stat}", "observed_at": 180} for minute in range(2)
           for stat in ("occupancy_people", "forward_crossings_people")]
    calibration = {"observables": obs, "offset": [2, 3, 4, 5], "response": [[0]] * 4,
                   "covariance": {"observation": np.eye(4).tolist()}}
    projected, matrix = project_operator(calibration)
    rows = [{**row, "available_at": 180, "value": rate} for row, rate in zip(obs, (2, 0, 4, 5), strict=True)]
    readings = project_readings(rows, calibration, projected, matrix, 180)
    assert {row["channel"]: row["value"] for row in readings} == {
        "south/forward_crossings_people": 5, "south/occupancy_people": 3}
    assert projected["offset"] == [8, 3]
    assert projected["covariance"]["observation"] == [[2, 0], [0, .5]]
    assert project_readings([], calibration, projected, matrix, 180) == []


def test_projection_masks_late_or_missing_constituent_without_zero_filling():
    obs = [{"channel": f"fixture/{i}/occupancy_people", "observed_at": t}
           for i, t in enumerate((3, 6))] + [{"channel": "other/0/occupancy_people", "observed_at": 5}]
    calibration = {"observables": obs, "offset": [0] * 3, "response": [[0]] * 3,
                   "covariance": {"observation": np.eye(3).tolist()}}
    projected, matrix = project_operator(calibration)
    rows = [{**row, "available_at": row["observed_at"], "value": 0} for row in obs]
    rows[1]["available_at"] = 11
    assert project_readings(rows, calibration, projected, matrix, 10) == [
        {"channel": "other/occupancy_people", "observed_at": 5, "available_at": 10, "value": 0.0}]
    rows[1].update(available_at=6, value=None)
    assert len(project_readings(rows, calibration, projected, matrix, 10)) == 1
    rows[1]["value"] = 4
    result = project_readings(rows, calibration, projected, matrix, 10)
    assert result[0] == {"channel": "fixture/occupancy_people", "observed_at": 6,
                         "available_at": 10, "value": 2.0}
    with pytest.raises(ValueError, match="Duplicate"):
        project_readings(rows + [dict(rows[0])], calibration, projected, matrix, 10)


def test_projection_keeps_distinct_observation_times_of_same_channel():
    obs = [{"channel": "fixture/0/occupancy_people", "observed_at": t} for t in (3, 6)]
    calibration = {"observables": obs, "offset": [0, 0], "response": [[0], [0]],
                   "covariance": {"observation": np.eye(2).tolist()}}
    projected, matrix = project_operator(calibration)
    readings = [{**row, "available_at": row["observed_at"], "value": value}
                for row, value in zip(obs, (2, 6), strict=True)]
    assert project_readings(readings, calibration, projected, matrix, 10)[0]["value"] == 4.0


def test_noise_fit_excludes_entire_history_and_only_replaces_measurement_covariance():
    records = []
    for h in range(4):
        for stock in (30, 90):
            for i in range(2):
                packet = {"issue_time": 180, "observations": [reading("a", 177, 179, h + i + stock)]}
                records.append({"history": str(h), "state": {STOCK: stock}, "seed": 100*h + i, "packet": packet})
    settings = {"decision_noise_information": "unknown_equal_mixture", "training_noise_levels": [0, .15, .25],
                "perturbation_repeats": 8, "measurement_seed": 123}
    errors = paired_errors(records, 180, settings)
    training = [r for r in records if r["history"] != "0"]
    snapshot = models(training, errors, 180, BOUNDS)
    errors["0"] = [np.full_like(e, 1e8) for e in errors["0"]]
    _, _, pair, rms = models(training, errors, 180, BOUNDS)
    assert pair == snapshot[2] and rms == snapshot[3] and all(v == 0 for v in rms[0])
    original, calibrated = pair["original"], pair["calibrated"]
    for key in ("response", "offset", "history_ids"):
        assert original[key] == calibrated[key]
    assert original["history_ids"] == ["1", "2", "3"]
    for key in ("discrepancy", "simulation"):
        assert original["covariance"][key] == calibrated["covariance"][key]
    assert original["covariance"]["observation"] != calibrated["covariance"]["observation"]


def test_comparison_uses_common_nonempty_spans_and_records_both_discordant_directions():
    empty = {"size": 0, "full": False, "width": None, "pass": False}
    small = {"size": 96, "full": True, "width": 10, "pass": True}
    large = {**small, "width": 40}
    result = summarize_metrics([{"original": empty, "calibrated": large},
                                {"original": small, "calibrated": {**large, "pass": False}}])
    assert result["gained"] == result["lost"] == result["common_nonempty"] == 1
    assert result["original"]["mean_stock_span_common_people"] == 10
    assert result["calibrated"]["mean_stock_span_common_people"] == 40
