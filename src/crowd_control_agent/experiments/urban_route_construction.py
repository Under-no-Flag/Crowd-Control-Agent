"""Construct matched OD contrasts on the frozen Itaewon control model."""

from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from random import Random
import sys

from ..config.experiment import identifier
from ..orchestration.native_capacity import MAX_WORKERS, THREADS
from ..provenance import digest, exclusive, freeze, read, sha
from ..simulation.urban_gate1 import run_trial
from .urban_acceptance import candidate
from .urban_bank import require
from .urban_gate2_reversal import forecast_support
from .urban_native_controls import branch_job, verify_pilot


NORTHBOUND = "south_street_visitors"
SOUTHBOUND = "north_street_departures"


def world_design(contrasts):
    worlds = []
    for pair in contrasts:
        low, high = pair["cross_slope_shares"]
        if not 0 <= low < high <= 1 or abs(low + high - 1) > 1e-10:
            raise ValueError("Use complementary directional shares assigned to the same arrival cohorts")
        for direction, shares in (("northbound", [high, low]), ("southbound", [low, high])):
            worlds.append({"id": f"{identifier(pair['id'])}-{direction}", "prefix_group": pair["id"],
                           "shares": shares, "arrivals_per_origin": pair["arrivals_per_origin"],
                           "arrival_window_s": pair["arrival_window_s"]})
    return worlds


def add_street_journeys(job, world, journeys):
    """Keep arrival slots fixed across paired worlds and change only their OD choice."""
    cut, fps = job["issue_frame"], job["fps"]
    start = cut + journeys["start_after_issue_s"] * fps
    count, width = world["arrivals_per_origin"], world["arrival_window_s"] * fps
    if type(count) is not int or count < 1 or not cut <= start < start + width <= job["duration_frames"]:
        raise ValueError("Street cohorts must arrive inside the post-decision evaluation window")
    groups = (
        (NORTHBOUND, journeys["northbound_origin"], journeys["northbound_exit"],
         journeys["south_local_exit"], journeys["northbound_activity"]),
        (SOUTHBOUND, journeys["southbound_origin"], journeys["southbound_exit"], journeys["north_local_exit"], None),
    )
    # The north origin and central visit reuse the model's existing test portal polygons.
    floor_names = {piece["id"] for piece in job["pieces"] if piece["role"] == "test_portal"}
    job["activity_nodes"] = dict(job["activity_nodes"])
    for node in (journeys["southbound_origin"], journeys["northbound_activity"]):
        if "test_" + node not in floor_names:
            raise ValueError(f"No registered portal footprint at {node}")
        job["activity_nodes"][node] = node
    for index, ((flow, origin, cross_exit, local_exit, cross_activity), share) in enumerate(
        zip(groups, world["shares"], strict=True)
    ):
        ranks = list(range(count))
        Random(job["seed"] + 227 + index).shuffle(ranks)
        crosses = set(ranks[:round(count * share)])
        for slot in range(count):
            cross = slot in crosses
            job["roster"].append({"arrival_frame": start + (2 * slot + 1) * width // (2 * count),
                                  "route": flow, "origin": origin, "destination": cross_exit if cross else local_exit,
                                  "activity": cross_activity if cross else None, "initial": False, "dwell_frames": 0})
    job["roster"].sort(key=lambda row: row["arrival_frame"])
    for ordinal, row in enumerate(job["roster"]):
        row["roster_index"] = ordinal
    job["roster_sha256"] = digest(job["roster"])
    job["street_journey_design"] = {"world": world, "journeys": journeys}
    return job


def command(args, preset):
    require(args.stage in ("plan", "register", "qualify", "evaluate", "verify") and args.config is None
            and args.workers in ((None, 1, MAX_WORKERS) if args.stage == "qualify" else (None,))
            and not any(getattr(args, key) for key in ("initializer", "policy", "assessment", "bank_dir")),
            "Use plan, register, qualify, evaluate or verify for the registered route contrasts")
    root = args.workspace.resolve()
    out = (args.out or root/"artifacts/unified").resolve() / identifier(preset["id"])
    prior = read(root/preset["reversal_preset"])
    native_preset = read(root/prior["native_preset"])
    parent = read(root/native_preset["parent"])
    scene, protocol, splits, _, _ = candidate(root, parent, root/parent["candidate_archive"])
    archive = root/prior["native_archive"]
    registered_model = read(archive/"release.json")
    model = archive/"model/controls.mm"
    model_sha = sha(model)
    require(model_sha == read(model.parent/"build_files.json")[model.name] and
            registered_model["native_threads"] == THREADS, "Changed model or thread enrollment")
    scene = {**scene, "model": str(model), "model_sha256": model_sha, "simulation_threads": THREADS}
    history, = (row for row in splits["calibration"] if row["id"] == preset["calibration_history"])
    background = preset["background"]
    require(not forecast_support(background, history), "Background exceeds its issue-time forecast")
    worlds = world_design(preset["contrasts"])
    require(len({world["id"] for world in worlds}) == len(worlds) and worlds, "Duplicate or missing route worlds")
    settings = {**prior["scoring"], "south_approach_flows": [*prior["scoring"]["south_approach_flows"], NORTHBOUND]}
    acts = [a for a in scene["actions"] if a["id"] in ("u0", *settings["opposed_actions"])]
    journeys = preset["street_journeys"]
    engine = Path(__file__).parents[1] / "simulation"
    contract = {"model_sha256": model_sha, "native_layout_sha256": sha(archive/"release.json"),
                "planner_sha256": sha(Path(__file__)), "history_sha256": digest(history),
                "actuator_sources": {name: sha(engine/name) for name in
                                    ("urban_gate2_native.py", "urban_gate2_diversion.py", "urban_gate2_fifo.py")},
                "seed": preset["comparison_seed"], "native_threads": THREADS, "actions": acts,
                "background": background, "street_journeys": journeys, "scoring": settings, "worlds": worlds,
                "development_only": True}
    enrollment = out/"route_enrollment.json"
    if args.stage == "plan":
        return {"enrollment": str(enrollment), **contract}

    def planned(world, action):
        folder = out/"native"/world["id"]/action["id"]
        pilot = {**background, "id": world["id"]}
        job = branch_job(root, folder, scene, protocol, history, pilot, contract["seed"],
                         registered_model["layout"], action)
        return folder, add_street_journeys(job, world, journeys)

    with exclusive(out):
        if args.stage == "register":
            freeze(enrollment, contract)
            return {"enrollment": str(enrollment), **contract}
        require(read(enrollment) == contract and (args.stage == "qualify" or args.reference.resolve() == enrollment),
                "The registered route contrast inputs changed")
        if args.stage == "qualify":
            with ThreadPoolExecutor(max_workers=args.workers or MAX_WORKERS) as pool:
                tasks = {pool.submit(run_trial, *planned(w, a)): (w["id"], a["id"]) for w in worlds for a in acts}
                for job in as_completed(tasks):
                    receipt = job.result()
                    print(*tasks[job], "departed", receipt["departed"], file=sys.stderr, flush=True)
            for world in worlds:
                folder = out/"native"/world["id"]
                freeze(folder/"actuation_verified.json", verify_pilot(folder, acts))
            return {"completed_worlds": len(worlds), "native_branches": len(tasks)}
        from ..evaluation.urban_route_construction import evaluate
        return evaluate(out, planned, scene, protocol, contract, args.stage == "verify")
