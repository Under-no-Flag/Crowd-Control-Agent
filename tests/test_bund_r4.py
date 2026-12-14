"""Offline geometric, demand, F-K 5m grid, and preset tests for Bund v2.041 R4."""

from pathlib import Path
import shapely as s
from shapely.geometry import Point, Polygon

from crowd_control_agent.evaluation.waterfront import measures
from crowd_control_agent.provenance import digest, read, sha
from crowd_control_agent.simulation.waterfront import demand, geometry

ROOT = Path(__file__).resolve().parents[1]


def _sources():
    return [
        read(ROOT / "config/geometry/bund_behavior_layout.json"),
        read(ROOT / "config/geometry/bund_v2041_surfaces.json"),
    ]


def test_r1_digest_invariance():
    """R4 additions must leave legacy R1 network and target digests untouched."""
    layout, overlay = _sources()
    net1, polys1 = geometry.compile_network(layout, overlay)
    net1_explicit, polys1_explicit = geometry.compile_network(layout, overlay, revision=1)
    assert digest(net1) == digest(net1_explicit)
    assert digest(demand.targets(polys1)) == digest(demand.targets(polys1_explicit, revision=1))
    assert "surface_resolutions" not in net1


def test_r4_zero_overlap_and_clearance_guarantees():
    """R4 fixes RiverRoad seam pinch, Jinniu stair widths/clearances, and portal-connector overlaps."""
    layout, overlay = _sources()
    net4, polys4 = geometry.compile_network(layout, overlay, revision=4)

    # Check fine navmesh surface resolutions
    res = net4["surface_resolutions"]
    assert res["NJ_Ground"] == "50cm"
    for name in ("RiverRoad", "LowerPromenade", "MainPlatform", "Landing09", "PromenadeSouth"):
        assert res[name] == "20cm"
    for mid in ("BC_Ramp07Mid1", "BC_Ramp07Mid2", "BC_Ramp10Mid1", "BC_Ramp10Mid2"):
        assert res[mid] == "10cm"

    # Check apron clearance between Nanjing crossing ramps and ChenYi West Stair (>= 4.0 m)
    conns = {c["name"]: c for c in net4["connections"]}
    cpolys = {
        name: Polygon([(c["vertices"][i][0], c["vertices"][i][2]) for i in (0, 1, 3, 2)])
        for name, c in conns.items()
    }
    assert cpolys["BC_CrossNanjingNorth"].distance(cpolys["BC_ChenYiWestStair"]) >= 4.0
    assert cpolys["BC_CrossNanjingSouth"].distance(cpolys["BC_ChenYiWestStair"]) >= 4.0

    # Widened Jinniu stairs
    assert net4["edges"]["JN_North"]["width"] >= 7.99
    assert net4["edges"]["JN_West"]["width"] >= 9.99
    assert net4["edges"]["JN_South"]["width"] >= 11.99

    # Zero pairwise connector overlaps across all 34 connectors
    names = sorted(cpolys)
    for i, a in enumerate(names):
        for b in names[i + 1 :]:
            assert cpolys[a].intersection(cpolys[b]).area < 0.01, f"Connector overlap {a} x {b}"

    # Zero same-elevation portal-connector overlaps and all portals cover floor
    tgs = demand.targets(polys4, revision=4)
    assert tgs["WT_aJS"]["xyz"][2] > 420.0  # south of widened JN_South
    assert tgs["WT_aJS"]["half_xz"] == [2.5, 1.5]
    for k, spot in tgs.items():
        x, y, z = spot["xyz"]
        dx, dz = spot.get("half_xz", (spot["radius"], spot["radius"]))
        box = s.box(x - dx, z - dz, x + dx, z + dz)
        assert polys4[spot["floor"]].covers(box)
        for cname, cp in cpolys.items():
            cy = [v[1] for v in conns[cname]["vertices"]]
            if min(cy) - 0.3 <= y <= max(cy) + 0.3:
                assert not box.intersects(cp), f"Portal {k} overlaps connector {cname}"

    # Every non-Stair34 connector endpoint inside floor with >= 0.24 m clearance
    for name, c in conns.items():
        if name.startswith("Stair34"):
            continue
        for line, fname in zip(c["explicit_goal_lines"], net4["edges"][name]["ends"]):
            poly = polys4[fname]
            for pt in line:
                ep = Point(pt[0], pt[2])
                assert poly.contains(ep) and poly.boundary.distance(ep) >= 0.24


def test_r4_frozen_model_and_presets():
    """Frozen models/bund/bund_v2041_r4.mm matches wctp2_r4 preset SHA."""
    model = ROOT / "models/bund/bund_v2041_r4.mm"
    preset = read(ROOT / "config/experiments/presets/wctp2_r4.json")
    assert model.is_file()
    assert sha(model) == preset["model_sha256"]
    assert len(preset["worlds"]) == 32
    assert len(preset["actions"]) == 6
    assert preset["retain_transient_native"] is False
    assert preset["formal_benchmark_allowed"] is False
    assert preset["included_in_main_denominator"] is False


def test_fk_5m_grid_metrics():
    """F-K upper-deck 5m x 5m grid reports accurate peak count and sustained bad cells."""
    import numpy as np

    rows = []
    for sec in range(10, 16):
        for i in range(10):
            # Inside zone F (z in [-78.3, 40.4)), all in same 5m x 5m cell [50,55) x [10,15)
            rows.append((sec * 5 + 4, i, 52.0 + 0.1 * i, 3.108, 12.0 + 0.1 * (i % 3), 0.25, 0))
    sample = np.array(rows, dtype=measures.SAMPLES)
    upper = np.ones(len(sample), dtype=bool)
    sec = (sample["frame"] + 1) // 5
    cfg = {
        "platform_cell_m": 5.0,
        "slow_m_s": 0.5,
        "platform_density_per_m2": 0.35,  # 5*5*0.35 = 8.75 < 10
        "platform_slow_fraction": 0.5,
    }
    out = measures.fk_grid_metrics(sample, upper, sec, cfg)
    assert out["cell_m"] == 5.0
    assert out["peak"] == 10
    assert out["sustained"] == 6
    assert set(out["by_zone"]) == {"F", "G", "H", "I", "J", "K"}
    assert out["by_zone"]["F"]["peak"] == 10
    assert out["by_zone"]["F"]["sustained"] == 6
    assert out["by_zone"]["H"]["peak"] == 0
