"""Replay registered demand with distributed arrival support on the existing floors."""

from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from random import Random
import sys

from shapely import Polygon
from shapely.geometry.polygon import orient

from ..config.experiment import identifier
from ..evaluation import urban_route_construction as evaluation
from ..orchestration.native_capacity import MAX_WORKERS, THREADS
from ..provenance import digest, exclusive, freeze, read, sha
from ..simulation.urban_control_geometry import STATION_SOURCE
from ..simulation.urban_gate1 import build_roster, run_trial, verify_trial
from .urban_bank import repository_commit, require
from .urban_gate2_reversal import forecast_support
from .urban_native_controls import verify_pilot


def clipped_frontage(floor, vertices):
    """Intersect a convex frontage with native walkable triangles without crossing holes."""
    boundary = Polygon(vertices)
    require(boundary.is_valid and boundary.area > 0 and boundary.equals(boundary.convex_hull),
            "A frontage must be a valid convex polygon")
    points, cells = floor["vertices"], floor["faces"]
    elevation = points[0][2]
    require(all(abs(z - elevation) < 1e-6 for _, _, z in points), "An arrival frontage must be on a level floor")
    mesh = {"vertices": [], "faces": []}
    clipped = 0.0
    for face in cells:
        fragment = boundary.intersection(Polygon([points[i][:2] for i in face]))
        if fragment.area < 1e-7:
            continue
        require(fragment.geom_type == "Polygon" and not fragment.interiors, "Invalid native frontage fragment")
        ring = list(orient(fragment, sign=1.0).exterior.coords)[:-1]
        first = len(mesh["vertices"])
        mesh["vertices"].extend([[x, y, elevation] for x, y in ring])
        mesh["faces"].extend([[first, first + i, first + i + 1] for i in range(1, len(ring) - 1)])
        clipped += fragment.area
    require(clipped >= .9 * boundary.area, "The proposed frontage extends outside its existing walkable floor")
    return mesh


def distribute(job, frontages, origins, folder, seed, activities=None):
    job["folder"] = str(folder.resolve())
    job["seed"] = seed
    pieces = {piece["id"]: piece for piece in job["pieces"]}
    for node, boundary in frontages.items():
        floor = pieces["floor_" + node]
        footprint = pieces["test_" + node]
        footprint["geometry"] = clipped_frontage(floor["geometry"], boundary)
        job["activity_nodes"][node] = node
    activities = activities or {}
    for change in activities.values():
        destination = change["to"]
        if destination is not None:
            require("test_" + destination in pieces and destination not in frontages,
                    "The visit requires an existing portal separate from the arrival frontage")
            job["activity_nodes"][destination] = destination
    moved = set()
    changed = {flow: [] for flow in activities}
    for person in job["roster"]:
        flow = person["route"]
        if flow in origins:
            require(person["arrival_frame"] >= job["issue_frame"], "A frontage change must preserve the issued arrival roster")
            person["origin"] = origins[flow]
            moved.add(flow)
        if flow not in activities:
            continue
        change = activities[flow]
        if person["activity"] != change["from"] or person["destination"] != change.get("required_exit", person["destination"]):
            continue
        require(person["arrival_frame"] >= job["issue_frame"], "The itinerary change must preserve the issued arrival roster")
        person["activity"] = change["to"]
        changed[flow].append(person)
    require(moved == set(origins) and set(origins.values()) <= set(frontages), "A frontage move did not match a future cohort")
    require(all(changed.values()), "A registered visit change did not match a future cohort")
    exits = {piece["node"] for piece in pieces.values() if piece["role"] == "portal"}
    for flow, change in activities.items():
        if "alternate_exit" in change:
            exit_node, share = change["alternate_exit"], change["alternate_share"]
            require(exit_node in exits and 0 <= share <= 1, "Specify a registered alternate exit and a valid proportion")
            count = round(len(changed[flow]) * share)
            for person in Random(change["mix_seed"]).sample(changed[flow], count):
                person["destination"] = exit_node
    job["roster_sha256"] = digest(job["roster"])
    if frontages or origins or activities or "frontage_variant" not in job:
        job["frontage_variant"] = {"frontages": frontages, "origin_changes": origins}
    if activities:
        job["frontage_variant"]["activity_changes"] = activities
    return job


def reschedule_future_arrivals(job, schedules):
    cut, fps = job["issue_frame"], job["fps"]
    for flow, window in schedules.items():
        required = {"start_after_issue_s", "arrival_window_s"}
        require(required <= set(window) <= required | {"from_after_issue_s"}
                and all(type(value) is int for value in window.values()),
                f"Use a whole-second start and width for {flow}")
        start = cut + window["start_after_issue_s"] * fps
        width = window["arrival_window_s"] * fps
        tail = cut + window.get("from_after_issue_s", 0) * fps
        source = [row for row in job["roster"] if row["route"] == flow]
        cohort = [row for row in source if row["arrival_frame"] >= tail]
        require(cohort and all(not row["initial"] and row["arrival_frame"] >= cut for row in source)
                and cut <= tail <= start < start + width <= job["duration_frames"],
                f"Arrival retiming must cover a registered future cohort: {flow}")
        for i, person in enumerate(cohort):
            person["arrival_frame"] = start + (2 * i + 1) * width // (2 * len(cohort))
    job["roster"].sort(key=lambda row: row["arrival_frame"])
    for i, person in enumerate(job["roster"]):
        person["roster_index"] = i
    # distribute() seals the final roster after the frontage changes.
    job["future_arrival_schedules"] = {**job.get("future_arrival_schedules", {}), **schedules}


def replace_future_background(job, scene, protocol, history, background):
    require(not forecast_support(background, history), "The revised station pulse exceeds its issued range")
    cut = job["issue_frame"]
    original_prefix = [row for row in job["roster"] if row["arrival_frame"] < cut]
    roster = build_roster(scene, protocol, history, background, issue_anchored_resident_dwell=True)
    for row in roster:
        if row["origin"] == "S_STATION":
            row["origin"] = STATION_SOURCE
    flows = {row["id"] for row in scene["routes"]}
    roster.extend(row for row in job["roster"] if row["route"] not in flows)
    roster.sort(key=lambda row: row["arrival_frame"])
    for i, row in enumerate(roster):
        row["roster_index"] = i
    require([row for row in roster if row["arrival_frame"] < cut] == original_prefix,
            "A prospective background change altered the issued roster")
    job["roster"] = roster
    job["prospective_background"] = background
    return job


def command(args, preset):
    required = ("plan", "register", "qualify", "evaluate", "verify")
    require(args.stage in required and args.config is None and args.bank_dir is None
            and not any(getattr(args, key) for key in ("initializer", "policy", "assessment"))
            and args.workers in ((None, 1, MAX_WORKERS) if args.stage == "qualify" else (None,)),
            "Use the registered geometry variant with plan, register, qualify, evaluate or verify")
    root = args.workspace.resolve()
    out = (args.out or root/"artifacts/unified").resolve() / identifier(preset["id"])
    archive = root/preset["source_archive"]
    source = read(archive/"route_enrollment.json")
    report = read(archive/"route_construction_result.json")
    require(source["native_threads"] == report["native_threads"] == THREADS and report["formal_benchmark_allowed"] is False,
            "The frontage experiment requires a qualified development source")
    actions = source["actions"]
    worlds = [row for row in source["worlds"] if row["id"] in preset["source_worlds"]]
    require(worlds and {row["id"] for row in worlds} == set(preset["source_worlds"]), "Unknown development world")
    scene, protocol = (read(root/preset[key]) for key in ("scene", "protocol"))
    overrides = preset.get("future_background", {})
    extension = preset.get("clearance_extension_s", 0)
    require(type(extension) is int and extension >= 0, "Use a nonnegative whole-second clearance extension")
    histories, backgrounds = {}, {}
    if overrides:
        require(set(overrides) <= {"station_pulse_people", "station_share_to_north_west", "south_horizontal_rate_multiplier"},
                "Only postdecision forecast variables may be changed")
        archive_root = root/preset["calibration_archive"]
        recipe = archive_root/"calibration/recipes.json"
        require(sha(recipe) == read(archive_root/"release.json")["files"]["calibration/recipes.json"],
                "Changed development calibration recipes")
        histories = {row["id"]: row for row in read(recipe)["histories"] if row["split"] == "calibration"}
        backgrounds = {group["id"]: {**group["background"], **overrides} for group in source["preset"]["groups"]}
    sources = {}
    for world in worlds:
        for action in actions:
            path = archive/"native"/world["id"]/action["id"]
            verify_trial(path)
            sources[path.relative_to(archive).as_posix()] = sha(path/"gate1_launch.json")
    seed = preset.get("seed", source["seed"])
    enrollment = out/"route_enrollment.json"
    snapshot = out/"planner_snapshot.py"
    planner = Path(__file__)
    if args.stage in ("evaluate", "verify") and snapshot.is_file():
        require(sha(snapshot) == read(enrollment)["planner_sha256"], "Changed archived frontage planner")
        planner = snapshot
    contract = {"preset": preset, "base_commit": repository_commit(root), "source_report_sha256": sha(archive/"route_construction_result.json"),
                "source_enrollment_sha256": sha(archive/"route_enrollment.json"), "source_branches": sources,
                "scene_sha256": sha(root/preset["scene"]), "protocol_sha256": sha(root/preset["protocol"]),
                "planner_sha256": sha(planner), "development_only": True, "worlds": worlds,
                "actions": actions, "scoring": source["scoring"], "seed": seed, "native_threads": THREADS}
    if overrides:
        contract["calibration_recipe_sha256"] = sha(recipe)
    plan = {"enrollment": str(enrollment), "source_branches": len(sources), "threads": THREADS}
    if args.stage == "plan":
        return plan

    def planned(world, action):
        relative = Path("native")/world["id"]/action["id"]
        folder = out/relative
        job = read(archive/relative/"gate1_job.json")
        if overrides:
            replace_future_background(job, scene, protocol, histories[job["history_id"]], backgrounds[world["prefix_group"]])
        if extension:
            job["main_evaluation_end_frame"] = job["duration_frames"]
            job["duration_frames"] += extension * job["fps"]
        if preset.get("future_arrival_schedules"):
            reschedule_future_arrivals(job, preset["future_arrival_schedules"])
        return folder, distribute(job, preset["frontages"], preset["origin_changes"], folder, seed,
                                  preset.get("activity_changes"))

    with exclusive(out):
        if args.stage == "register":
            freeze(enrollment, contract)
            if not snapshot.exists():
                snapshot.write_bytes(planner.read_bytes())
            require(sha(snapshot) == contract["planner_sha256"], "Changed archived frontage planner")
            return plan
        require(read(enrollment) == contract and (args.stage == "qualify" or args.reference.resolve() == enrollment),
                "Changed frontage panel or release")
        if args.stage == "qualify":
            with ThreadPoolExecutor(max_workers=args.workers or MAX_WORKERS) as pool:
                pending = {pool.submit(run_trial, *planned(world, action)): (world["id"], action["id"])
                           for world in worlds for action in actions}
                for task in as_completed(pending):
                    print(*pending[task], "departed", task.result()["departed"], file=sys.stderr, flush=True)
            for world in worlds:
                folder = out/"native"/world["id"]
                freeze(folder/"actuation_verified.json", verify_pilot(folder, actions))
            return {**plan, "completed_branches": len(pending)}
        return evaluation.evaluate(out, planned, scene, protocol, contract, args.stage == "verify")
