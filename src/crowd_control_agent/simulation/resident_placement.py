"""Place the registered initial stock on its existing walkable floor meshes."""
from collections import defaultdict
from functools import lru_cache
from itertools import combinations
from math import atan2, ceil, cos, degrees, floor, hypot, radians, sin, sqrt
from pathlib import Path
from random import Random
from xml.etree import ElementTree
import json
import csv
import gzip
import sqlite3
from contextlib import closing

import numpy as np
from shapely import contains_xy, union_all
from shapely.affinity import rotate
from shapely.geometry import Point, Polygon

from ..provenance import digest, exclusive, freeze, sha
from . import urban_gate1
from .massmotion import run_native_job


METHOD = "native_profile_resident_slots"
PROFILE = "Pedestrians"
# The original activity-floor support is also checked inside the native interpreter.
FLOORS = {"north_west_food_street": ("floor_N_WEST_HOLD", "floor_N_WEST_ALLEY", "floor_N_WEST"),
          "north_east_food_street": ("floor_N_EAST_ALLEY", "floor_N_EAST", "floor_N_CORE")}
MIN_PAIR_ALLOWANCE_M = .01
PREFERRED_PAIR_SPACING_M = .70
WORKER = Path(__file__).with_name("resident_placement_sdk.py")


def policy(model):
    objects = ElementTree.parse(model).getroot().find("Objects")
    profiles = [obj for obj in objects if obj.find("Name").get("v") == PROFILE
                and obj.find("ObjectSubType").get("v") == "Profile"]
    if len(profiles) != 1:
        raise ValueError("Expected exactly one registered pedestrian profile")
    distribution = profiles[0].find("Attributes/AttrProfileRadiusDistribution/Data")
    radii = json.loads(distribution.find("Values").get("v"))
    if distribution.find("Type").get("v") != "Constant" or len(radii) != 1 or not 0 < radii[0] < 1:
        raise ValueError("The resident initializer requires a known constant native body radius")
    return {"method": METHOD, "profile": PROFILE, "radius_m": radii[0], "min_pair_allowance_m": MIN_PAIR_ALLOWANCE_M,
            "wall_clearance_m": max(radii[0] + MIN_PAIR_ALLOWANCE_M, PREFERRED_PAIR_SPACING_M / 2),
            "preferred_pair_spacing_m": PREFERRED_PAIR_SPACING_M,
            "floor_support": {k: list(v) for k, v in FLOORS.items()},
            "layout": "triangular lattice with fixed wall clearance; fit orientation and phase to separated floors as needed; seeded farthest-first ordering",
            "native_preparation_frames": 0, "experimental_first_frame": "resident creation on the original native clock"}


def walkable_interior(mesh, wall_clearance):
    vertices = mesh["vertices"]
    # The registered residential floors are horizontal. A sloped support needs
    # a surface interpolator before it can accept this initializer.
    elevation = vertices[0][2]
    if any(abs(p[2]-elevation) > 1e-6 for p in vertices):
        raise ValueError("The registered resident support is not a horizontal floor")
    polygon = union_all([Polygon([vertices[i][:2] for i in face]) for face in mesh["faces"]])
    return polygon.buffer(-wall_clearance), elevation


def lattice(interior, name, spacing, phase=(0., 0.)):
    inside, elevation = interior
    if inside.is_empty:
        return []
    left, bottom, right, top = inside.bounds
    height = spacing*sqrt(3)/2
    points = []
    shift_x, shift_y = phase[0]*spacing, phase[1]*height
    for row in range(ceil((bottom-shift_y)/height), floor((top-shift_y)/height)+1):
        offset = (row % 2)*spacing/2 + shift_x
        y = row*height + shift_y
        xs = np.arange(ceil((left-offset)/spacing), floor((right-offset)/spacing)+1)*spacing+offset
        points.extend((name, float(x), y, elevation) for x in xs[contains_xy(inside, xs, y)])
    return points


@lru_cache(maxsize=8)
def _interiors(serialized, wall_clearance):
    meshes = json.loads(serialized)
    return {name: walkable_interior(mesh, wall_clearance) for name, mesh in meshes.items()}


def packed_floor(interior, name, spacing):
    shape, elevation = interior
    if shape.is_empty:
        return ()
    centre = (shape.centroid.x, shape.centroid.y)
    a, b = list(shape.minimum_rotated_rectangle.exterior.coords)[:2]
    bearing = degrees(atan2(b[1]-a[1], b[0]-a[0])) % 90
    height = spacing*sqrt(3)/2
    best = ()
    for angle in dict.fromkeys((0., bearing, bearing+30., 15., 30., 45.)):
        rotated = rotate(shape, -angle, origin=centre)
        left, bottom, right, top = rotated.bounds
        col, row = np.meshgrid(np.arange(floor(left/spacing)-2, ceil(right/spacing)+1),
                               np.arange(floor(bottom/height)-1, ceil(top/height)+1))
        xs = (col + row%2 / 2)*spacing
        ys = row*height
        cosine, sine = cos(radians(angle)), sin(radians(angle))
        for i in range(6):
            for j in range(6):
                x, y = xs + spacing*i/6, ys + height*j/6
                keep = contains_xy(rotated, x, y)
                if np.count_nonzero(keep) <= len(best):
                    continue
                dx, dy = x[keep]-centre[0], y[keep]-centre[1]
                world_x = centre[0] + cosine*dx - sine*dy
                world_y = centre[1] + sine*dx + cosine*dy
                best = tuple((name, float(px), float(py), elevation) for px, py in zip(world_x, world_y))
    return best


@lru_cache(maxsize=128)
def support(serialized, origin, spacing, wall_clearance, translated):
    interiors = _interiors(serialized, wall_clearance)
    # Independent orientations are valid only where different floors cannot
    # create an inter-floor overlap, including between the two activities.
    if translated and all(abs(z-v) >= .8 or a.distance(b) >= spacing for (a,z),(b,v) in combinations(interiors.values(), 2)):
        return tuple(p for name in FLOORS[origin] for p in packed_floor(interiors[name], name, spacing))
    phases = [(0., 0.)]
    if translated:
        phases = [(x/3, y/3) for x in range(3) for y in range(3)]
    options = (tuple(p for name in FLOORS[origin] for p in lattice(interiors[name], name, spacing, phase))
               for phase in phases)
    return max(options, key=len)


@lru_cache(maxsize=256)
def _ordered(candidates, seed, origin):
    if not candidates:
        return ()
    xy = np.asarray([p[1:3] for p in candidates])
    rng = Random(digest([seed, origin]))
    # Randomize ties by seed, without changing the origin mesh or body footprint.
    permutation = list(range(len(candidates)))
    rng.shuffle(permutation)
    xy = xy[permutation]
    nearest = np.full(len(xy), np.inf)
    result = []
    for _ in permutation:
        i = int(nearest.argmax())
        result.append(candidates[permutation[i]])
        nearest = np.minimum(nearest, ((xy-xy[i])**2).sum(axis=1))
        nearest[i] = -1
    return tuple(result)


def supports_key(job):
    names = {f for floors in FLOORS.values() for f in floors}
    meshes = {p["id"]: p["geometry"] for p in job["pieces"] if p["id"] in names}
    if set(meshes) != names:
        raise ValueError("Incomplete walkable floor support for initial residents")
    return json.dumps(meshes, sort_keys=True, separators=(",", ":"))


def prepare_job(job, settings):
    if settings["method"] != METHOD or set(job["activity_nodes"]) != set(FLOORS):
        raise ValueError("Unexpected resident initialization policy or activity origins")
    people = defaultdict(list)
    for row in job["roster"]:
        if row["initial"]:
            if row["arrival_frame"] != 0 or row["origin"] not in FLOORS:
                raise ValueError("Unexpected initial resident origin or birth frame")
            people[row["origin"]].append(row["roster_index"])
        elif row["origin"] in FLOORS:
            raise ValueError("The frozen source mixes residents and external arrivals at an activity origin")
    serialized = supports_key(job)
    assignments, spacings = {}, {}
    for origin in FLOORS:
        radius = settings["radius_m"]
        # Use the original admission spacing when the initial stock fits.
        # Otherwise choose the widest regular grid accommodating its fixed
        # count. Wall clearance is fixed independently of the density.
        minimum = 2*(radius + settings["min_pair_allowance_m"])
        maximum = max(minimum, settings["preferred_pair_spacing_m"])
        options = (value/100 for value in range(round(maximum*100), ceil(minimum*100)-1, -1))
        for spacing in options:
            candidates = support(serialized, origin, spacing, settings["wall_clearance_m"], False)
            if len(candidates) < len(people[origin]):
                candidates = support(serialized, origin, spacing, settings["wall_clearance_m"], True)
            if len(candidates) >= len(people[origin]):
                break
        else:
            raise ValueError("The declared stock cannot fit inside its registered native footprint support")
        spacings[origin] = spacing
        ordered = _ordered(candidates, job["seed"], origin)
        assignments[origin] = [[person, *position] for person, position in
                               zip(people[origin], ordered[:len(people[origin])], strict=True)]
    plan = {"policy": settings, "pair_spacing_m": spacings, "assignments": assignments}
    return {**job, "base_worker_sha256": job["worker_sha256"], "worker_sha256": sha(WORKER),
            "resident_plan": plan, "resident_plan_sha256": digest(plan)}


def run_prepared(folder, job):
    if sha(WORKER) != job["worker_sha256"]:
        raise ValueError("Changed native resident placement adapter")
    with exclusive(folder):
        receipt = run_native_job(folder, job, urban_gate1.PRODUCTS, WORKER, urban_gate1.ENVIRONMENT_KEY)
        freeze(folder/"resident_start.json", audit(folder, job, receipt))
        files = ("gate1_job.json", "gate1.log", "gate1_files.json", "gate1_process.json", "UrbanODLog.txt",
                 "resident_start.json")
        freeze(folder/"gate1_launch.json", {name: sha(folder/name) for name in files})
        return urban_gate1.verify_trial(folder)


def audit(folder, job, receipt):
    from ..evaluation.urban_gate2_replay import timing

    expected = {p["roster_index"]: p["origin"] for p in job["roster"] if p["initial"]}
    born, native_ids = {}, {}
    with (folder/"events.csv").open(encoding="utf8", newline="") as stream:
        for row in csv.DictReader(stream):
            if row["event"] == "initial":
                key = int(row["roster_index"])
                if key in born or expected.get(key) != row["from"]:
                    raise ValueError("Duplicate or changed initial resident identity")
                born[key] = int(row["frame"])
                native_ids[key] = int(row["agent_id"])
    cut = job["issue_frame"]
    first = {key for key, frame in born.items() if frame == 1}
    by_issue = {key for key, frame in born.items() if frame <= cut}
    _, _, missing, _ = timing(folder, job, receipt)
    if missing != len(expected)-len(by_issue):
        raise ValueError("Creation events and the independent cutoff ledger disagree")
    actual = {}
    at_cut = set()
    with gzip.open(folder/"trajectories.csv.gz", "rt", encoding="utf8", newline="") as stream:
        for row in csv.DictReader(stream):
            frame = int(row["frame"])
            if frame > cut:
                break
            if frame not in (1, cut):
                continue
            key = int(row["roster_index"])
            if key not in expected:
                continue
            if frame == 1:
                if key in actual:
                    raise ValueError("Duplicate first-frame resident")
                actual[key] = (row["object"], *(float(row[k]) for k in ("x_m", "y_m", "z_m")))
            if frame == cut and row["activity"] == "voluntary_dwell":
                at_cut.add(key)
    if set(actual) != first:
        raise ValueError("First-frame resident identities disagree between events and trajectories")
    result = {"registered": len(expected), "created_on_first_frame": len(first), "created_by_issue": len(by_issue),
              "missing_at_issue": missing, "resident_dwellers_present_at_issue": len(at_cut),
              "initial_ids_sha256": digest(sorted(expected)), "first_frame_ids_sha256": digest(sorted(first)),
              "first_frame_positions_sha256": digest(sorted(actual.items())), "cutoff_ids_sha256": digest(sorted(at_cut)),
              "roster_sha256": receipt["roster_sha256"], "public_observation_sha256": receipt["public_observation_sha256"],
              "preissue_state_sha256": receipt["preissue_state_sha256"], "conservation_residual": receipt["max_mass_residual"]}
    if "resident_plan" not in job:
        return result
    plan = job["resident_plan"]
    radius = plan["policy"]["radius_m"]
    if receipt["resident_plan_sha256"] != digest(plan):
        raise ValueError("Native engine did not acknowledge the assigned resident positions")
    if receipt["native_preparation_frames"] != plan["policy"]["native_preparation_frames"] or receipt["database_issue_frame_index"] != cut-1:
        raise ValueError("Unexpected native-to-experimental frame offset")
    with closing(sqlite3.connect((folder/"people.mmdb").resolve().as_uri()+"?mode=ro", uri=True)) as connection:
        lifetimes = {aid: (first_frame, last_frame) for aid, first_frame, last_frame in
                     connection.execute("SELECT AgentID, FirstFrame, LastFrame FROM AgentLifetimes")}
    if any(lifetimes[aid][0] != born[key]-1 for key, aid in native_ids.items()):
        raise ValueError("Native database and roster events disagree on the resident creation frame")
    db_at_cut = {key for key, aid in native_ids.items() if lifetimes[aid][0] <= cut-1 <= lifetimes[aid][1]}
    assigned = {r[0]: tuple(r[1:]) for rows in plan["assignments"].values() for r in rows}
    if set(assigned) != set(expected):
        raise ValueError("The resident plan differs from the roster")
    meshes = json.loads(supports_key(job))
    polys = {name: union_all([Polygon([mesh["vertices"][i][:2] for i in face]) for face in mesh["faces"]])
             for name, mesh in meshes.items()}
    surface_errors = overlap_pairs = 0
    for key, (surface, x, y, z) in actual.items():
        point = Point(x, y)
        # The native trajectory coordinates are rounded to four decimals.
        if (surface != assigned[key][0] or not polys[surface].covers(point)
                or polys[surface].boundary.distance(point) < radius-.0002):
            surface_errors += 1
        for other, (_, a, b, c) in actual.items():
            if other < key and abs(z-c) < .8 and hypot(x-a, y-b) < 2*radius-.0002:
                overlap_pairs += 1
    result.update(plan_sha256=digest(plan), native_preparation_frames=0, database_issue_frame_index=cut-1,
                  database_residents_present_at_issue=len(db_at_cut),
                  first_frame_footprint_errors=surface_errors, first_frame_overlap_pairs=overlap_pairs,
                  quality_passed=first == by_issue == at_cut == db_at_cut == set(expected) and surface_errors == overlap_pairs == 0
                  and receipt["max_mass_residual"] == receipt["exit_errors"] == 0)
    return result
