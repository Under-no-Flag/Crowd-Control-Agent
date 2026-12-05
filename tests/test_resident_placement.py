from copy import deepcopy
from itertools import combinations
from math import dist

import pytest
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

from crowd_control_agent.provenance import digest
from crowd_control_agent.simulation import resident_placement as placement
from crowd_control_agent.simulation.resident_placement_sdk import ResidentSlots, ResidentStartSimulation


def rectangle(x):
    return {"vertices": [[x,0,1],[x+3,0,1],[x+3,3,1],[x,3,1]], "faces": [[0,1,2],[0,2,3]]}


def test_resident_slots_preserve_all_roster_inputs_and_clearance():
    origins = list(placement.FLOORS)
    floors = [floor for names in placement.FLOORS.values() for floor in names]
    residents = [{"roster_index": i, "origin": origins[i%2], "initial": True, "arrival_frame": 0}
                 for i in range(40)]
    roster = [*residents, {"roster_index": 40, "origin": "external", "initial": False, "arrival_frame": 1}]
    job = {"activity_nodes": dict.fromkeys(origins), "seed": 22, "worker_sha256": "old", "roster": roster,
           "roster_sha256": digest(roster), "pieces": [{"id": n, "geometry": rectangle(4*i)} for i,n in enumerate(floors)]}
    settings = {"method": placement.METHOD, "radius_m": .25, "min_pair_allowance_m": .01,
                "wall_clearance_m": .35, "preferred_pair_spacing_m": .70}
    original = deepcopy(job)
    a = placement.prepare_job(job, settings)
    b = placement.prepare_job(job, settings)
    assert original == job and a["roster"] == roster and a["roster_sha256"] == original["roster_sha256"]
    assert a["resident_plan_sha256"] == b["resident_plan_sha256"] and a["base_worker_sha256"] == "old"
    assigned = [r for group in a["resident_plan"]["assignments"].values() for r in group]
    assert {r[0] for r in assigned} == {r["roster_index"] for r in residents}
    assert all(dist(a[2:4], b[2:4]) >= .52-1e-8 for a,b in combinations(assigned,2))
    assert all(r[1] in placement.FLOORS[roster[r[0]]["origin"]] for r in assigned)
    crowded = [{**residents[0], "roster_index": i} for i in range(200)]
    with pytest.raises(ValueError, match="cannot fit"):
        placement.prepare_job({**job, "roster": crowded}, settings)


def test_geometry_holes_and_native_footprint_are_respected():
    mesh = {"vertices": [[0,0,0],[5,0,0],[5,5,0],[0,5,0],[2,2,0],[3,2,0],[3,3,0],[2,3,0]],
            "faces": [[0,1,5],[0,5,4],[1,2,6],[1,6,5],[2,3,7],[2,7,6],[3,0,4],[3,4,7]]}
    polygon = unary_union([Polygon([mesh["vertices"][i][:2] for i in f]) for f in mesh["faces"]])
    inside = placement.walkable_interior(mesh, .35)
    for phase in ((0., 0.), (2/3, 1/3)):
        points = placement.lattice(inside, "floor", .52, phase)
        assert points and all(polygon.covers(Point(x,y)) and
                              polygon.boundary.distance(Point(x,y)) >= .35 - 1e-7 for _,x,y,_ in points)
    packed = placement.packed_floor(inside, "floor", .52)
    assert len(packed) >= len(placement.lattice(inside, "floor", .52))
    assert all(polygon.covers(Point(x,y).buffer(.25)) for _,x,y,_ in packed)
    assert all(dist(a[1:3], b[1:3]) >= .52-1e-8 for a,b in combinations(packed,2))
    slots = ResidentSlots([[7,"floor",1.,1.,0.],[9,"floor",2.,1.,0.]], .5)
    assert slots.next_free([(1.1,1.,0.)]) is None
    assert slots.next_free([]) == ("floor",(1.,1.,0.))
    assert slots.next_free([(1.,1.,0.)]) == ("floor",(2.,1.,0.))
    assert slots.next_free([]) is None


def test_native_birth_hold_only_applies_to_initial_creation_step():
    from types import SimpleNamespace

    log = []
    resident = SimpleNamespace(get_id=lambda: 12)
    tick = SimpleNamespace(get_created_agents=lambda: [resident], get_deleted_agents=lambda: [])
    engine = SimpleNamespace(request_new_agent=lambda request: resident, step=lambda: (log.append("step"), tick)[1])
    native = ResidentStartSimulation(engine, 1, lambda agent: log.append("native dwell"))
    assert native.request_new_agent(None) is resident
    assert native.step() is tick
    native.request_new_agent(None)
    native.step()
    assert log == ["native dwell", "step", "step"]
