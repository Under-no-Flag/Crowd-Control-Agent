import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from experiment_paper_b_baselines import load
from check_paper_b_boundary_projection import project
from paper_b_residual_search import _length_scaled_kernel, run_search
from run_paper_b_residual_boundary import CONFIG, batch_config, forecasts, frozen_kernel, grid


def test_queue_projection_has_a_physical_floor_and_preserves_exceedance():
    values = [-300, -180, -179.5, -1, 0, .5, 207]
    projected = [project(v,180) for v in values]
    assert projected == [-180,-180,-179.5,-1,0,.5,207]
    assert [v>0 for v in projected] == [v>0 for v in values]


def test_new_points_do_not_change_kernel_extent():
    old = [{"rates": [1, 2], "dwell_s": 0}, {"rates": [3, 2], "dwell_s": 4}]
    extra = [{"rates": [11, 3], "dwell_s": 30}]
    kernel = frozen_kernel(old, extra, .45)
    expected = _length_scaled_kernel({"a": [1, 2, 0], "b": [3, 2, 4]}, ["a", "b"], .45)
    assert np.allclose(kernel[:2,:2], expected)
    assert kernel[0,2] == pytest.approx(np.exp(-(5**2+1**2+7.5**2)/(2*.45**2)), abs=1e-100)


def test_three_orders_share_an_exact_ten_world_grid():
    spec = load(CONFIG)
    worlds = grid(spec)
    assert len({(tuple(w["rates"]), w["dwell_s"]) for w in worlds.values()}) == 10
    configs = [batch_config({"physical_config": {"seed": 123, "sentinel": 4}}, worlds, s)
               for s in spec["postcutoff_order_seeds"]]
    for cfg in configs:
        assert cfg.pop("postcutoff_order_seed") in spec["postcutoff_order_seeds"]
    assert configs[0] == configs[1] == configs[2]


def test_out_of_sample_prediction_keeps_trend_and_uses_only_old_samples(monkeypatch):
    original = {"u": {"rates": [3, 1], "dwell_s": 0}, "v": {"rates": [2, 2], "dwell_s": 3}}
    extra = {"new": {"rates": [3, 1], "dwell_s": 0}}
    features = {w: [*s["rates"], s["dwell_s"]] for w,s in original.items()}
    physical = {w: {"base": {"g": [41, 17], "J": 90}, "alt": {"g": [41, 17], "J": 110}} for w in original}
    def query(w, a, s):
        assert w in original
        return dict(g=[s, -s], J=100+(20 if a=="alt" else 0))
    fit = run_search(features, physical, ["base","alt"], [0,1,2], 6, query, initial_worlds=["u"])
    def queue(cfg, world, action):
        assert world == "new"
        return dict(g=[41, 17], J=90 if action=="base" else 110, pending=0)
    monkeypatch.setattr("run_paper_b_residual_boundary.predict_queue", queue)
    pred = forecasts(original, list(original), extra, ["base","alt"], fit, physical, {}, 10)
    assert pred["residual"]["new"]["alt"]["g"] == pytest.approx(fit["posterior"]["u"]["alt"]["g"])
    assert pred["residual"]["new"]["alt"]["dJ"] == pytest.approx(fit["posterior"]["u"]["alt"]["dJ"])
    assert pred["coarse"]["new"]["alt"] == {"g": [41, 17], "dJ": 20}
