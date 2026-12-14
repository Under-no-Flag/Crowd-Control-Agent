"""Unit tests for the unified multi-scene Track A engine (Fuzimiao, LKF, Bund R4)."""

from pathlib import Path
from types import SimpleNamespace
import numpy as np

from crowd_control_agent.experiments.track_a import bund as ta_bund
from crowd_control_agent.experiments.track_a import common as ta_common
from crowd_control_agent.experiments.track_a import fuzimiao as ta_fzm
from crowd_control_agent.experiments.track_a import lkf as ta_lkf
from crowd_control_agent.provenance import digest, read
from crowd_control_agent.simulation import lkf_control_geometry, lkf_scene

ROOT = Path(__file__).resolve().parents[1]


def _args(preset_id: str, stage: str = "plan"):
    return SimpleNamespace(workspace=ROOT, out=ROOT / "native_banks", preset=preset_id, stage=stage, workers=2)


def test_fuzimiao_track_a_plan_and_5d_causality():
    preset = read(ROOT / "config/experiments/presets/fzm_ta_p1.json")
    out = ta_common.command(_args("fzm_ta_p1"), preset)
    assert out["calibration_histories"] == 10
    assert out["total_prefixes"] == 40
    assert out["longest_mmdb_path"] < 185
    assert out["route_audit_ok"] is True

    # Verify square_residual_dwell_s is strictly blind before issue_s=300s (0 pre-issue sensitivity)
    scene = read(ROOT / preset["scene_config"])
    geometry = read(ROOT / scene["geometry"])
    doc = read(ROOT / preset["histories_file"])
    h0 = doc["histories"][0]
    s1 = {
        "square_blind_stock_people": 64.0,
        "square_residual_dwell_s": 80.0,
        "crossing_people_min": 42.0,
        "south_share": 0.50,
        "perimeter_secondary_multiplier": 1.0,
    }
    s2 = {**s1, "square_residual_dwell_s": 220.0}
    p1 = ta_fzm.population_track_a(scene, geometry, h0, s1, h0["search_seeds"][0], prefix_only=True)
    p2 = ta_fzm.population_track_a(scene, geometry, h0, s2, h0["search_seeds"][0], prefix_only=True)
    assert digest(p1["roster"]) == digest(p2["roster"])
    assert p1["resident_release_frames"] != p2["resident_release_frames"]

    # Verify all initial residents sit on floor_square_inner with >=0.70m spacing and legal u0..u5 exits
    init_rows = [r for r in p1["roster"] if r["initial"]]
    assert len(init_rows) == 64
    assert all(r["destination"] in ("south_outer", "wuyi_outer", "west_outer") for r in init_rows)
    coords = np.array([r["position"][:2] for r in init_rows])
    diffs = coords[:, None, :] - coords[None, :, :]
    dists = np.linalg.norm(diffs, axis=-1) + np.eye(len(coords)) * 10.0
    assert dists.min() >= 0.70 - 1e-6


def test_lkf_track_a_plan_and_5d_causality():
    preset = read(ROOT / "config/experiments/presets/lkf_ta_p1.json")
    out = ta_common.command(_args("lkf_ta_p1"), preset)
    assert out["calibration_histories"] == 10
    assert out["total_prefixes"] == 40
    assert out["longest_mmdb_path"] < 185
    assert out["route_audit_ok"] is True

    # Verify core_residual_dwell_s is strictly blind before issue_s=180s
    scene = read(ROOT / preset["scene_config"])
    geo = read(ROOT / scene["geometry"])
    layout = lkf_control_geometry.compile_layout(geo, read(ROOT / preset["layout_config"]))
    _, routes = lkf_scene.validate_network(scene, geo, layout)
    limits = lkf_scene.stop_limits(scene, routes)
    h0 = read(ROOT / preset["histories_file"])["histories"][0]
    s1 = {
        "core_stock_people": 24,
        "core_residual_dwell_s": 20.0,
        "entry_surge_multiplier": 1.0,
        "uphill_lkf_share": 0.50,
        "queen_lateral_multiplier": 1.0,
    }
    s2 = {**s1, "core_residual_dwell_s": 85.0}
    p1 = ta_lkf.population_track_a(scene, layout, h0, s1, h0["search_seeds"][0], limits, prefix_only=True)
    p2 = ta_lkf.population_track_a(scene, layout, h0, s2, h0["search_seeds"][0], limits, prefix_only=True)
    assert digest(p1["roster"]) == digest(p2["roster"])
    assert p1["resident_release_frames"] != p2["resident_release_frames"]


def test_bund_r4_track_a_ood_and_phase_2d_plans():
    for pid, expected_mode in (
        ("bund_ta_p1", "prefix_calibration"),
        ("bund_ta_val", "track_a_bank"),
        ("bund_r4_ood", "ood_6stair"),
        ("bund_r4_ph2d", "phase_2d"),
    ):
        preset = read(ROOT / f"config/experiments/presets/{pid}.json")
        out = ta_common.command(_args(pid), preset)
        assert out["stage_mode"] == expected_mode
        assert out["longest_mmdb_path"] < 185
        assert out["retain_transient_native"] is False
        if pid == "bund_r4_ood":
            assert out["ood_histories"] == 12
            assert out["all_detours_connected"] is True
            assert out["closed_stairs_verified"] == ["Stair05", "Stair06", "Stair08"]
        if pid == "bund_r4_ph2d":
            assert out["grid_shape"] == [13, 15]
            assert out["total_branches"] == 585


def test_shared_prefix_identifiability_and_loo_audit():
    """Synthetic 4-camera 5D linear-Gaussian packets pass Gate 4 identifiability (rank>=3, zero<=1, disc<=0.80)."""
    rng = np.random.default_rng(12345)
    bounds = {
        "stock": [16.0, 128.0],
        "dwell": [60.0, 260.0],
        "load": [24.0, 200.0],
        "share": [0.35, 0.75],
        "secondary": [0.60, 1.50],
    }
    cameras = ("cam_west", "cam_bridge", "cam_north", "cam_east")
    issue_s = 180
    records = []
    forecasts = {}
    for hi in range(10):
        hid = f"h{hi:02d}"
        load = 35.0 + 16.0 * hi
        share = 0.42 + 0.03 * (hi % 5)
        sec = 0.75 + 0.07 * (hi % 6)
        forecasts[hid] = {
            "stock": {"point": 64.0, "range": [16.0, 128.0]},
            "dwell": {"point": 140.0, "range": [60.0, 260.0]},
            "load": {"point": load, "range": [max(24.0, load - 20.0), min(200.0, load + 20.0)]},
            "share": {"point": share, "range": [max(0.35, share - 0.1), min(0.75, share + 0.1)]},
            "secondary": {"point": sec, "range": [max(0.60, sec - 0.2), min(1.50, sec + 0.2)]},
        }
        hist_bias = rng.normal(0.0, 0.4, size=4)
        for stock in (32.0, 108.0):
            for rep in range(2):
                seed = 5000 + hi * 10 + int(stock) + rep
                state = {"stock": stock, "dwell": 140.0, "load": load, "share": share, "secondary": sec}
                obs = []
                for t in range(15, issue_s + 1, 15):
                    # 4 independent linear camera responses across 4 observable dims; dwell has exact 0 slope
                    vals = [
                        max(1.0, 0.14 * load + 28.0 * share + 0.10 * stock + hist_bias[0] + rng.normal(0, 0.5)),
                        max(1.0, 0.14 * load + 28.0 * (1.0 - share) + hist_bias[1] + rng.normal(0, 0.5)),
                        max(1.0, 8.0 * sec + 0.06 * stock + hist_bias[2] + rng.normal(0, 0.4)),
                        max(1.0, 7.0 * sec + hist_bias[3] + rng.normal(0, 0.4)),
                    ]
                    for cam, v in zip(cameras, vals):
                        obs.append({
                            "camera": cam,
                            "observed_at": t,
                            "available_at": t,
                            "occupancy_people": round(v * 0.4, 2),
                            "forward_crossings_people": round(v, 2),
                            "reverse_crossings_people": round(v * 0.3, 2),
                        })
                records.append({
                    "history": hid,
                    "seed": seed,
                    "state": state,
                    "packet": {"issue_time": issue_s, "observations": obs},
                })
    audit = ta_common.fit_and_audit_prefixes(
        records,
        issue_s=issue_s,
        bounds=bounds,
        forecasts=forecasts,
        stock_feature="stock",
        ridge=1e-4,
        disc_shrinkage=0.25,
        pool_size=32,
    )
    assert audit["identifiability_passed"] is True
    assert audit["identifiability"]["effective_rank"] >= 3
    assert len(audit["identifiability"]["zero_sensitivity_dims"]) == 1
    assert audit["identifiability"]["discrepancy_trace_share"] <= 0.80
    assert audit["loo_nonempty_rate"] >= 0.95
    assert audit["loo_coverage_rate"] >= 0.70
