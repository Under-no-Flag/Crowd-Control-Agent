"""Bund R4 v3 Track B probe checks without a MassMotion license."""
import ast
import csv
import json
from pathlib import Path
import runpy
import sqlite3
import subprocess
import sys
from unittest.mock import MagicMock

import numpy as np
import pytest

from crowd_control_agent.evaluation.waterfront import audit_v3
from crowd_control_agent.experiments.waterfront import real_v3 as v3
from crowd_control_agent.provenance import digest, read, sha, write
from crowd_control_agent.simulation.waterfront import demand, geometry, rules_v3 as rules

ROOT = Path(__file__).resolve().parents[1]


def config(stage):
    return read(ROOT / f"config/experiments/presets/bund_r4_real_v3_{stage}.json")


def test_endpoints_and_clock():
    for name in ("rules_v3.py", "native_sdk_v3.py"):
        ast.parse((Path(rules.__file__).parent / name).read_text(), feature_version=(3, 7))
    ends = [(n, d) for n, ch in demand.CHANNEL.items() for d in (0, 1) if rules.controlled(ch, n, d)]
    assert len(ends) == 18
    assert [(n, d) for n, d in ends if "Ramp07" in n] == [("BC_Ramp07_1", 0), ("BC_Ramp07_3", 1)]
    assert all(("BC_ChenYiWestStair", d) in ends for d in (0, 1))
    with pytest.raises(ValueError):
        rules.admission("unknown", "5", 0, 1)
    for i, aid in enumerate(rules.ACTIONS_V3):
        down, up = [("", ""), ("", ""), ("56", "47"), ("456", "7"), ("56", "47"), ("456", "7")][i]
        for ch in ("N", "S", "CY", *"456789"):
            for d in (0, 1):
                for t in (-1, 600, 899.8):
                    assert rules.admission(aid, ch, d, t)
                for k in range(3000):
                    assert rules.admission("open", ch, d, k/5)
                    if ch in ("N", "S"):
                        expected = k % 600 < 300 if not i else k % 300 < (100 if i >= 4 else 150)
                    elif ch == "CY":
                        expected = True
                    else:
                        expected = ch not in (up if d else down)
                    assert rules.admission(aid, ch, d, k/5) == expected


@pytest.fixture(scope="module", params=["l0", "l1", "l1c"])
def matrix(request):
    ctx, screen = v3.prepare(ROOT, config(request.param))
    return request.param, ctx, screen, dict(v3.jobs(ctx))


def test_guide_portals(matrix):
    _, ctx, _, work = matrix
    geo = ctx.geometry
    guides = geo["guide_portals"]
    assert set(guides) == {"WG_" + side + ch for side in "ab" for ch in "3456789"}
    sizes = (4., 3.5, 3., 2.5, 2., 1.5, 1.15)
    for key, portal in guides.items():
        target = geo["targets"]["WT_" + key[3:]]
        assert portal["xyz"] == target["xyz"] and portal["floor"] == target["floor"]
        poly = geo["polys"][portal["floor"]]
        x, _, z = portal["xyz"]
        dx, dz = portal["half_xz"]
        assert dx in sizes and dz in sizes
        assert poly.covers(v3.sh.box(x-dx, z-dz, x+dx, z+dz))
        assert dx * dz == max(i*j for i in sizes for j in sizes
                              if poly.covers(v3.sh.box(x-i, z-j, x+i, z+j)))
    for job in work.values():
        assert v3.b._native_job(job)["guide_portals"] == guides


def test_exit_portals(matrix):
    _, ctx, _, work = matrix
    geo = ctx.geometry
    exits = geo["exit_portals"]
    assert set(exits) == {"WT_north", "WT_south", "WT_west", "WT_bend", "WT_park",
                          "WT_mid", "WT_gallery", "WT_square", "WT_river"}
    sizes = (5., 4., 3., 2., 1.15)
    for key, spot in exits.items():
        target = geo["targets"][key]
        assert spot["floor"] == target["floor"] and spot["xyz"] == target["xyz"]
        poly = geo["polys"][spot["floor"]]
        x, _, z = spot["xyz"]
        dx, dz = spot["half_xz"]
        assert dx in sizes and dz in sizes
        box = v3.sh.box(x-dx, z-dz, x+dx, z+dz)
        assert poly.covers(box) and poly.boundary.disjoint(box)
        assert dx * dz == max(i*j for i in sizes for j in sizes
                              if poly.covers(v3.sh.box(x-i, z-j, x+i, z+j)))
    for job in work.values():
        assert v3.b._native_job(job)["exit_portals"] == exits


def test_sdk_exit_ids(matrix, monkeypatch, tmp_path):
    job = v3.b._native_job(next(iter(matrix[3].values())))
    sdk = MagicMock()
    project = sdk.Project.open.return_value
    project.get_portal.side_effect = lambda key: MagicMock(get_id=lambda: "original:" + key)
    created = {}

    def create(name, mesh):
        created[name] = MagicMock(get_id=lambda: "new:" + name)
        return created[name]

    project.create_portal.side_effect = create
    # Stop at the first gate query, before any simulation or database work.
    project.get_stairs.side_effect = SystemExit(0)
    path = tmp_path / "job.json"
    write(path, job)
    monkeypatch.setenv(v3.KEY, str(path))
    monkeypatch.setattr(sys, "path", sys.path.copy())
    monkeypatch.setitem(sys.modules, "massmotion_11_0", sdk)
    monkeypatch.setitem(sys.modules, "rules_v3", rules)
    with pytest.raises(SystemExit) as stopped:
        runpy.run_path(str(Path(rules.__file__).with_name("native_sdk_v3.py")))
    assert stopped.value.code == 0
    native = read(path)
    expected = {k: "original:" + k for k in native["targets"]}
    for k in native["exit_portals"]:
        created["WX_" + k].set_visible.assert_called_once_with(False)
        expected[k] = "new:WX_" + k
    expected.update({k: "new:" + k for k in native["guide_portals"]})
    sdk.SimulationOptions.return_value.add_extra_goals.assert_called_once_with(list(expected.values()))
    project.save.assert_not_called()
    project.save_as.assert_not_called()


@pytest.mark.parametrize("declared,visited,missing", [(True, True, 0), (False, True, 1), (True, False, 1)])
def test_replay_widened_exit(tmp_path, declared, visited, missing):
    gates = {f"G{i}": "N" for i in range(9)}
    job = dict(simulation_threads=8, fps=1, prefix=0, duration=2, action="open", edges={}, channels=gates,
               rows=[dict(at=0, floor="F", goal="WT_north")], targets={"WT_north": dict(floor="F")},
               exit_portals={"WT_north" if declared else "WT_south": {}})
    write(tmp_path/"gate1_job.json", job)
    write(tmp_path/"gate1_process.json", dict(threads=8, exit_code=0, started_unix_ns=0, finished_unix_ns=1))
    (tmp_path/"events.csv").write_text("agent,index,frame,event\n1,0,0,in\n1,0,1,out\n")
    (tmp_path/"frames.csv").write_text("k,due,born,gone,queue,live,held\n0,1,1,0,0,1,0\n1,1,1,1,0,0,0\n")
    db = sqlite3.connect(tmp_path/"people.mmdb")
    with db:
        db.executescript("""
            CREATE TABLE Population AS SELECT 0 FrameNumber, 1 PopulationCount UNION ALL SELECT 1,1;
            CREATE TABLE AgentInfo AS SELECT 1 AgentID, 1 DistanceTraveled;
            CREATE TABLE ObjectDB(ObjectID, ObjectName);
            INSERT INTO ObjectDB VALUES (1,'F'), (2,'WX_WT_north');
            CREATE TABLE CurrentFloorStatesRTree AS SELECT 1 AgentID, 0 FirstFrame, 1 LastFrame, 1 CurrentFloor;
            CREATE TABLE TargetActorStatesRTree(AgentID, FirstFrame, LastFrame, TargetActorID);
        """)
        if visited:
            db.execute("INSERT INTO TargetActorStatesRTree VALUES (1,0,1,2)")
        db.executemany("INSERT INTO ObjectDB VALUES (?,?)", [(g,g) for g in gates])
        for side in ("Ball", "Box"):
            db.execute(f"CREATE TABLE {side}GateStatesRTree AS SELECT ObjectID, 0 FirstFrame, 1 LastFrame, "
                       "2 GateState FROM ObjectDB WHERE ObjectName LIKE 'G%'")
    db.close()
    write(tmp_path/"gate1_receipt.json", dict(native_database_sha256=sha(tmp_path/"people.mmdb"),
          simulation_threads=8, success=True, issues=[], born=1, exits=1, failed=0, snapshots={},
          gate_checks=36, gate_ends={g+str(i): s for g in gates for i,s in enumerate(("Ball","Box"))},
          prefix_sha256="synthetic"))
    files = ("people.mmdb", "events.csv", "frames.csv")
    write(tmp_path/"gate1_files.json", {n: sha(tmp_path/n) for n in (*files, "gate1_receipt.json")})
    result, _, _ = audit_v3.verify_v3(tmp_path, job, files)
    assert result["anomalies"].get("missing_goal", 0) == missing


def test_matrix(matrix):
    stage, ctx, screen, work = matrix
    assert len(work) == ctx.preset["total_branches_planned"] == {"l0": 12, "l1": 36, "l1c": 18}[stage]
    if stage in ("l1", "l1c"):
        assert ctx.histories[f"{stage}_low_u0"]["west_exit_scale"] == (0.12 if stage == "l1" else 0.08)
        assert ctx.preset["seeds"] == [99000101]
        assert (ctx.preset["default_workers"], ctx.preset["simulation_threads"]) == (1, 4)
    assert ctx.adapter.capacity["resource_units"] == v3.UNITS == dict(u0=0, u1=1, u2=2, u3=2, u4=3, u5=3)
    assert ctx.adapter.capacity["follow_up_s"] == 900
    assert set(screen["paths"]) == {r["group"]+">"+r["goal"] for rows in ctx.rosters.values() for r in rows}
    for key, route in screen["paths"].items():
        assert set(route["actions"]) == set(ctx.actions)
        for aid, plan in route["actions"].items():
            blocked = any(not any(rules.admission(aid, ch, d, t) for t in range(120))
                          for ch, d, _ in route["open"]["crossings"])
            guided = aid in ("u2", "u3", "u4", "u5") and key in v3.GUIDE_6
            near_closed_down = aid in ("u2", "u4") and key == "up_B1>WT_west"
            orders = ctx.geometry["orders"][aid]
            if not (blocked or guided or near_closed_down):
                assert key not in orders
            turns = []
            for ch, d, _ in plan["wait_permitted"]["crossings"]:
                assert any(rules.admission(aid, ch, d, t) for t in range(120))
                if aid not in ("u0", "u1"):
                    assert (ch, d) not in (("5", 0), ("6", 0))
                if ch in "3456789" and (blocked or guided or near_closed_down):
                    for side in ("ba" if d else "ab"):
                        if (ch, d, side) == ("3", 1, "a"):
                            continue
                        turn = "WG_" + side + ch
                        if not turns or turns[-1] != turn:
                            turns.append(turn)
            assert orders.get(key, []) == turns
            assert all(t in ctx.geometry["guide_portals"] for t in turns)
    assert ctx.geometry["orders"]["u0"] == ctx.geometry["orders"]["u1"] == {}
    assert ctx.geometry["targets"]["WT_a6"]["floor"] == geometry.LOW
    for key, side in (("east>WT_square", 0), ("up_B2>WT_west", 1)):
        route = screen["paths"][key]["actions"]["u4"]["wait_permitted"]
        assert ("CY", side) in [(ch, d) for ch, d, _ in route["crossings"]]
    for aid in ("u2", "u3", "u4", "u5"):
        orders = ctx.geometry["orders"][aid]
        if aid in ("u2", "u4"):
            assert orders["up_V1>WT_north"] == orders["up_B1>WT_north"] == ["WG_b3"]
            assert orders["up_B1>WT_west"] == orders["up_V1>WT_west"] == ["WG_b5", "WG_a5"]
        else:
            assert "up_B1>WT_north" not in orders
            assert orders["east>WT_b4"] == ["WG_a3", "WG_b3"]
        assert "up_V2>WT_west" not in orders
        assert "up_B2>WT_south" not in orders
        south = screen["paths"]["up_B2>WT_south"]["actions"][aid]["wait_permitted"]
        assert south["crossings"][0][:2] == ("8", 1)
        for group in ("lo_up_n", "lo_up_s"):
            climbs = [r["actions"][aid]["wait_permitted"]["crossings"]
                      for k, r in screen["paths"].items() if k.startswith(group + ">")]
            assert len(climbs) == 3
            assert all(any(d == 0 and ch.isdigit() for ch, d, _ in route) for route in climbs)
            assert not any(ch in ("5", "6") and d == 0 for route in climbs for ch, d, _ in route)
        assert v3.GUIDE_6 == {"up_B2>WT_west", "up_V3>WT_west", "up_B3>WT_west"}
        for key in v3.GUIDE_6:
            assert ctx.geometry["orders"][aid][key] == ["WG_b6", "WG_a6"]
            route = screen["paths"][key]["actions"][aid]["wait_permitted"]
            assert route["crossings"][0][:2] == ("6", 1)
            assert all(ch != "5" for ch, _, _ in route["crossings"])
    slots = v3._upper_bay_slots(ctx.geometry["polys"][geometry.UP])
    assert len(set().union(*slots.values())) == sum(map(len, slots.values()))
    assert all(len(slots[k]) >= n for k, n in zip(v3.UPPER_BAYS, (500, 800, 500, 900, 500, 1200)))
    ground, visible = set(), set()
    for key, job in work.items():
        assert job["simulation_threads"] == (1 if sys.platform == "linux" else 4)
        assert (job["fps"], job["duration"], job["prefix"]) == (5, 900, 180)
        hid = key.split("/")[0]
        cell = ctx.histories[hid]
        rows = job["rows"]
        assert len(rows) == {"l0_cy_vert": 3050, "l0_surge_meter": 3800, "l1_low_u0": 638,
                             "l1_cross_only": 2400, "l1_meter_crit": 3120, "l1_north_blind": 3750,
                             "l1_outer_meter": 3050, "l1_dual_surge": 4650,
                             "l1c_low_u0": 472, "l1c_north_u2": 3500, "l1c_meter_u5": 3100}[hid]
        arrivals = [r for r in rows if r["group"].startswith("lo_up_")]
        assert len(arrivals) == cell["lower_to_upper_people"]
        assert all(900 <= r["at"] < 900 + cell["crossing_window_s"] * v3.FPS for r in arrivals)
        upper = [r for r in rows if r["kind"] == "upper"]
        assert all(r["at"] == 0 and r["release"] > 900 for r in upper)
        assert len(upper) == len({tuple(r["xyz"]) for r in upper})
        dwell = cell["upper_residual_dwell_s"] * v3.FPS
        delays = [(r["release"] - 900)/dwell for r in upper]
        assert .4 <= min(delays) < .65 and 1.35 < max(delays) <= 1.6
        east = [r for r in rows if r["group"] == "east" and r["at"] >= 900]
        assert len(east) == cell["eastbound_people"]
        assert all(r["goal"] != "WT_b4" and r["at"] < 900 + cell["crossing_window_s"]*5 for r in east)
        assert sum(r["goal"] in v3.UPPER_GOALS for r in east) == int(len(east)*cell["eastbound_upper_share"])
        if hid not in ("l1_low_u0", "l1c_low_u0"):
            ground.add(job["preissue_ground_digest"])
            visible.add(digest([(r["group"], r["xyz"]) for r in upper if r["group"].startswith("up_V")]))
            assert sum(r["kind"] != "upper" and r["at"] < 900 for r in rows) == 150
    assert len(ground) == len(visible) == 1


def test_lower_arrivals(matrix):
    _, ctx, _, _ = matrix
    cell = ctx.preset["cells"][0].copy()
    preissue = cell.get("preissue", ctx.preset["preissue_fixed"])
    cell.pop("lower_to_upper_people")

    def roster(**changes):
        return v3.population_v3(ctx.geometry["polys"], ctx.geometry["targets"], dict(cell, **changes),
                                preissue, ctx.seeds[0], ctx.protocol)

    baseline = roster()
    assert baseline == roster(lower_to_upper_people=0)
    rows = roster(lower_to_upper_people=9)
    assert [r for r in rows if not r["group"].startswith("lo_up_")] == baseline
    assert [r for r in rows if r["at"] < 900] == [r for r in baseline if r["at"] < 900]
    for group, x, z, count, third in (("lo_up_n", 36, -19, 5, "WT_bend"), ("lo_up_s", 42, 111, 4, "WT_gallery")):
        visitors = [r for r in rows if r["group"] == group]
        assert len(visitors) == count
        for i, r in enumerate(visitors):
            assert r["kind"] == "boundary" and r["floor"] == geometry.LOW and r["origin"] == group
            assert r["xyz"] == [x, geometry.LEVEL[geometry.LOW], z] and not r["via"] and r["release"] == 0
            assert r["goal"] == ("WT_park", "WT_mid", third, "WT_park")[i % 4]
            assert r["at"] == 900 + (2*i+1)*cell["crossing_window_s"]*v3.FPS//(2*count)
    for invalid in (-1, 1.5, True):
        with pytest.raises(ValueError, match="lower_to_upper_people"):
            roster(lower_to_upper_people=invalid)


def test_prefix_scope(matrix):
    stage, ctx, _, work = matrix
    prefixes = dict(ground={}, rosters={}, packets={}, trajectories={})
    for key, job in work.items():
        hid, seed, _ = key.split("/")
        rec = dict(preissue_ground_digest=job["preissue_ground_digest"],
                   prefix_roster_digest=job["prefix_roster_digest"], packet_sha256=hid,
                   receipt={"receipt": {"prefix_sha256": hid}})
        v3._check_prefixes(prefixes, ctx, key, job, rec)
        assert prefixes["packets"][hid + "/" + seed] == hid
    assert len(prefixes["ground"]) == (2 if stage in ("l1", "l1c") else 1)
    assert len(prefixes["packets"]) == len(ctx.histories)
    with pytest.raises(ValueError, match="camera packet"):
        v3._check_prefixes(prefixes, ctx, key, job, dict(rec, packet_sha256="changed"))
    with pytest.raises(ValueError, match="ground roster"):
        v3._check_prefixes(prefixes, ctx, key, dict(job, preissue_ground_digest="changed"),
                           dict(rec, preissue_ground_digest="changed"))


@pytest.mark.parametrize("stage,count", [("l0", 12), ("l1", 36), ("l1c", 18)])
def test_cli(stage, count, tmp_path):
    result = subprocess.run([sys.executable, "-m", "crowd_control_agent.cli", "plan", "--preset",
                             "bund_r4_real_v3_"+stage, "--out", str(tmp_path)],
                            cwd=ROOT, capture_output=True, text=True, check=True)
    info = json.loads(result.stdout)
    assert info["branches"] == count and info["max_native_path"] < 185
    assert info["od_pairs"] == 31
    assert info["workers"] == (24 if sys.platform == "linux" else 1)


def test_camera_boundaries(tmp_path):
    job = dict(fps=5, prefix=180)
    xyz = [(0, 2, z) for z in (-100, -50, 15, 75, 155, 215)] + [(0, 1.99, 30), (-2, -1, -1)]
    n = len(xyz)
    write(tmp_path/"gate1_receipt.json", dict(success=True, issues=[]))
    with (tmp_path/"events.csv").open("w", newline="") as f:
        csv.writer(f).writerows([["frame", "event"], *[[0, "in"] for _ in xyz]])
    with (tmp_path/"frames.csv").open("w", newline="") as f:
        csv.writer(f).writerows([list("abcdefg"), *[[k, n, n, 0, 0, n, 0] for k in range(900)]])
    np.array([(k, i, *p, 0, 0) for k in range(4, 905, 5) for i, p in enumerate(xyz)],
             dtype=v3.b.measures.SAMPLES).tofile(tmp_path/"samples.bin")
    ground = v3.b.extract_public_packet(tmp_path, job)["observations"]
    (tmp_path/"observations.json").unlink()
    obs = v3.extract_public_packet_v3(tmp_path, job)["observations"]
    assert len(obs) == 7*18 and all(o["available_at"] <= 180 for o in obs)
    assert [o for o in obs if o["camera"] in v3.b.PUBLIC_CAMERAS] == ground
    for bay in ("V1", "V2", "V3"):
        assert [o["occupancy_people"] for o in obs if o["camera"] == "Upper_"+bay] == [1]*18


def test_effective():
    def used(aid, counts, events=()):
        return v3._effective_v3(aid, dict(control_counts=counts), events, {},
                                dict(controls_s=600, resource_units=v3.UNITS, resource_budget=4))
    assert used("u0", {})
    phase = [(1, "N", 0, 300, 305)]
    for aid in ("u1", "u2", "u3"):
        assert used(aid, {}, phase)
        for frame in (299, 450, 3000):
            assert not used(aid, {"N0": 1}, [(1, "N", 0, frame, frame+5)])
    for aid in ("u2", "u3", "u4", "u5"):
        stair4 = "40" if aid in ("u2", "u4") else "41"
        metered = aid in ("u4", "u5")
        assert not used(aid, {"N0": 1, "CY0": 1, "CY1": 1})
        for stair in ("40", "41", "51", "61", "70", "80"):
            active = stair in (stair4, "51", "61", "70")
            assert used(aid, {stair: 1, "CY0": 1, "CY1": 1}) == (active and not metered)
            for crossing in ("N0", "N1", "S0", "S1"):
                assert used(aid, {stair: 1, crossing: 1}) == active


def test_local_resume(tmp_path, monkeypatch, matrix):
    calls = []

    def launch(args, *, env, on_exit, **kwargs):
        calls.append(args)
        assert args[-2:] == ["--threads", "4"]
        assert args[-3].endswith("native_sdk_v3.py")
        native = read(env[v3.KEY])
        assert native["action"] == "u4"
        assert native["guide_portals"] == matrix[1].geometry["guide_portals"]
        assert native["exit_portals"] == matrix[1].geometry["exit_portals"]
        for name in v3.PRODUCTS:
            (tmp_path/name).write_bytes(b"synthetic")
        write(tmp_path/"gate1_receipt.json", dict(success=True, simulation_threads=4,
                                                 native_database_sha256=sha(tmp_path/"people.mmdb")))
        on_exit(dict(exit_code=0))
        return 0

    monkeypatch.setattr(v3.native_capacity, "launch_console", launch)
    job = dict(next(j for j in matrix[3].values() if j["action"]["id"] == "u4"), simulation_threads=4)
    assert v3._run_local_v3(tmp_path, job) == v3._run_local_v3(tmp_path, job)
    assert len(calls) == 1
    assert read(tmp_path/"gate1_process.json") == dict(exit_code=0, threads=4, host_slot_limit=1)
    with pytest.raises(ValueError, match="Changed native"):
        v3._run_local_v3(tmp_path, dict(job, action="u5"))


def test_synthetic_release(tmp_path):
    ctx, screen = v3.prepare(ROOT, config("l0"))
    work = dict(v3.jobs(ctx))
    workers = 24 if sys.platform == "linux" else 1
    execution = v3._execution(ctx, screen, work, workers)
    write(tmp_path/"execution.json", execution)
    spec = read(ROOT / v3.timing.report.FREEZE_RELPATH)["scenes"]["bund"]
    facilities = [dict(facility=f, metric=r["metric"], exceedance=False, grid_complete=True)
                  for r in spec["facility_registry"] for f in r["facilities"]]
    events = [(1, "N", 1, 1499, 3001), (2, "S", 0, 1500, 3000)]
    packet = dict(issue_time=180, observations=[
        dict(camera=name, observed_at=t, available_at=t, occupancy_people=t,
             forward_crossings_people=1, reverse_crossings_people=i)
        for t in range(10, 181, 10)
        for i, name in enumerate((*v3.b.PUBLIC_CAMERAS, "Upper_V1", "Upper_V2", "Upper_V3"))
    ])
    for key, job in work.items():
        folder = tmp_path/"t"/key
        folder.mkdir(parents=True)
        for name in v3.PRODUCTS:
            (folder/name).write_bytes(b"synthetic")
        with (folder/"passages.csv").open("w", newline="") as stream:
            csv.writer(stream).writerows([list("abcde"), *events])
        write(folder/"observations.json", packet)
        write(folder/"gate1_job.json", v3.b._native_job(job))
        aid = job["action"]["id"]
        proc = dict(threads=ctx.threads, exit_code=0, host_slot_limit=workers, affinity=dict(cpu=40, last_mask=[40]))
        write(folder/"gate1_process.json", proc)
        native = dict(success=True, seed=job["seed"], action=aid, simulation_threads=ctx.threads,
                      population_sha256=job["population_sha256"], native_database_sha256=sha(folder/"people.mmdb"),
                      issues=[], anomalies={}, failed=0, max_mass_residual=0, remaining=0, outside=0,
                      born=len(job["rows"]), exits=len(job["rows"]), prefix_sha256="same",
                      gate_checks=18*5400, gate_ends={str(i): "Ball" for i in range(18)})
        write(folder/"gate1_receipt.json", native)
        products = {n: sha(folder/n) for n in (*v3.PRODUCTS, "gate1_receipt.json")}
        write(folder/"gate1_files.json", products)
        receipt = dict(receipt=native, products=products, process=proc, job_sha256=execution["jobs"][key])
        record = dict(receipt=receipt, facilities=facilities, packet_sha256=digest(packet),
                      score=dict(margin=0, effective=True, J=600 if aid == "u4" else 1000),
                      channel_diagnostics=v3.channel_diagnostics(events), passages_sha256=sha(folder/"passages.csv"),
                      preissue_ground_digest=job["preissue_ground_digest"], prefix_roster_digest=job["prefix_roster_digest"],
                      flows={ch: v3.b.audit.roll(events, 5, 900, ch) for ch in (*v3.b.replay.CHANNELS, "CY")},
                      stats=dict(runtime_s=10, cy_counts=dict(CY0=0, CY1=0), queues={"40": dict(peak_tail=5)},
                                 surface={s: dict(sustained=3) for s in ctx.adapter.capacity["grid_surfaces"]},
                                 control_counts=dict(N0=0, N1=1, S0=1, S1=0)))
        path = tmp_path/"scores"/key/"result.json"
        write(path, record)
        write(path.with_suffix(".sha256"), sha(path))
    result = v3.evaluate("evaluate", tmp_path, ctx, work, screen)
    assert result["feasible"] == {hid: ["u4"] for hid in ("l0_cy_vert", "l0_surge_meter")}
    assert read(tmp_path/"release.json")["summary"]["ruleset"] == "Tax-S/M-Mitig"
    assert read(tmp_path/"release.json")["camera_means"] == {
        hid + "/99000101": dict(Upper_V1=95, Upper_V2=95, Upper_V3=95, C1=18, C2=36, C3=54, C4=72)
        for hid in ("l0_cy_vert", "l0_surge_meter")
    }
    assert not list(tmp_path.rglob("people.mmdb")) and not list(tmp_path.rglob("samples.bin"))
    for stage in ("verify", "report"):
        assert v3.evaluate(stage, tmp_path, ctx, work, screen) == result
    for name, count in (("cells", 2), ("branches", 12), ("channel_diagnostics", 24), ("facility_breakdown", 12)):
        with (tmp_path/(name+".csv")).open(encoding="utf-8-sig") as stream:
            rows = list(csv.DictReader(stream))
            assert len(rows) == count
    assert rows[0]["N_in600"] == "1" and rows[0]["S_in600"] == "0"
    assert rows[0]["CY_peak_60s"] == "0" and rows[0]["MainPlatform_sustained_s"] == "3"

