"""No native simulation is launched by these LKF adapter tests."""

import ast
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from shapely.geometry import LineString, Point, Polygon, shape
from shapely.ops import unary_union

from crowd_control_agent.cli import main
from crowd_control_agent.evaluation import lkf_replay
from crowd_control_agent.evaluation.urban_oracle_v2 import validate_facility_exceedance_summary
from crowd_control_agent.experiments import lkf_track_b as lkf, track_b_regime_probe as probe
from crowd_control_agent.provenance import digest, read, sha, write
from crowd_control_agent.provenance.legacy_urban import legacy_sources
from crowd_control_agent.simulation import lkf_control_geometry as geometry, lkf_scene as roster
from crowd_control_agent.simulation import lkf_gate2_native as native
from crowd_control_agent.simulation.lkf_gate1_sdk import (
    configure_reserve, on_frontage, route_waypoints, routing_phase, set_route_tasks, trace,
)
from crowd_control_agent.simulation.urban_geometry import compile_scene

ROOT = Path(__file__).resolve().parents[1]
SETTINGS = ROOT / "config/experiments"
GATE2 = "paper_b_lkf_gate2_smoke"
R1 = "paper_b_lkf_track_b_r1"


@pytest.mark.parametrize(("worker_name", "environment_key", "mode"), [
    ("lkf_control_geometry_sdk.py", "CROWD_CONTROL_LKF_GEOMETRY", "build"),
    ("lkf_gate1_sdk.py", "CROWD_CONTROL_LKF_GATE1", "gate1"),
])
def test_lkf_sdk_bootstraps_as_console_string(tmp_path, monkeypatch, worker_name, environment_key, mode):
    source_dir = ROOT / "src/crowd_control_agent/simulation"
    worker = source_dir / worker_name
    model = tmp_path / "fixture.mm"
    model.write_bytes(b"offline model fixture")
    job = dict(mode=mode, source_dir=str(source_dir), model=str(model), base_sha256=sha(model),
               layout={"extra_parts": []}, model_sha256=sha(model),
               geometry=str(model), geometry_sha256=sha(model), population={}, population_sha256=digest({}))
    jobfile = tmp_path / f"{mode}_job.json"
    write(jobfile, job)
    monkeypatch.setenv(environment_key, str(jobfile))
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "path", [p for p in sys.path if Path(p).resolve() != source_dir])

    def open_model(path):
        assert path == str(model)
        raise RuntimeError("Reached the stub SDK project open")

    sdk = SimpleNamespace(Project=SimpleNamespace(open=open_model))
    program = ast.parse(worker.read_bytes(), filename="<string>", feature_version=(3, 7))
    with patch.dict(sys.modules, {"massmotion_11_0": sdk}):
        for helper in ("urban_gate1_sdk", "lkf_gate2_native"):
            sys.modules.pop(helper, None)
        # MassMotionConsole supplies __main__, but not script metadata or a script directory on sys.path.
        with pytest.raises(RuntimeError, match="Reached the stub SDK project open"):
            exec(compile(program, "<string>", "exec"), {"__name__": "__main__"})
        for helper in ("urban_gate1_sdk", "lkf_gate2_native"):
            assert Path(sys.modules[helper].__file__).resolve() == source_dir / f"{helper}.py"

    receipt = read(tmp_path / f"{mode}_receipt.json")
    assert receipt["success"] is False
    assert "Reached the stub SDK project open" in receipt["traceback"]
    assert not any(isinstance(node, ast.Name) and node.id == "__file__" for node in ast.walk(program))


@pytest.fixture(scope="module")
def registered():
    preset = probe.validate_preset(read(SETTINGS / "presets" / f"{R1}.json"), adapter="lkf_v3")
    design = probe._design(ROOT, preset)
    return preset, design, read(ROOT / design["scene"]["geometry"])


def test_frozen_asset_digests_and_compiler(registered):
    _, design, geom = registered
    scene = design["scene"]
    assert sha(ROOT / scene["model"]) == scene["model_sha256"] == "8fbdfe26084fa8af5f19e6b0bb1316c4bc2e397869b6e87ae2d2af395c442a34"
    assert sha(ROOT / scene["geometry"]) == scene["geometry_sha256"] == "b12467c2dd474abd05e2086611f5e33e10df7c62cd6ebfc2c347b2157e0fc0dd"
    compiled, _ = compile_scene(geom)
    assert len(geom["buildings"]) == 78
    assert sum(p["role"] == "route" for p in compiled["pieces"]) == 22
    lkf._verify_base_xml(ROOT / scene["model"], scene, design["layout"])
    assert scene["engine_version"] == "11.0.12.0"
    assert scene["simulation_threads"] == 8


def test_reserve_overlap_and_goal_insets(registered):
    _, design, geom = registered
    layout = design["layout"]
    audit = layout["reserve_audit"]
    existing = {p["id"]: geometry.footprint(p.get("native_geometry", p["geometry"]))
                for p in layout["base_parts"] if p["role"] != "portal"}
    buildings = unary_union([Polygon(r["polygon"]) for r in geom["buildings"]])
    reserve = shape(layout["masks"]["floor_lkf_reserve"])
    assert reserve.area == pytest.approx(96, abs=1e-4)
    assert reserve.intersection(buildings).area <= 1e-5
    assert reserve.intersection(unary_union(list(existing.values()))).area <= 1e-5
    assert reserve.distance(buildings) > .19
    floors = {**existing, "floor_lkf_reserve": reserve}
    for row in [p for p in layout["extra_parts"] if p["role"] == "route"]:
        name = row["id"][6:]
        owned = []
        for node, points in zip(layout["endpoints"][name]["nodes"], row["goals"], strict=True):
            line = LineString([p[:2] for p in points])
            owned.append("floor_" + node)
            assert floors[owned[-1]].contains(line)
            assert line.distance(floors[owned[-1]].boundary) > .21
        mesh = geometry.footprint(row["geometry"])
        assert mesh.intersection(buildings).area <= 1e-5
        assert sum(mesh.intersection(p).area for k, p in existing.items() if k not in owned) <= 1e-5
        assert audit["connectors"][name]["area_m2"] == pytest.approx(mesh.area)
    for q in layout["queues"].values():
        assert shape(q["clip"]).area > 0
        assert shape(q["clip"]).intersects(LineString(q["tail_line"]))
        assert geometry.signed_side(q["tail_line"], q["upstream_point"]) * q["upstream_sign"] > 0


def test_waypoint_portals_use_walkable_landing_width(registered):
    _, design, _ = registered
    layout = design["layout"]
    waypoints = {r["node"]: geometry.footprint(r["geometry"])
                 for r in layout["extra_parts"] if r["role"] == "waypoint"}
    assert set(waypoints) == {k[6:] for k in layout["masks"] if k.startswith("floor_")}
    for node, portal in waypoints.items():
        floor = shape(layout["masks"]["floor_" + node])
        assert floor.contains_properly(portal)
        assert portal.area > .45  # At least 10x the old 0.045 m² target, even on small floors.
    for node in ("wellington_diag", "diag_lkf_lower", "diag_lkf_upper", "queen_wyndham"):
        assert waypoints[node].area > .7 * shape(layout["masks"]["floor_" + node]).area
    outlet = Point(layout["endpoints"]["lkf_res_out"]["midpoints"][0][:2])
    assert waypoints["lkf_reserve"].area > 8 and outlet.distance(waypoints["lkf_reserve"]) < 1


def test_b_zone_tails_are_upstream_of_the_new_gate_entrances(registered):
    _, design, _ = registered
    layout = design["layout"]
    for edge in native.APPROACHES:
        queue = layout["queues"][edge]
        end = layout["endpoints"][edge]
        assert "floor_" + end["nodes"][0] in queue["objects"]
        assert "floor_wellington_diag" not in queue["objects"]
        tail = LineString(queue["tail_line"])
        assert shape(layout["masks"]["floor_" + end["nodes"][0]]).intersection(tail).length > 1
        assert geometry.signed_side(queue["tail_line"], end["midpoints"][0][:2]) * queue["upstream_sign"] < 0
    reserve_clip = shape(layout["queues"]["lkf_reserve"]["clip"])
    assert shape(layout["masks"]["route_lkf_res_out"]).difference(reserve_clip).area < 1e-8


def test_reject_overlapping_reserve_or_displaced_link(registered):
    _, design, geom = registered
    raw = read(SETTINGS / "scenes/lkf_gate2_layout_v3.json")
    bad = deepcopy(raw)
    x, y, _ = geom["nodes"]["wellington_diag"]
    bad["reserve"]["polygon"] = [(x-1,y-1),(x+1,y-1),(x+1,y+1),(x-1,y+1)]
    with pytest.raises(ValueError, match="overlaps obstacles"):
        geometry.compile_layout(geom, bad)
    bad = deepcopy(raw)
    bad["reserve_links"]["lkf_res_in"]["goals_xy"][1][0][0] += 10
    with pytest.raises(ValueError, match="inside floor"):
        geometry.compile_layout(geom, bad)


def test_causal_roster_and_placement(registered):
    _, design, _ = registered
    scene, layout, limits = (design[k] for k in ("scene", "layout", "stop_limits_s"))
    history = design["candidates"][2]
    def make(member):
        return roster.build_roster(scene, layout, history["demand"], history["corner_states"][member]["state"],
                                   history["seed"], limits)
    a, b = make(0), make(2)
    assert a == make(0)
    assert digest(a) == history["corner_states"][0]["planned_population_sha256"]
    assert a != b and a["resident_release_frames"] != b["resident_release_frames"]
    cutoff = scene["issue_s"] * scene["fps"]
    assert [r for r in a["roster"] if r["arrival_frame"] < cutoff] == [
        r for r in b["roster"] if r["arrival_frame"] < cutoff]
    assert min(a["resident_release_frames"].values()) > cutoff
    assert all(r["arrival_frame"] >= cutoff for r in b["roster"] if r["route"] == "R1")
    support = {r["key"]: geometry.footprint(r["geometry"]) for r in layout["extra_parts"] if r["role"] == "resident"}
    for r in b["roster"]:
        if r["initial"]:
            assert r["arrival_frame"] == 0 and support[r["origin"]].contains(Point(r["position"][:2]))
            assert r["origin"] not in roster.EXTERNAL
        else:
            assert r["origin"] in roster.EXTERNAL
    for p in layout["extra_parts"]:
        if p["role"] == "visit":
            assert p["area_m2"] > 7
            assert on_frontage(p["xy"], p["geometry"], 0)
            assert not on_frontage((9999,9999), p["geometry"])


def test_stop_limits_and_only_external_od(registered):
    _, design, g = registered
    scene, layout, limits = (design[k] for k in ("scene", "layout", "stop_limits_s"))
    history = design["candidates"][0]
    assert limits == {"E1": 428, "W1": 533, "N1": 514, "S1": 500, "R1": 399}
    bad = deepcopy(history["demand"])
    bad["future"]["R1"][-1][1] = limits["R1"] + 1
    with pytest.raises(ValueError, match="R1 stop_s=.*walking-lag"):
        roster.build_roster(scene, layout, bad, history["corner_states"][0]["state"], history["seed"], limits)
    bad = deepcopy(history["demand"])
    bad["preissue"]["R1"] = [[160,180,1.0]]
    with pytest.raises(ValueError, match="preissue demand for R1"):
        roster.build_roster(scene, layout, bad, history["corner_states"][0]["state"], history["seed"], limits)
    bad = deepcopy(scene)
    bad["routes"][0]["origin"] = "lkf_turn"
    with pytest.raises(ValueError, match="external route"):
        roster.validate_network(bad, g, layout)
    w1 = design["routes"]["W1"]
    assert "diag_s1" in w1["arms"]["u0"][0]["links"]
    assert w1["closed_edge_detours"][0]["diag_s1"]["delta_m"] > 0
    assert "wyndham_n2" in w1["arms"]["u1"][1]["links"]
    for e in ("Q_EN", "Q_NE", "Q_SW", "Q_WS"):
        assert not set(design["routes"][e]["arms"]["u0"][0]["links"]) & set(scene["zones"]["A"]["routes"])


def test_advance_routing_preserves_activity_and_uses_reserve_only_on_north(registered):
    _, design, geo = registered
    net = roster.Network(geo, design["layout"])
    tables = lkf.routing_tables(net, design["scene"]["actions"][4], lkf._portals(design["layout"]))
    assert tables["free"]["queen_wyndham"]["diag_lkf_upper"][0] == "wyndham_n2"
    assert tables["directed"]["queen_wyndham"]["diag_lkf_upper"][0] == "queen_mid"
    assert tables["reserve"]["stanley_diag"]["lkf_turn"] == ("lkf_res_in", "lkf_reserve")
    assert tables["reserve"]["wellington_west"]["lkf_turn"][0] == "wellington_w"
    assert tables["reserve"]["stanley_diag"]["wellington_west"][0] == "diag_n2"
    assert tables["free"]["lkf_reserve"]["queen_nw"] == ("lkf_res_out", "wellington_diag")


def test_match_endpoints_accepts_native_goal_inset_and_rejects_unclear_polarity():
    a, b = (0, 0, 0), (17, 0, 0)
    box, ball = (.1747, 0, 0), (17 - .1747, 0, 0)
    assert native.match_endpoints(box, ball, a, b) == {
        "a_to_b": "BOX_TO_BALL", "b_to_a": "BALL_TO_BOX",
    }
    assert native.match_endpoints(ball, box, a, b) == {
        "a_to_b": "BALL_TO_BOX", "b_to_a": "BOX_TO_BALL",
    }

    # A reversed pairing must still match both compiled ends within tolerance.
    with pytest.raises(ValueError, match=r"BOX/BALL.*d_ab=16\.8253 m, d_ba=0\.4010 m, tolerance=0\.4000 m"):
        native.match_endpoints(ball, (.401, 0, 0), a, b)

    # Reject even a unique in-tolerance pairing if its opposite is too close.
    near = (.9, 0, 0)
    with pytest.raises(ValueError, match="BOX/BALL"):
        native.match_endpoints(near, a, a, near)
    with pytest.raises(ValueError, match="BOX/BALL"):
        native.match_endpoints(a, a, a, (.2, 0, 0))


def test_endpoint_polarity_accepts_native_ramp_inset():
    # MassMotion 11.0.12.0 controls.mm: lkf_res_out goal midpoints, rounded to mm.
    box, ball = (30.565, 51.798, 1.800), (38.024, 51.648, 0.810)
    a, b = (38.188, 51.417, 0.770), (30.401, 52.029, 1.820)
    assert max(native.distance(ball, a), native.distance(box, b)) == pytest.approx(0.2856, abs=0.001)
    assert native.match_endpoints(box, ball, a, b) == {"a_to_b": "BALL_TO_BOX", "b_to_a": "BOX_TO_BALL"}
    with pytest.raises(ValueError, match=r"d_ab=[\d.]+ m, d_ba=[\d.]+ m, tolerance=0\.2500 m"):
        native.match_endpoints(box, ball, a, b, tolerance=0.25)


def test_direction_polarity_multi_link_state_and_quotas(registered):
    _, design, _ = registered
    a, b = design["layout"]["endpoints"]["wyndham_n2"]["midpoints"]
    assert native.match_endpoints(a,b,a,b)["a_to_b"] == "BOX_TO_BALL"
    assert native.match_endpoints(b,a,a,b)["a_to_b"] == "BALL_TO_BOX"
    with pytest.raises(ValueError, match="BOX/BALL"):
        native.match_endpoints(b,b,a,b)
    u = design["scene"]["actions"]
    fps, start, stop = 5, 900, 3600
    for i in (1,3,4,5):
        p = native.Policy(u[i], start, stop, fps)
        for e in ("diag_s1", "diag_s2", "diag_s3", "diag_s4", "diag_s5",
                  "lkf_low", "lkf_up", "wyndham_s", "wyndham_m", "wyndham_n1", "wyndham_n2"):
            assert not p.open(e, "b_to_a", start)
            assert p.open(e, "a_to_b", start, permit=True)
            assert p.open(e, "b_to_a", stop)
        for alley in ("wingwah_1", "woon"):
            assert p.open(alley, "b_to_a", start)
            assert not p.open(alley, "a_to_b", start)
    u2, u4, u5 = (native.Policy(u[i], start, stop, fps) for i in (2,4,5))
    assert u2.open("diag_s1", "b_to_a", start)
    assert u2.open("diag_s1", "a_to_b", start)
    for edge in native.APPROACHES:
        assert not u2.open(edge, "a_to_b", start)
        assert u2.open(edge, "a_to_b", start, permit=True)
        assert u2.open(edge, "b_to_a", start)
    for p, total, green_s in ((u2, 180, 45), (u5, 105, 30)):
        quotas = [native.wave_quota(start+i*fps, start, stop, fps, p.wave) for i in range(60)]
        assert quotas == [4] * green_s + [0] * (60-green_s)
        assert p.wave["aggregate_people_per_cycle"] == total
        assert native.wave_quota(stop, start, stop, fps, p.wave) is None
    for frame in (0, start, stop):
        assert not u2.open("lkf_res_in", "a_to_b", frame)
    assert u4.open("lkf_res_in", "a_to_b", start)
    assert not u4.open("lkf_res_in", "a_to_b", stop-100*fps)
    assert not u4.open("lkf_res_out", "b_to_a", start)
    assert u4.open("lkf_res_out", "a_to_b", stop, draining=True)
    assert not u4.open("lkf_res_out", "a_to_b", stop, draining=False)


def test_finite_lines_and_rolling_directions():
    line = [(0,-2),(0,2)]
    assert native.crossing(line, (-1,0), (1,0)) == -1
    assert native.crossing(line, (1,0), (-1,0)) == 1
    assert native.crossing(line, (-1,3), (1,3)) == 0
    assert native.crossing(line, (-1,0), (0,0)) == 0
    assert native.crossing(line, (0,0), (1,0)) == -1
    flow = lkf_replay.RollingFlow(1, 60, 30, 2)
    for t in range(1,61):
        values = flow.update(t, Counter(a_to_b=2, b_to_a=1), True)
    assert values == {"a_to_b":60, "b_to_a":30, "total":90}
    assert flow.peaks[0]["total"] == flow.peaks[1]["total"] == 90
    for t in range(61,121):
        values = flow.update(t, Counter(), True)
    assert values["total"] == 0


def test_persistence_is_cell_local():
    ep = lkf_replay.Episodes(10)
    for t in range(1,21):
        ep.add(t, [(t,0)])
    assert ep.first is None and ep.longest == 1 and ep.cumulative == 20
    for t in range(21,31):
        ep.add(t, [(0,0)])
    assert ep.first == 21 and ep.longest == 10


def _test_replay(registered, dwell=False, corrupt=None):
    _, d, _ = registered
    scene = deepcopy(d["scene"])
    scene.update(issue_s=60,
                 control_assumptions={"control_duration_s": 60},
                 zones={"A": {"routes": ["diag_s1"], "slope_turn_floors": ["lkf_turn"], "flat_merge_floors": []}})
    region = {"type": "Polygon", "coordinates": [[(-5,-5),(5,-5),(5,5),(-5,5),(-5,-5)]]}
    layout = {"masks": {k: region for k in ("route_diag_s1", "floor_lkf_turn", "route_wellington_w")},
              "queues": {"wellington_w": {"clip": region, "objects": ["route_wellington_w"],
                                          "tail_line": [(0,-5),(0,5)], "upstream_sign": 1}}}
    def datum(i, x, y, obj, speed, status="travel", approach=""):
        return dict(roster_index=i,x_m=x,y_m=y,z_m=0,speed_m_s=speed,object=obj,activity=status,approach=approach)
    def frames():
        for step in range(1, 161):
            x = -1 if step % 2 else 1
            people = [datum(0,x,0,"route_diag_s1",1)]
            status = "voluntary_dwell" if dwell else "travel"
            people += [datum(i, 2.2+i*.05, 2.1, "floor_lkf_turn", .1, status) for i in range(1,4)]
            people += [datum(i, -2.5 + i*.01, 1, "route_wellington_w", .1, status, "wellington_w")
                       for i in range(4,14)]
            ledger = dict(frame=step, desired=14, born=14, departed=0, exit_errors=0,
                          outside=0, live=14, voluntary_dwell=13 if dwell else 0, controlled_wait=0,
                          residual=1 if step == corrupt else 0)
            yield step, ledger, people
    return lkf_replay.measure(frames(), scene, layout, d["capacity"], scene["actions"][0], fps=1,
                              expected_frames=160, lines={"diag_s1": {"line": [(0,-2),(0,2)], "width_m": 1}})


def test_replay_tracks_flow_density_low_speed_and_spillback(registered):
    res = _test_replay(registered)
    rows = {(r["facility"],r["metric"]):r for r in res["facility_summaries"]}
    validate_facility_exceedance_summary(list(rows.values()))
    assert rows["diag_s1","rolling_flow_people_min_m"]["directional_peaks"] == {"a_to_b":30,"b_to_a":30,"total":60}
    assert rows["diag_s1","rolling_flow_people_min_m"]["threshold"] == pytest.approx(34)
    assert rows["lkf_turn","density_people_m2"]["value"] == 3
    assert rows["lkf_turn","low_speed_m_s"]["value"] == .1
    q = rows["wellington_w","spillback_people"]
    assert q["threshold"] == q["value"] == 10 and q["max_continuous_s"] == 100 and q["first_exceed_s"] == 60
    assert q["phase"] == "during_control" and q["grid_complete"]
    assert all(r["exceedance"] for r in rows.values() if r["facility"] in {"lkf_turn","wellington_w"})
    assert res["margin"] == 1 and res["J"] == (100+60)*14
    assert res["peak_zone_people"] == {"A":4,"B":10,"C":0}


def test_replay_excludes_dwell_and_fails_closed(registered):
    d = _test_replay(registered, dwell=True)
    assert not any(r["exceedance"] for r in d["facility_summaries"] if r["facility"] != "diag_s1")
    assert d["J"] == 100 + 60*14
    with pytest.raises(ValueError, match="conservation"):
        _test_replay(registered, corrupt=95)


@pytest.mark.parametrize("closed_crossing", [None, "red", "second_quota"])
def test_replay_recounts_meter_admissions_and_b_zone_waiting(registered, closed_crossing):
    _, d, _ = registered
    scene, layout = deepcopy(d["scene"]), d["layout"]
    scene["issue_s"] = 1
    scene["control_assumptions"]["control_duration_s"] = 60
    fps, end = 5, 310
    red_step = (1 + 45) * fps + 1
    approaches = (*native.APPROACHES, "lkf_res_out")
    queues = (*native.APPROACHES, "lkf_reserve")
    pads = ["floor_" + layout["endpoints"][edge]["nodes"][0] for edge in approaches]
    mouths = ["route_" + edge for edge in approaches]
    xy = {obj: shape(layout["masks"][obj]).representative_point().coords[0]
          for obj in (*pads, *mouths, "floor_wellington_diag")}
    tails = [layout["queues"][q]["upstream_point"] for q in queues]

    def walker(i, obj, pace, *, waiting=False, approach="", point=None):
        x, y = xy[obj] if point is None else point
        return dict(roster_index=i, x_m=x, y_m=y, z_m=0, speed_m_s=pace, object=obj,
                    activity="controlled_queue" if waiting else "travel", approach=approach)

    def frames():
        for step in range(1, end+1):
            metering_closed = 7 <= step <= 10 or red_step <= step <= 305
            people = [walker(i, pads[i % 3] if step <= 5 else mouths[i % 3], 1, approach=queues[i % 3])
                      for i in range(5)]
            people += [walker(i+5, pad, .4, waiting=metering_closed,
                              approach=queues[i], point=tails[i]) for i, pad in enumerate(pads)]
            # One forward traveler already on the west connector also slows
            # during closure; one reverse traveler enters that same connector
            # on red. Only the forward traveler is queue-attributed.
            if metering_closed:
                people[0] = walker(0, mouths[0], .4, waiting=True, approach=queues[0])
            people += [walker(8, "floor_wellington_diag" if step < red_step else mouths[0], .4),
                       walker(9, "floor_wellington_diag", .4)]
            if closed_crossing and step >= (red_step if closed_crossing == "red" else 7):
                people[5] = walker(5, mouths[0], 1, approach=queues[0])
            ledger = dict(frame=step, desired=10, born=10, departed=0, exit_errors=0, outside=0,
                          live=10, voluntary_dwell=0, controlled_wait=4 if metering_closed else 0, residual=0,
                          wave_wait_wellington_w=2 if metering_closed else 0,
                          wave_wait_diag_n2=int(metering_closed), wave_wait_lkf_res_out=int(metering_closed))
            yield step, ledger, people

    def measure():
        return lkf_replay.measure(frames(), scene, layout, d["capacity"], scene["actions"][4], fps=fps,
                                  expected_frames=end, lines=d["lines"])

    if closed_crossing:
        with pytest.raises(ValueError, match="entry on a closed gate frame"):
            measure()
        return
    result = measure()
    audit = result["wave_audit"]
    assert audit["wave_entries_by_second"] == {"0": 5}
    assert audit["wave_entries_by_cycle"] == {"0": 5}
    assert audit["wave_approach_admissions"] == dict(zip(approaches, (2, 2, 1)))
    assert audit["wave_red_phase_entries"] == 0
    assert audit["wave_gate_closure_boundaries"] == [
        dict(frame=5, second=0, cycle=0, entries_by_approach=dict(zip(approaches, (2, 2, 1))),
             second_used_before=0, cycle_used_before=0, second_excess=1, cycle_excess=0)]
    assert audit["wave_approach_denied_frames"] == dict(zip(approaches, (158, 79, 79)))
    assert result["J"] == (end - fps) / fps * 10 + 60 * 10
    rows = {r["facility"]: r for r in result["facility_summaries"] if r["metric"] == "spillback_people"}
    for queue in queues:
        assert rows[queue]["queue_person_s"] == rows[queue]["wave_wait_person_s"]
        assert rows[queue]["wave_wait_person_s"] == (158 if queue == queues[0] else 79) / fps
        assert rows[queue]["beyond_tail_person_s"] == 79 / fps
    assert result["peak_zone_people"]["A"] == 2  # Wellington merge is not B.


@pytest.mark.parametrize("preset,panel", [(GATE2, (1,1,6)), (R1, (4,16,96))])
def test_cli_plans_are_read_only_and_short(preset, panel, capsys):
    main(["plan","--workspace",str(ROOT),"--preset",preset])
    got = json.loads(capsys.readouterr().out)
    assert (got["total_candidates"], got["total_worlds"], got["total_branches"]) == panel
    assert got["included_in_main_denominator"] is got["formal_benchmark_allowed"] is False
    assert got["adapter"] == "lkf_v3"
    assert got["people_mmdb_max_path"].endswith("people.mmdb")
    assert got["people_mmdb_max_chars"] == len(got["people_mmdb_max_path"]) < 160
    assert got["threads_per_branch"] == 8 and got["max_workers"] == 2


def test_strict_path_boundary_and_opt_in(registered):
    p, d, _ = registered
    base = ROOT/"native_banks"/p["id"]
    for total in (184,185):
        extra = total - len(lkf.path_preflight(base, p["candidates"], d["scene"]["actions"])) - 1
        candidate = base / ("x"*extra)
        if total == 185:
            with pytest.raises(ValueError, match="must be < 185"):
                lkf.path_preflight(candidate, p["candidates"], d["scene"]["actions"])
        else:
            assert len(lkf.path_preflight(candidate,p["candidates"],d["scene"]["actions"])) == 184
    with pytest.raises(ValueError, match="must be < 185"):
        probe._design(ROOT, p, out=base/("x"*145))
    with pytest.raises(ValueError):
        probe.validate_preset(p)
    assert probe.TARGET_REGIMES == ("0","I","II","III","IV-a","IV-b")


def test_legacy_source_projection_keeps_pre_lkf_itaewon_fingerprints():
    package = ROOT / "src/crowd_control_agent"
    sources = legacy_sources(package, ("simulation","analysis","evaluation","observations","experiments","orchestration"))
    assert not any(Path(k).name.startswith("lkf_") for k in sources)
    assert sources["experiments/track_b_regime_probe.py"] in {
        "f6eb1a919884f030ce24416f13f45efac05561f17ffcbc63f73773be802b24eb",
        "d7c92d884d098192b7b6b9cf690adea883d90b87e5554638ee6c6cb620a45ff4"}
    assert sources["experiments/native_dual_track_bank.py"] in {
        "d8b5d4774dfd5dfcbd2d20eede5f79e5c89360ca6d72a9f333c1f20399f90be8",
        "d602cea09b4c603db02542491e9e86a9f0bd440ba3fc119aaa9a582db4e02b9f"}
    assert sources["experiments/calibration_v2_probe.py"] in {
        "bfba966650603ae896ae823cfbee08816210d2acdd508681a7c2582e8add870d",
        "7de896c5354666360623944afdfb930eb9adafcb7ebf86e3afb50d4a185833bd"}


class GateSim:
    def __init__(self):
        self.states = {}

    def open_gate(self, i, d): self.states[i, d] = True
    def close_gate(self, i, d): self.states[i, d] = False
    def is_gate_open_to_all(self, i, d): return self.states[i, d]
    def is_gate_closed_to_all(self, i, d): return not self.states[i, d]


def mock_gates(policy, endpoints, *, disable_reserve=True):
    directions = SimpleNamespace(TWO_WAY=0, BOX_TO_BALL=1, BALL_TO_BOX=2)

    class Link:
        def __init__(self, edge):
            self.edge = edge

        def set_direction(self, direction): self.direction = direction
        def set_gated(self, gated): self.gated = gated
        def get_id(self): return self.edge

    # Reversed BOX/BALL polarity: forwarded logical a -> b is native BALL -> BOX.
    with patch.object(native, "polarity", return_value={"a_to_b": "BALL_TO_BOX", "b_to_a": "BOX_TO_BALL"}):
        return native.NativeGates(SimpleNamespace(ConnectionObjectDirection=directions),
                                  {edge: Link(edge) for edge in endpoints}, endpoints, policy,
                                  native.RESERVE_LINKS if disable_reserve and not policy.reserve else ())


@pytest.mark.parametrize("arm", [2, 3, 4, 5])
def test_native_wave_cycles_and_preserves_open_directions(registered, arm):
    _, d, _ = registered
    p = native.Policy(d["scene"]["actions"][arm], 900, 3600, 5)
    edges = (*p.metered_approaches, "diag_s1")
    gates, sim = mock_gates(p, dict.fromkeys(edges)), GateSim()
    red = p.start + p.wave["open_s"] * p.fps
    for frame, forward_open in ((0, True), (p.start, True), (red-1, True), (red, False),
                                (p.start+60*p.fps-1, False), (p.start+60*p.fps, True), (p.stop, True)):
        gates.prepare(sim, frame, draining=True)
        for edge in p.metered_approaches:
            assert sim.states[edge, 2] is (forward_open and (edge != "lkf_res_out" or frame >= p.start))
        assert sim.states["diag_s1", 2]
        assert all(sim.states[edge, 1] for edge in native.APPROACHES)
        if frame == red:
            for edge in native.APPROACHES:
                gates.observe_entry(frame, edge, "b_to_a", 99)
        gates.finish_frame(frame)
    receipt = gates.finish()
    assert receipt["state_errors"] == receipt["forbidden_entries"] == receipt["unauthorized_wave_entries"] == []
    assert receipt["wave_red_phase_entries"] == receipt["wave_held_at_end"] == 0


def test_standard_wave_shares_second_quota_and_rejects_closed_frame_entries(registered):
    _, d, _ = registered
    p = native.Policy(d["scene"]["actions"][4], 900, 3600, 5)
    gates, sim = mock_gates(p, dict.fromkeys(p.metered_approaches)), GateSim()
    west, north, reserve = p.metered_approaches
    gates.prepare(sim, p.start, False)
    # Six native entries on the same open step are not manual-release violations.
    for i, edge in enumerate((west, west, north, north, reserve, reserve)):
        gates.observe_entry(p.start, edge, "a_to_b", i)
    gates.finish_frame(p.start)
    gates.prepare(sim, p.start+1, False)
    assert not any(sim.states[edge, 2] for edge in p.metered_approaches)
    gates.observe_entry(p.start+1, west, "a_to_b", 10)
    gates.finish_frame(p.start+1)
    gates.prepare(sim, p.start+p.fps, False)
    assert all(sim.states[edge, 2] for edge in p.metered_approaches)
    red = p.start+45*p.fps
    gates.prepare(sim, red, False)
    gates.observe_entry(red, reserve, "a_to_b", 11)

    receipt = gates.finish()
    assert receipt["wave_approach_admissions"] == dict.fromkeys(p.metered_approaches, 2)
    assert receipt["wave_entries_by_second"] == {"0": 6}
    assert receipt["wave_gate_closure_boundaries"] == [
        dict(frame=p.start, second=0, cycle=0, entries_by_approach=dict.fromkeys(p.metered_approaches, 2),
             second_used_before=0, cycle_used_before=0, second_excess=2, cycle_excess=0)]
    assert receipt["forbidden_entries"] == receipt["unauthorized_wave_entries"] == [
        [p.start+1, west, "a_to_b", 10], [red, reserve, "a_to_b", 11]]
    assert receipt["wave_red_phase_entries"] == 1


def test_strict_wave_closes_at_aggregate_cap_for_rest_of_cycle(registered):
    _, d, _ = registered
    p = native.Policy(d["scene"]["actions"][5], 900, 3600, 5)
    gates, sim = mock_gates(p, dict.fromkeys(p.metered_approaches)), GateSim()
    west, north = p.metered_approaches
    for s in range(27):
        frame = p.start+s*p.fps
        gates.prepare(sim, frame, False)
        assert sim.states[west, 2] and sim.states[north, 2]
        for i, edge in enumerate((west, west, north, north)):
            gates.observe_entry(frame, edge, "a_to_b", 4*s+i)
        gates.finish_frame(frame)
    for frame in (p.start+26*p.fps+1, p.start+27*p.fps, p.start+29*p.fps):
        gates.prepare(sim, frame, False)
        assert not sim.states[west, 2] and not sim.states[north, 2]
    gates.prepare(sim, p.start+60*p.fps, False)
    assert sim.states[west, 2] and sim.states[north, 2]
    receipt = gates.finish()
    assert receipt["wave_entries_by_cycle"] == {"0": 108}
    assert receipt["wave_gate_closure_boundaries"] == [
        dict(frame=p.start+26*p.fps, second=26, cycle=0, entries_by_approach={west: 2, north: 2},
             second_used_before=0, cycle_used_before=104, second_excess=0, cycle_excess=3)]


@pytest.mark.parametrize("arm", range(6))
def test_inactive_reserve_connections_are_disabled_and_not_gated(registered, arm):
    _, d, _ = registered
    policy = native.Policy(d["scene"]["actions"][arm], 900, 3600, 5)

    class Link:
        enabled, gated, penalty = True, False, 0

        def set_enabled(self, enabled): self.enabled = enabled
        def is_enabled(self): return self.enabled
        def set_distance_added(self, cost): self.penalty = cost
        def set_direction(self, direction): self.direction = direction
        def set_gated(self, gated): self.gated = gated
        def get_id(self): return id(self)

    links = {edge: Link() for edge in (*native.RESERVE_LINKS, "diag_s1")}
    disabled = configure_reserve(links, policy, native.RESERVE_LINKS)
    directions = SimpleNamespace(TWO_WAY=0, BOX_TO_BALL=1, BALL_TO_BOX=2)
    with patch.object(native, "polarity", return_value={"a_to_b": "BOX_TO_BALL", "b_to_a": "BALL_TO_BOX"}):
        gates = native.NativeGates(SimpleNamespace(ConnectionObjectDirection=directions),
                                   links, d["layout"]["endpoints"], policy, disabled)
    assert links["diag_s1"].enabled and links["diag_s1"].gated
    for edge in native.RESERVE_LINKS:
        assert links[edge].enabled is links[edge].gated is (arm == 4)
        assert (edge in gates.gates) is (arm == 4)
        if arm == 4:
            assert links[edge].direction == directions.BOX_TO_BALL
    assert (links[native.RESERVE_LINKS[0]].penalty > 0) is (arm == 4)
    assert gates.finish()["disabled_connections"] == ([] if arm == 4 else sorted(native.RESERVE_LINKS))


def test_native_reserve_gates_only_use_the_structural_forward_direction(registered):
    _, d, _ = registered
    policy = native.Policy(d["scene"]["actions"][4], 900, 3600, 5)
    directions = SimpleNamespace(TWO_WAY=0, BOX_TO_BALL=1, BALL_TO_BOX=2)
    reserve_in, reserve_out = native.RESERVE_LINKS

    class Link:
        def __init__(self, forward, reverse):
            self.mapping = {"a_to_b": forward, "b_to_a": reverse}

        def set_direction(self, direction): self.direction = direction
        def set_gated(self, gated): self.gated = gated
        def get_id(self): return self

    class Sim:
        def __init__(self): self.states = {}

        def _check_direction(self, link, direction):
            assert link.gated
            if direction != link.direction:
                raise RuntimeError("Unsupported direction on a one-way gate")

        def open_gate(self, link, direction):
            self._check_direction(link, direction)
            self.states[link] = True

        def close_gate(self, link, direction):
            self._check_direction(link, direction)
            self.states[link] = False

        def is_gate_open_to_all(self, link, direction):
            self._check_direction(link, direction)
            return self.states[link]

        def is_gate_closed_to_all(self, link, direction):
            return not self.is_gate_open_to_all(link, direction)

    links = {reserve_in: Link("BALL_TO_BOX", "BOX_TO_BALL"),
             reserve_out: Link("BOX_TO_BALL", "BALL_TO_BOX")}
    with patch.object(native, "polarity", side_effect=lambda link, _: link.mapping):
        gates = native.NativeGates(SimpleNamespace(ConnectionObjectDirection=directions),
                                   links, d["layout"]["endpoints"], policy)
    sim = Sim()
    for link in links.values():
        with pytest.raises(RuntimeError, match="Unsupported direction"):
            sim.close_gate(link, getattr(directions, link.mapping["b_to_a"]))

    cutoff = policy.stop - policy.reserve["minimum_remaining_s"] * policy.fps
    for frame, draining, expected in (
        (policy.start - 1, False, (False, False)),
        (policy.start, False, (True, True)),
        (cutoff, False, (False, True)),
        (policy.stop, True, (False, True)),
        (policy.stop + 1, False, (False, False)),
    ):
        gates.prepare(sim, frame, draining)
        for edge, opened in zip(native.RESERVE_LINKS, expected):
            assert sim.states[links[edge]] is opened
            assert gates.current[edge, "a_to_b"] is opened
            assert gates.current[edge, "b_to_a"] is False

    for track_id, edge in enumerate(native.RESERVE_LINKS):
        gates.observe_entry(policy.stop + 1, edge, "b_to_a", track_id)
    receipt = gates.finish()
    assert not receipt["state_errors"]
    assert receipt["forbidden_entries"] == [
        [policy.stop + 1, edge, "b_to_a", track_id]
        for track_id, edge in enumerate(native.RESERVE_LINKS)
    ]


@pytest.fixture(scope="module")
def routing_jobs(registered):
    _, d, geo = registered
    net = roster.Network(geo, d["layout"])
    return {a["id"]: lkf._job(ROOT, d, (ROOT/"fake.mm", "sha"), {}, d["candidates"][0], a, net)
            for a in d["scene"]["actions"]}


@pytest.mark.parametrize(("invalid", "error"), [
    (None, None),
    ("reverse_readback", "reverse reserve gate readback"),
    ("reverse_entry", "reverse reserve entry"),
    ("missing_forward", "Missing native LKF initial gate readback"),
    ("red_gate_open", "wave gate timeline"),
    ("reverse_gate_closed", "wave gate timeline"),
    ("wrong_cycle_total", "wave_entries_by_cycle"),
])
def test_replay_validates_u4_one_way_reserve_readback(routing_jobs, invalid, error):
    job = routing_jobs["u4"]
    start, stop, fps = (job[k] for k in ("issue_frame", "stop_frame", "fps"))
    policy = native.Policy(job["action"], start, stop, fps)
    reserve_in, reserve_out = native.RESERVE_LINKS
    gates, sim = mock_gates(policy, job["endpoints"]), GateSim()
    for frame in range(stop + 1):
        gates.prepare(sim, frame, False)
    act = gates.finish()
    changes = act["state_changes"]
    watched = [(edge, "a_to_b") for edge in policy.metered_approaches]
    watched += [(edge, "b_to_a") for edge in native.APPROACHES] + [("diag_s1", "a_to_b")]
    wave_audit = {**gates.wave.summary(), "wave_approach_denied_frames": {}, "wave_red_phase_entries": 0,
                  "watched": watched, "state_changes": [row[:] for row in changes if (row[1], row[2]) in watched]}
    act.update(reserve_entries=[7], reserve_discharges=[7],
               route_entries={f"{edge}:a_to_b": 1 for edge in native.RESERVE_LINKS})
    receipt = dict(actuation=act, route_audit_errors=0, reserve_occupants_at_end=0,
                   active_diverted_entries={})

    if invalid == "reverse_readback":
        changes.append([0, reserve_in, "b_to_a", False])
    elif invalid == "reverse_entry":
        act["route_entries"][f"{reserve_out}:b_to_a"] = 1
    elif invalid == "missing_forward":
        changes.remove([0, reserve_in, "a_to_b", False])
    elif invalid == "red_gate_open":
        changes.remove([start + 45*fps, reserve_out, "a_to_b", False])
    elif invalid == "reverse_gate_closed":
        changes.append([start + 45*fps, "diag_n2", "b_to_a", False])
    elif invalid == "wrong_cycle_total":
        act["wave_entries_by_cycle"] = {"0": 1}
    if invalid is None:
        assert lkf_replay.validate_actuation(receipt, job, smoke=False, wave_audit=wave_audit) is True
    else:
        with pytest.raises(ValueError, match=error):
            lkf_replay.validate_actuation(receipt, job, smoke=False, wave_audit=wave_audit)


def portal_tasks(target, waypoints, *, exit_stage):
    mm = SimpleNamespace(SeekPortalTask=lambda *args: ("seek_portal", *args),
                         ExitTask=lambda: ("exit",))
    tasks = []
    clears = []
    agent = SimpleNamespace(clear_tasks=lambda: clears.append(True) or tasks.clear(),
                            add_task_as_active=lambda t: tasks.insert(0, t),
                            add_task_as_last=tasks.append)
    set_route_tasks(mm, agent, target, waypoints=waypoints, exit_stage=exit_stage)
    assert len(clears) == 1
    return tasks


@pytest.mark.parametrize("arm", ["u1", "u3", "u4", "u5"])
@pytest.mark.parametrize("node", ["lkf_turn", "diag_lkf_lower", "diag_curve"])
def test_one_way_return_queues_complete_uphill_loop(routing_jobs, arm, node):
    job = routing_jobs[arm]
    policy = native.Policy(job["action"], 900, 3600, 5)
    target = "queen_east"
    expected = ("wp:diag_lkf_upper", "wp:diag_wyndham", "wp:wellington_wyndham", "wp:queen_wyndham")
    for frame in (900, 3599):
        phase = routing_phase(job, policy, node, target, frame, 0)
        assert phase == "directed"
        waypoints = route_waypoints(job, phase, node, target)
        assert waypoints == expected
        assert portal_tasks(target, waypoints, exit_stage=True) == [
            ("seek_portal", "wp:diag_lkf_upper", True),
            *(("seek_portal", key, False) for key in (*expected[1:], target)),
            ("exit",),
        ]
    for frame in (899, 3600):
        phase = routing_phase(job, policy, node, target, frame, 0)
        assert phase == "free"
        assert route_waypoints(job, phase, node, target) == ()


@pytest.mark.parametrize("arm", ["u0", "u2"])
@pytest.mark.parametrize(("target", "exit_stage"), [("lkf_turn", False), ("queen_east", True)])
def test_free_and_wave_only_arms_use_native_direct_tasks(routing_jobs, arm, target, exit_stage):
    job = routing_jobs[arm]
    policy = native.Policy(job["action"], 900, 3600, 5)
    phase = routing_phase(job, policy, "diag_lkf_lower", target, 900, 0)
    assert phase == "free"
    waypoints = route_waypoints(job, phase, "diag_lkf_lower", target)
    expected = [("seek_portal", target, True)] + ([("exit",)] if exit_stage else [])
    assert portal_tasks(target, waypoints, exit_stage=exit_stage) == expected


@pytest.mark.parametrize("arm", ["u1", "u3", "u4", "u5"])
@pytest.mark.parametrize(("source", "target"), [
    ("wellington_west", "lkf_turn"), ("queen_nw", "diag_lkf_lower"),
    ("stanley_west", "lkf_turn"), ("queen_east", "lkf_turn"),
])
def test_free_legal_uphill_trips_do_not_receive_waypoints(routing_jobs, arm, source, target):
    job = routing_jobs[arm]
    policy = native.Policy(job["action"], 900, 3600, 5)
    assert routing_phase(job, policy, source, target, 900, 0) == "free"
    waypoints = route_waypoints(job, "free", source, target)
    assert portal_tasks(target, waypoints, exit_stage=False) == [("seek_portal", target, True)]


def test_upper_core_arrival_r1_is_diverted_before_closed_wyndham(routing_jobs):
    job = routing_jobs["u1"]
    policy = native.Policy(job["action"], 900, 3600, 5)
    node, target = "queen_east", "diag_lkf_upper"
    # The first hop is legal and shared; a later edge is blocked.
    assert job["routing"]["free"][node][target] == job["routing"]["directed"][node][target]
    phase = routing_phase(job, policy, node, target, 900, 0)
    assert phase == "directed"
    assert route_waypoints(job, phase, node, target) == (
        "wp:queen_wyndham", "wp:queen_diag", "wp:stanley_diag", "wp:wellington_diag", "wp:diag_lkf_lower")


def test_reserve_waypoint_is_queued_only_at_stanley_before_cutoff(routing_jobs):
    job = routing_jobs["u4"]
    policy = native.Policy(job["action"], 900, 3600, 5)
    target, node = "lkf_turn", "stanley_diag"
    phase = routing_phase(job, policy, node, target, 3099, 0)
    assert phase == "reserve"
    assert route_waypoints(job, phase, node, target) == (
        "wp:lkf_reserve", "wp:wellington_diag", "wp:diag_lkf_lower")
    for source, frame, index in ((node, 3100, 0), (node, 3099, 1), ("queen_diag", 3099, 0)):
        phase = routing_phase(job, policy, source, target, frame, index)
        assert phase == "free"
        assert route_waypoints(job, phase, source, target) == ()


def test_trace_replans_once_at_issue_and_defers_stop_until_off_connector(routing_jobs, monkeypatch, tmp_path):
    path = ["floor_lkf_turn"] * 3 + [
        "route_lkf_up", "floor_diag_lkf_upper", "route_diag_s5", "floor_diag_wyndham",
        "route_wyndham_s", "floor_wyndham_low_turn", "route_wyndham_m",
        "route_wyndham_m", "floor_wellington_wyndham", "floor_wellington_wyndham",
    ]
    person = dict(roster_index=0, origin="resident", initial=True, arrival_frame=0,
                  position=[0, 0, 0], destination="queen_east", activity=None)
    job = dict(routing_jobs["u1"], fps=1, issue_frame=3, stop_frame=10, frames=len(path),
               external_nodes=[], resident_nodes={"resident": "lkf_turn"}, sensors=[],
               population=dict(roster=[person], resident_release_frames={"0": 1}))
    monkeypatch.setitem(sys.modules, "lkf_gate2_native", native)
    monkeypatch.setitem(sys.modules, "urban_gate1_sdk", SimpleNamespace(
        begin_dwell=lambda agent: None, clear_point=None, samples=None,
        stable_bytes=lambda value: json.dumps(value).encode(), checksum=lambda path: "mock"))
    state = SimpleNamespace(frame=0)
    clears, goals = [], []
    agent = SimpleNamespace(
        get_id=lambda: 1, has_target_waypoint=lambda: False, get_speed=lambda: 1,
        get_current_floor_id=lambda: path[state.frame - 1],
        get_position=lambda: SimpleNamespace(get_x=lambda: 0, get_y=lambda: 0, get_z=lambda: 0),
        clear_tasks=lambda: clears.append(state.frame),
        add_task_as_active=lambda task: goals.append((state.frame, task)), add_task_as_last=lambda task: None,
    )

    def move():
        state.frame += 1
        return SimpleNamespace(get_deleted_agents=lambda: [])

    sim = SimpleNamespace(is_done=lambda: False, request_new_agent=lambda request: agent,
                          create_agents=lambda: [agent] if state.frame == 0 else [],
                          choose_agent_targets=lambda: None, move_agents=move, get_all_agents=lambda: [agent])
    mm = SimpleNamespace(SeekPortalTask=lambda portal, reset: portal, ExitTask=lambda: None, Vec3d=lambda *p: p,
                         AgentRequest=lambda floor: SimpleNamespace(set_profile=lambda p: None,
                                                                    set_position=lambda p: None))
    gates = SimpleNamespace(policy=native.Policy(job["action"], 3, 10, 1), denied_approaches=Counter(),
                            prepare=lambda *args: None, wave_closed=lambda *args: False,
                            observe_entry=lambda *args: None, finish_frame=lambda *args: None, finish=lambda: {})
    receipt = trace(mm, sim, "profile", job, tmp_path, {obj: obj for obj in path},
                    {"floor_lkf_turn": "floor_lkf_turn"}, {k: k for k in job["portals"]}, gates)
    assert clears == [1, 3, 12]
    assert goals == [(1, "queen_east"), (3, "wp:diag_lkf_upper"), (12, "queen_east")]
    assert receipt["max_mass_residual"] == receipt["route_audit_errors"] == 0


@pytest.mark.parametrize(("departed", "desired", "passes"), [
    (681, 682, True), (673, 682, True), (518, 682, False),
    (95, 100, True), (94, 100, False), (647, 682, False), (648, 682, True), (0, 0, False),
])
def test_smoke_clearance_requires_at_least_95_percent(departed, desired, passes):
    receipt = {"departed": departed, "desired_arrivals": desired}
    if passes:
        lkf._check_smoke_clearance(receipt)
    else:
        with pytest.raises(ValueError, match=r"Incomplete LKF smoke clearance: .*requires >= 95%"):
            lkf._check_smoke_clearance(receipt)


def test_lkf_run_and_evaluate_use_sealed_evidence_without_launching_sdk(tmp_path, monkeypatch):
    preset = probe.validate_preset(read(SETTINGS / "presets" / f"{GATE2}.json"), adapter=lkf.ADAPTER)
    out = tmp_path / "native_banks" / "lkf_g2"
    design = probe._design(ROOT, preset, out=out)
    identity = digest(design)
    launches = []
    def fake_native(folder, job, products, worker, environment_key):
        launches.append(worker.name)
        assert Path(job["source_dir"]).is_absolute()
        assert Path(job["source_dir"]) == worker.parent
        folder.mkdir(parents=True, exist_ok=True)
        mode = job["mode"]
        write(folder/f"{mode}_job.json", job)
        for f in products:
            (folder/f).write_text("offline fixture", encoding="utf8")
        receipt = {"success": True}
        if mode == "build":
            receipt.update(model_sha256=sha(folder/"controls.mm"),
                           native_polarities=dict.fromkeys(job["layout"]["endpoints"]))
        else:
            write(folder/"observations.json", {"issue_time":180,"observations":[
                {"camera":"queen_east_public","observed_at":175,"available_at":178}]})
            receipt.update(sqlite_quick_check="ok", simulation_threads=8, max_mass_residual=0, exit_errors=0,
                           departed=95, desired_arrivals=100,
                           native_database_sha256=sha(folder/"people.mmdb"),
                           public_observation_sha256=sha(folder/"observations.json"),
                           preissue_state_sha256=digest(["mock prefix"]))
            write(folder/"gate1_process.json", dict(threads=8,exit_code=0,other_console_pids_at_start=[]))
        r = f"{mode}_receipt.json"
        write(folder/r,receipt)
        write(folder/f"{mode}_files.json", {f:sha(folder/f) for f in [*products,r]})
        return receipt
    def fake_replay(folder, job, *args, **kwargs):
        row = dict(facility="diag_s1",metric="density_people_m2",value=0,threshold=3,exceedance=False,
                   first_exceed_s=None,max_continuous_s=0,cumulative_s=0,phase="none",grid_complete=True)
        return dict(facility_summaries=[row],margin=0,J=42,effective=False,
                    peak_zone_people={},zone_person_s={},terminal_unserved=0)
    monkeypatch.setattr(lkf.massmotion,"run_native_job",fake_native)
    monkeypatch.setattr(lkf_replay,"replay_branch",fake_replay)
    assert lkf._collect(ROOT,out,design,identity,1,run=True) == 1
    assert launches == ["lkf_control_geometry_sdk.py"] + ["lkf_gate1_sdk.py"]*6
    assert lkf._collect(ROOT,out,design,identity,1,run=False) == 1
    assert len(launches) == 7
    report = probe._evaluate(out,design,identity)
    assert report["included_in_main_denominator"] is report["formal_benchmark_allowed"] is False
    assert report["candidates"][0]["observed_regime"] == "0"
    (out/"n/g2s/c0/u4/people.mmdb").write_bytes(b"damaged after sealing")
    with pytest.raises(ValueError,match="Changed sealed native LKF files"):
        lkf._collect(ROOT,out,design,identity,1,run=False)

