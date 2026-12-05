from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
from shapely import Polygon

from crowd_control_agent.analysis.urban_passage_audit import completed_crossings
from crowd_control_agent.evaluation.urban_gate2_replay import persistent
from crowd_control_agent.experiments.urban_frontage_panel import clipped_frontage
from crowd_control_agent.experiments.urban_gate2_reversal import compare_worlds
from crowd_control_agent.experiments.urban_route_construction import add_street_journeys, world_design
from crowd_control_agent.provenance import read
from crowd_control_agent.simulation.urban_gate2 import audit_actuation
from crowd_control_agent.simulation.urban_gate2_diversion import ApproachDiversions
from crowd_control_agent.simulation.urban_gate2_native import wave_quota


def test_spatial_persistence_marks_only_complete_cell_episodes():
    states = np.array([[True, False, True, True, True], [False, True, True, False, True]])
    assert persistent(states, 3).tolist() == [[False, False, True, True, True], [False] * 5]


def test_frontage_samples_preserve_walkable_support_and_native_orientation():
    floor = {"vertices": [[0, 0, 6], [4, 0, 6], [0, 4, 6]], "faces": [[0, 1, 2]]}
    mesh = clipped_frontage(floor, [[.5, .5], [1.5, .5], [1.5, 1.5], [.5, 1.5]])
    triangles = [Polygon([mesh["vertices"][i][:2] for i in face]) for face in mesh["faces"]]
    assert all(triangle.exterior.is_ccw for triangle in triangles)
    assert all(point[2] == 6 for point in mesh["vertices"])
    assert sum(t.area for t in triangles) == pytest.approx(1)
    with pytest.raises(ValueError, match="outside"):
        clipped_frontage(floor, [[2, 2], [4, 2], [4, 4], [2, 4]])


def test_completed_crossing_audit_excludes_turnbacks_and_counts_prefix_entrants(tmp_path):
    path = tmp_path/"events.csv"
    path.write_text("frame,roster_index,event,from,to\n"
                    "8,0,transition,floor_s,route_main_slope\n"
                    "11,1,transition,floor_n,route_main_slope\n"
                    "13,0,transition,route_main_slope,floor_n\n"
                    "14,1,transition,route_main_slope,floor_n\n", encoding="utf8")
    geometry = {"links": [{"id": route, "a": "s", "b": "n"}
                          for route in ("main_slope", "western_bypass", "eastern_bypass")]}
    measured = completed_crossings(tmp_path, {"fps": 5, "issue_frame": 10}, geometry)["main_slope"]
    assert measured["south_to_north"] == {"through_crossings": 1, "peak_30s_people_min": 2, "peak_60s_people_min": 1}
    assert measured["north_to_south"]["through_crossings"] == 0
    assert measured["returned_to_entry"] == 1


def test_gate2_distinguishes_safe_ranking_from_a_crossover_with_unsafe_arms():
    opposed = ("u1a", "u1b")
    def world(first_safe, second_safe, first_cost, second_cost):
        rows = {action: {"safe": safety, "J_person_s": cost, "effective": True, "unserved_at_end": 0}
                for action, safety, cost in zip(opposed, (first_safe, second_safe), (first_cost, second_cost))}
        return {"prefix_group": "same", "actions": rows, "forecast_outside_band": {},
                "initial_residents_unplaced_at_issue": 0}
    pair = {"x": world(True, False, 1, 2), "y": world(False, True, 2, 1)}
    packets = {"x": {"camera": 2}, "y": {"camera": 2}}
    result, = compare_worlds(pair, packets, opposed)
    assert result["safety_reversal"] and result["raw_cost_crossover"] and not result["safe_ranking_reversal"]
    pair = {"x": world(True, True, 1, 2), "y": world(True, True, 2, 1)}
    assert compare_worlds(pair, packets, opposed)[0]["safe_ranking_reversal"]
    assert not compare_worlds(pair, {**packets, "y": {"camera": 3}}, opposed)[0]["safe_ranking_reversal"]


def test_route_construction_preserves_existing_roster_and_every_arrival_slot():
    root = Path(__file__).resolve().parents[1]
    setup = read(root/"config/experiments/presets/paper_b_itaewon_route_construction.json")
    journeys = setup["street_journeys"]
    variants = world_design(setup["contrasts"][:1])
    shared = {"roster_index": 0, "arrival_frame": 4, "route": "background"}
    activities = {"existing": "N_WEST_HOLD"}
    def plan(world):
        job = {"roster": [dict(shared)], "issue_frame": 100, "fps": 5, "duration_frames": 1000, "seed": 11,
               "activity_nodes": activities,
               "pieces": [{"role": "test_portal", "id": "test_" + n} for n in ("N_CORE", "N_WEST_HOLD")]}
        return add_street_journeys(job, world, journeys)
    north, south = map(plan, variants)
    assert north["roster"][0] == south["roster"][0] == shared
    assert activities == {"existing": "N_WEST_HOLD"}
    tracks = lambda job: [(r["arrival_frame"], r["origin"]) for r in job["roster"][1:]]
    assert tracks(north) == tracks(south)
    assert len(north["roster"]) == len(south["roster"]) == 85
    assert north["roster_sha256"] != south["roster_sha256"]
    assert sum(row.get("activity") == "N_CORE" for row in north["roster"]) == 36
    assert sum(row.get("activity") == "N_CORE" for row in south["roster"]) == 6


def test_wave_quota_preserves_integer_headcounts_and_red_phase():
    assert wave_quota(49, 50, 350, 5, 30, 15, 1.2) is None
    quotas = [wave_quota(frame, 50, 350, 5, 30, 15, 1.2) for frame in range(50, 350, 5)]
    assert quotas[:5] == [1, 1, 1, 1, 2]
    assert sum(quotas[:15]) == 18
    assert quotas[15:30] == [0] * 15
    assert quotas[:30] == quotas[30:]
    assert wave_quota(350, 50, 350, 5, 30, 15, 1.2) is None


def test_closed_gate_without_affected_walkers_is_not_diversion_evidence():
    root = Path(__file__).resolve().parents[1]
    scene = read(root / "config/experiments/scenes/itaewon_mode_b.json")
    base = {"roster_sha256": "same_roster", "seed": 17, "simulation_threads": 6,
            "actuation": {"action": "u0", "state_errors": [], "forbidden_new_entries": [],
                          "route_entries": [], "wave": None}}
    blocked = {**base, "actuation": {**base["actuation"], "action": "u1a", "start_frame": 5, "stop_frame": 10,
               "state_changes": [[5, "main_slope", "south_to_north", False],
                                 [10, "main_slope", "south_to_north", True]]}}
    result = audit_actuation({"u0": base, "u1a": blocked}, scene)
    assert not result["pass_gate"]
    assert not result["actions"]["u0"]["probed_requirements_passed"]
    assert not result["actions"]["u1a"]["checks"]["observed_legal_diversion"]
    assert not result["actions"]["u3"]["native_run"]
    with pytest.raises(ValueError, match="common pedestrian roster"):
        audit_actuation({"u0": base, "u1a": {**blocked, "seed": 18}}, scene)


def test_approach_rerouting_uses_shortest_legal_option_and_restores_activity():
    rerouter = ApproachDiversions.__new__(ApproachDiversions)
    rerouter.mode = "sdk"
    rerouter.mm = SimpleNamespace(SeekPortalTask=lambda target, _: target, ExitTask=lambda: "exit")
    rerouter.ports = {"food_street": "food", "north_west": "exit_west"}
    rerouter.choices = {"west": (("west_south", 1, 1), ("west_north", 2, 2), 52),
                        "east": (("east_south", 3, 3), ("east_north", 4, 4), 72)}
    rerouter.orders = {}
    rerouter.no_path = set()
    values = {"west_south": 8, "east_south": 12, "food": 4}
    sim = SimpleNamespace(exists_path_to=lambda *_: True,
                          get_distance_along_path_to=lambda goal, *_: values[goal])
    tasks = []
    agent = SimpleNamespace(has_current_goal=lambda: True, get_current_goal_id=lambda: "food",
                            get_position=lambda: 0, get_current_floor_id=lambda: 0,
                            clear_tasks=tasks.clear, add_task_as_active=tasks.append, add_task_as_last=tasks.append)
    row = {"destination": "north_west", "activity": "food_street", "roster_index": 14}
    rerouter.redirect(sim, 30, 11, agent, row, uphill=True)
    assert tasks == ["west_south", "west_north", "food"]
    assert rerouter.receipt()["orders"][0]["restored_goal"] == "food_street"


def test_graph_cost_respects_the_approach_and_original_goal():
    rerouter = ApproachDiversions.__new__(ApproachDiversions)
    rerouter.entrance = ("south", "north")
    rerouter.ends = {"west": ("west_south", "west_north")}
    rerouter.nodes = {"south": [0, 0, 0]}
    rerouter.goal_nodes = {"food_street": "food"}
    rerouter.graph = {"south": [("west_south", 42)], "west_south": [],
                      "west_north": [("food", 12)], "food": []}
    rerouter.distances = {}
    point = SimpleNamespace(get_x=lambda: 3, get_z=lambda: 4, get_y=lambda: 0)
    assert rerouter._graph_cost("west", True, point, "food_street", 51) == 110
