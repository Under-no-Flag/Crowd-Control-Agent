"""Offline checks on the archived Bund v4 scene and Track B matrices."""
from collections import Counter
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np
import pytest
import shapely as sh
from shapely.geometry import shape

from crowd_control_agent.cli import main
from crowd_control_agent.experiments.waterfront import real_v4 as probe
from crowd_control_agent.provenance import digest, read
from crowd_control_agent.simulation.waterfront import geometry, geometry_v4, rules_v4

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def scene():
    cfg = read(ROOT / "config/experiments/presets/bund_r4_real_v4_l1.json")
    return probe.prepare(ROOT, cfg)


def test_population_and_prefix(scene):
    ctx, _ = scene
    hotel = shape(ctx.geometry["hotel"])
    fixed = set()
    for key, job in probe.jobs(ctx):
        rows = job["rows"]
        cell = ctx.histories[key.split("/")[0]]
        assert {r["goal"] for r in rows} <= set(geometry_v4.OUTER_EXITS_V4)
        assert all(not r["via"] for r in rows)
        xyz = np.asarray([r["xyz"] for r in rows])
        assert not sh.intersects_xy(hotel, xyz[:, 0], xyz[:, 2]).any()
        for surface in (geometry.WEST, geometry.LOW, geometry.UP):
            points = xyz[[r["floor"] == surface for r in rows]]
            assert sh.intersects_xy(ctx.geometry["polys"][surface], points[:, 0], points[:, 2]).all()
        viewers = [r for r in rows if r["kind"] == "upper"]
        assert all(r["at"] == 0 and r["release"] > 900 for r in viewers)
        assert {r["goal"] for r in viewers} == set(geometry_v4.OUTER_EXITS_V4)
        for r in viewers:
            assert probe.EXIT_SHARES_V4[r["group"][3:]][geometry_v4.OUTER_EXITS_V4.index(r["goal"])] > 0
        for prefix in ("east_up", "lo_up"):
            climbers = [r for r in rows if r["group"].startswith(prefix)]
            assert all(r["goal"] == ("WT_up_north" if r["group"].endswith("_n") else "WT_up_south")
                       for r in climbers)
        lower = Counter(r["group"] for r in rows if r["group"].startswith("lo_up"))
        assert lower["lo_up_s"] == cell["lower_to_upper_people"] // 2
        northern = cell["lower_to_upper_people"] - lower["lo_up_s"]
        for group, share in zip(("lo_up_n", "lo_up_s4", "lo_up_s7"), (.30, .30, .40)):
            assert abs(lower[group] - share * northern) <= 1
        before = [r for r in rows if r["kind"] != "upper" and r["at"] < 900]
        assert digest(before) == job["preissue_ground_digest"]
        if "preissue" not in cell:
            fixed.add(job["preissue_ground_digest"])
            assert Counter(r["goal"] for r in before if r["group"] == "east_pre") == {
                "WT_up_south": 36, "WT_up_north": 9, "WT_south": 12, "WT_north": 3}
        east = [r for r in rows if r["origin"] == "east" and r["at"] >= 900]
        assert len(east) == cell["eastbound_people"]
        assert max(r["at"] for r in east) < 900 + cell["crossing_window_s"] * 5
        counts = Counter(r["group"] for r in east)
        upper = int(len(east) * cell["eastbound_upper_share"])
        assert counts["east_lo"] == len(east) - upper
        for group, share in zip(("east_up_n", "east_up_s4", "east_up_s7"), (.30, .30, .40)):
            assert abs(counts[group] - share * upper) <= 1
    assert len(fixed) == 1


@pytest.mark.parametrize("aid", rules_v4.ACTIONS_V4)
def test_reachable_orders(scene, aid):
    ctx, screen = scene
    orders = ctx.geometry["orders"][aid]
    assert set(ctx.geometry["exit_portals"]) == set(geometry_v4.OUTER_EXITS_V4)
    assert len(ctx.geometry["guide_portals"]) == 15
    for key, item in screen["paths"].items():
        route = item["actions"][aid]["wait_permitted"]
        assert route["m"] > 0
        assert all(rules_v4.admission(aid, ch, d, 0) for ch, d, _ in route["crossings"])
        assert set(orders.get(key, [])) <= ctx.geometry["guide_portals"].keys()
        if any(not rules_v4.admission(aid, ch, d, 0) for ch, d, _ in item["open"]["crossings"]):
            assert orders[key]
        if "WG_a3" in orders.get(key, []):
            assert [(ch, side) for ch, side, _ in route["crossings"] if ch == "3"] == [("3", 0)]
    for bay in ("V1", "B1"):
        key = f"up_{bay}>WT_north"
        if aid in ("u2", "u4"):
            assert orders[key] == ["WG_b3"]
            assert [(ch, d) for ch, d, _ in screen["paths"][key]["actions"][aid]["wait_permitted"]["crossings"]] == [("3", 1)]
    down = aid in ("u3", "u5")
    directional = aid not in ("u0", "u1")
    assert orders["east_pre>WT_up_north"] == (["WG_a3", "WG_b3"] if down else ["WG_a4", "WG_b4"])
    assert orders.get("east_pre>WT_up_south") == (["WG_a7", "WG_b7"] if directional else None)
    for group, ch in (("up_s4", "5" if not directional else "7" if down else "4"),
                      ("up_s7", "7" if directional else "5"),
                      ("up_n", "3" if down else "4")):
        for source in ("east", "lo"):
            key = source + "_" + group + (">WT_up_north" if group == "up_n" else ">WT_up_south")
            route = screen["paths"][key]["actions"][aid]["wait_permitted"]
            channels = [(c, side) for c, side, _ in route["crossings"]]
            assert channels[-1] == (ch, 0)
            assert ("BC_CrossBeijing", 0) not in channels
            if source == "east" and ch in ("3", "4"):
                assert channels == [("N", 0), ("CY1", 0), (ch, 0)]
            if ch == "3":
                assert orders[key] == (["WG_bCY1"] if source == "east" else []) + ["WG_a3", "WG_b3"]
            else:
                assert orders[key] == ["WG_a" + ch, "WG_b" + ch]
    assert orders.get("lo_up_s>WT_up_south") == (["WG_a7", "WG_b7"] if directional else None)
    for bay in ("B2", "V3", "B3"):
        assert orders.get(f"up_{bay}>WT_west") == (["WG_b6", "WG_a6"] if directional else None)
    for bay in ("V1", "B1"):
        expected = ["WG_b5", "WG_a5"] if aid in ("u2", "u4") else None
        assert orders.get(f"up_{bay}>WT_west") == expected


@pytest.mark.parametrize("source", ["east", "lo"])
def test_natural_upper_cycle(scene, source):
    ctx, screen = scene
    # Use a complete cycle from the actual roster, excluding southern starters.
    rows = max(ctx.rosters.values(), key=len)
    cycle = [r for r in rows if r["group"].startswith(source + "_up_")
             and r["group"] != "lo_up_s"][:20]
    assert Counter(r["group"] for r in cycle) == {
        source + "_up_n": 6, source + "_up_s4": 6, source + "_up_s7": 8}
    routes = [screen["paths"][r["group"] + ">" + r["goal"]]["actions"] for r in cycle]
    for row, actions in zip(cycle, routes, strict=True):
        if row["goal"] == "WT_up_south":
            crossings = actions["u0"]["wait_permitted"]["crossings"]
            assert [ch for ch, _, _ in crossings if ch.isdigit()] == ["5"]
    assert sum(a["u3"]["extra_m"] for a in routes) / len(routes) > 5
    if source == "east":
        for aid, north in (("u0", 6), ("u2", 12), ("u3", 6)):
            counts = Counter(ch for a in routes for ch, _, _ in a[aid]["wait_permitted"]["crossings"]
                             if ch in ("N", "S"))
            assert counts == {"N": north, "S": 20 - north}


def test_lower_exit_detours(scene):
    ctx, _ = scene
    geo = ctx.geometry
    rows = [r for roster in ctx.rosters.values() for r in roster
            if r["group"] in ("up_V1", "up_B1", "up_V2", "up_B2")]
    # Include the zero-share southern destinations without changing real rosters.
    samples = [dict(r, goal=goal) for r in rows for goal in ("WT_north", "WT_south")]
    routes, orders, _ = probe._screen_v4(geo["net"], geo["polys"], geo["targets"], samples)
    assert len(routes) == 8
    for key, item in routes.items():
        for aid in rules_v4.ACTIONS_V4:
            crossings = item["actions"][aid]["wait_permitted"]["crossings"]
            assert all(rules_v4.admission(aid, ch, d, 0) for ch, d, _ in crossings)
            descents = [(ch, d) for ch, d, _ in crossings if ch.isdigit()]
            assert len(descents) == 1 and descents[0][1] == 1
            turns = orders[aid].get(key, [])
            assert "WG_a3" not in turns
            if any(not rules_v4.admission(aid, ch, d, 0) for ch, d, _ in item["open"]["crossings"]):
                assert turns[0] == "WG_b" + descents[0][0]


def test_gates_and_cy_reporting():
    ends = [(ch, side) for name, ch in geometry_v4.CHANNEL_V4.items() for side in (0, 1)
            if rules_v4.controlled(ch, name, side)]
    assert len(ends) == 16 and not any(ch.startswith("CY") for ch, _ in ends)
    for aid, green in zip(rules_v4.ACTIONS_V4, (30, 20, 30, 30, 20, 20), strict=True):
        for ch in "NS":
            for side in (0, 1):
                for second in range(600):
                    assert rules_v4.admission(aid, ch, side, second) == (second % 60 < green)
                assert rules_v4.admission(aid, ch, side, -1)
                assert rules_v4.admission(aid, ch, side, 630)
        for ch in "4567":
            sides = [s for s in (0, 1) if rules_v4.admission(aid, ch, s, 599)]
            if aid in ("u0", "u1"):
                assert sides == [0, 1]
            elif ch == "7" or (ch == "4" and aid in ("u2", "u4")):
                assert sides == [0]
            else:
                assert sides == [1]
    events = [(i, f"CY{i}", i%2, t, t+4) for i, t in enumerate([0, 299, 300, 2999, 3000], 1)]
    assert probe._cy_metrics(events, 600) == {"CY_total_600s": 4, "CY_peak_60s": 2}


@pytest.mark.parametrize("aid", rules_v4.ACTIONS_V4)
def test_effectiveness(aid):
    def effective(counts, closed=False, budget=3):
        cfg = dict(resource_units=probe.UNITS, resource_budget=budget, controls_s=600)
        return probe._effective_v4(aid, {"control_counts": counts}, [], {"closed": closed}, cfg)

    assert effective({}) == (aid == "u0")
    for key in ("N0", "N1", "S0", "S1"):
        assert effective({key: 1}) == (aid in ("u0", "u1"))
    assert effective({"51": 1}) == (aid in ("u0", "u2", "u3"))
    for stair, actions in (("40", ("u2", "u4")), ("41", ("u3", "u5"))):
        assert effective({stair: 1, "N0": 1}) == (aid in ("u0", "u1", *actions))
    if aid != "u0":
        both = {"S1": 1, "70": 1}
        assert effective(both, budget=probe.UNITS[aid])
        assert not effective(both, closed=True)
        assert not effective(both, budget=probe.UNITS[aid] - 1)


@pytest.mark.parametrize("level,cells", [(0, 2), (1, 3), ("1b", 5), (2, 5), ("2b", 3), (3, 4)])
def test_cli_plan(level, cells, capsys):
    main(["plan", "--workspace", str(ROOT), "--preset", f"bund_r4_real_v4_l{level}",
          "--out", str(ROOT / f"v4l{level}")])
    info = json.loads(capsys.readouterr().out)
    assert info["max_native_path"] < 185
    assert info["cells"] == cells and info["branches"] == cells * 6
    assert (info["actions"], info["seeds"]) == (6, 1)
    assert info["public_cameras"] == 7
    assert (info["workers"], info["simulation_threads"]) == ((24, 1) if sys.platform == "linux" else (1, 4))


def test_camera_packet_and_hotel_filter(scene):
    with TemporaryDirectory() as directory:
        _check_camera_samples(scene, Path(directory))


def _check_camera_samples(scene, tmp_path):
    ctx, _ = scene
    _, job = next(probe.jobs(ctx))
    probe.write(tmp_path / "gate1_receipt.json", dict(success=True, issues=[]))
    # Two seconds at 5 Hz. Eight line crossings, three visible and three blind viewers.
    positions = [(-1, -1, -23.8), (-1, -1, 10.2), (45, .13, 24)]
    positions += [(25.5, .13, ctx.geometry["net"]["edges"][name]["centers"][1][2])
                  for name in geometry_v4.ARCS]
    positions += [(60, 3.108, z) for z in (-80, 0, 30, 100, 175, 250)]
    data = np.zeros((2, len(positions)), dtype=probe.b.measures.SAMPLES)
    data["idx"] = np.arange(len(positions))
    data["frame"] = [[4], [9]]
    for i, (x, y, z) in enumerate(positions):
        data["x"][:, i], data["y"][:, i], data["z"][:, i] = x, y, z
        if i < 8:
            data["z" if i == 2 else "x"][:, i] += [-1, 1]
    data.tofile(tmp_path / "samples.bin")
    (tmp_path / "frames.csv").write_text("frame,due,born,exits,outside,live,dwell\n" +
        "".join(f"{k},14,14,0,0,14,6\n" for k in range(10)))
    (tmp_path / "events.csv").write_text("frame,index,event,agent,detail\n" +
        "".join(f"0,{i},in,{i},test\n" for i in range(14)))
    packet = probe.extract_public_packet_v4(tmp_path, dict(job, prefix=2), {"sample_period_s": 2})
    assert len(packet["observations"]) == 7
    assert probe._camera_means(packet, job["cameras"]) == {
        "C1": 1, "C2": 1, "C3": 5, "C4": 1, "Upper_V1": 1, "Upper_V2": 1, "Upper_V3": 1}
    assert probe._peace_hotel_hits(tmp_path, job["hotel"]) == 0
    point = shape(job["hotel"]).representative_point()
    data["x"][:, 0], data["z"][:, 0] = point.x, point.y
    data["y"][1, 0] = 3.108
    data.tofile(tmp_path / "samples.bin")
    assert probe._peace_hotel_hits(tmp_path, job["hotel"]) == 1


def test_shared_facility_schema(scene):
    ctx, _ = scene
    _, job = next(probe.jobs(ctx))
    cfg = dict(ctx.adapter.capacity, episode_timing=True)
    samples = np.zeros(0, dtype=probe.b.measures.SAMPLES)
    empty = np.zeros(0, dtype=int)
    names = set(job["edges"]) | {name for edge in job["edges"].values() for name in edge["ends"]}
    ids = {name: i for i, name in enumerate(sorted(names), 1)}
    queues, _ = probe.b.measures.queue_metrics(samples, empty, empty, empty, ids, job, cfg)
    assert len(queues) == 16
    surface = {name: dict(sustained=0) for name in cfg["grid_surfaces"]}
    rows = probe.b._facility_rows(job, [], dict(queues=queues, surface=surface), cfg)
    assert len(rows) == 31
    assert not any(row["facility"].startswith("CY") for row in rows)
