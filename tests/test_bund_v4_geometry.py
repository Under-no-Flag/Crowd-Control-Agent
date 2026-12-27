"""Offline regression checks for the v2.041 Bund v4 model compiler."""
from itertools import combinations
import json
from math import dist
from pathlib import Path

import pytest
import shapely as s
from shapely.geometry import shape

from crowd_control_agent.cli import main
from crowd_control_agent.provenance import digest, read
from crowd_control_agent.simulation.waterfront import demand, geometry as g, geometry_v4 as v4

ROOT = Path(__file__).resolve().parents[1]
GEOMETRY = ROOT / "config/geometry"


@pytest.fixture(scope="module")
def scene():
    layout = read(GEOMETRY / "bund_behavior_layout.json")
    surfaces = read(GEOMETRY / "bund_v2041_surfaces.json")
    overlay = read(GEOMETRY / "bund_v2041_v4_overlay.json")
    base, original = g.compile_network(layout, surfaces, revision=4)
    before = digest(base)
    net, polys = v4.compile_network_v4(layout, surfaces, overlay)
    # Triangulation order depends on GEOS. Compare within the same runtime.
    assert before == digest(base) == digest(g.compile_network(layout, surfaces, revision=4)[0])
    return net, polys, overlay, original


def test_cutouts_and_surfaces(scene):
    net, polys, overlay, original = scene
    assert net["revision"] == "v4"
    assert net["v4_overlay_sha256"] == digest(overlay)
    hotel = overlay["peace_hotel_cutouts"]
    nj = polys[g.WEST]
    for polygon in (hotel["peace_hotel_north"], hotel["peace_hotel_south"],
                    *hotel["peace_hotel_annexes"].values()):
        assert nj.intersection(shape(polygon)).area == 0
    assert original[g.WEST].area - nj.area == pytest.approx(6444.995, abs=.01)
    floor = next(f for f in net["floors"] if f["name"] == g.WEST)
    assert floor == g.mesh(g.WEST, nj, g.LEVEL[g.WEST])
    assert net["area"] == {k: round(p.area, 2) for k, p in polys.items()}
    assert net["surface_resolutions"] == {
        k: "50cm" if k == g.WEST else "10cm" if k.startswith("BC_Ramp") else "20cm"
        for k in polys}


def test_crossings_and_bays(scene):
    net, _, overlay, _ = scene
    links = {r["name"]: r for r in net["connections"]}
    assert links.keys() == net["edges"].keys()
    assert "BC_ChenYiWestStair" not in links
    assert v4.CHANNEL_V4 == {**{k: v for k, v in demand.CHANNEL.items() if v != "CY"},
                             **{f"BC_ChenYiArc_{i}": f"CY{i}" for i in range(1, 6)}}

    def ramp(row, width, ends):
        link = links[row["name"]]
        edge = net["edges"][row["name"]]
        assert edge["ends"] == ends
        assert link["kind"] == "ramp"
        assert link["vertices"] == sum(link["explicit_goal_lines"], [])
        for line, key in zip(link["explicit_goal_lines"], "ab", strict=True):
            assert g.center(line) == pytest.approx(row[key])
            assert dist(*line) == pytest.approx(width)
        return s.MultiPoint([(x, z) for x, _, z in link["vertices"]]).convex_hull

    north, south = [ramp(r, 8, [g.WEST, g.EAST]) for r in overlay["crosswalks"]]
    bays = [ramp(r, 10.2, [g.EAST, g.LOW]) for r in overlay["chenyi_arcs"]]
    for row, z in zip(overlay["crosswalks"], (-24.98, 9.07), strict=True):
        assert row["b"] == [6.5, -1.17, z]
    assert round(north.distance(south), 2) == 25.65
    assert len(bays) == 5
    assert sum(net["edges"][r["name"]]["width"] for r in overlay["chenyi_arcs"]) == pytest.approx(51)
    assert all(a.distance(b) > .20 for a, b in combinations(bays, 2))
    assert all(a.distance(b) > 5 for a in bays for b in (north, south))


def test_goal_clearances(scene):
    net, polys, _, _ = scene
    for link in net["connections"]:
        name = link["name"]
        if name.startswith("Stair34"):
            continue
        minimum = .30 if name.startswith(("BC_CrossNanjing", "BC_ChenYiArc")) else .24
        for floor, line in zip(net["edges"][name]["ends"], link["explicit_goal_lines"], strict=True):
            for x, _, z in line:
                point = s.Point(x, z)
                assert polys[floor].contains(point)
                assert polys[floor].boundary.distance(point) >= minimum


def test_targets(scene):
    _, polys, overlay, original = scene
    targets = v4.targets_v4(polys, overlay)
    assert v4.OUTER_EXITS_V4 == ("WT_west", "WT_north", "WT_south", "WT_up_north", "WT_up_south")
    assert not set(targets).intersection({"WT_park", "WT_mid", "WT_gallery", "WT_bend", "WT_square", "WT_river"})
    assert set(targets) == set(v4.OUTER_EXITS_V4) | {
        f"WT_{side}{ch}" for ch in v4.CHANNEL_V4.values() for side in "ab"}
    old = demand.targets(original, revision=4)
    for ch in (*range(2, 11), "JN", "JW", "JS"):
        for side in "ab":
            name = f"WT_{side}{ch}"
            assert targets[name] == old[name]
    for key, z in (("aN", -21), ("aS", 12.8), ("bN", -25.4), ("bS", 8.8)):
        t = targets["WT_" + key]
        west = key.startswith("a")
        assert t["xyz"] == ([-18, -1.04, z] if west else [9.5, -1.17, z])
        assert t["half_xz"] == ([2.5, 3.5] if west else [1.5, 3])
    for spot in targets.values():
        x, y, z = spot["xyz"]
        dx, dz = spot.get("half_xz", [spot["radius"]] * 2)
        assert y == g.LEVEL[spot["floor"]]
        assert polys[spot["floor"]].covers(s.box(x-dx, z-dz, x+dx, z+dz))


def test_public_cameras(scene):
    cameras = scene[2]["public_cameras_v4"]
    fields = ("name", "axis", "line", "center", "half_width", "half_depth", "max_y")
    assert [tuple(cameras[key][f] for f in fields) for key in ("C1", "C2", "C3", "C4")] == [
        ("CrossNanjingNorth", 0, -1, -23.8, 5.5, 10.5, 0),
        ("CrossNanjingSouth", 0, -1, 10.2, 5.5, 10.5, 0),
        ("ChenYiPlaza", 0, 25.5, -1.5, 27.5, 6, 1),
        ("Stair05Foot", 1, 24, 45, 7, 5, 1),
    ]
    assert cameras["upper_visible_zones"] == {"V1": [-100, -50], "V2": [15, 75], "V3": [155, 215]}
    assert cameras["upper_blind_zones"] == {"B1": [-50, 15], "B2": [75, 155], "B3": [215, 300]}


def test_plan(capsys):
    main(["plan", "--workspace", str(ROOT), "--preset", "bund_v2041_v4_geometry"])
    report = json.loads(capsys.readouterr().out)
    assert report["revision"] == "v4" and report["track"] == "B"
    assert report["formal_benchmark_allowed"] is report["included_in_main_denominator"] is False
    assert (report["floors"], report["connectors"], report["targets"]) == (13, 38, 43)
    assert report["chenyi_total_width_m"] == 51 and report["crosswalk_clear_gap_m"] >= 25
    assert report["threads"] == 4
    assert Path(report["model"]) == ROOT / "native_banks/bund_v2041_v4_geometry/bund_v2041_v4.mm"
