"""Qualify matched developmental demand panels on the archived urban control model."""

from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from random import Random
import sys

from ..config.experiment import identifier
from ..evaluation import urban_route_construction as evaluation
from ..orchestration.native_capacity import MAX_WORKERS, THREADS
from ..provenance import digest, exclusive, freeze, read, sha
from ..simulation.urban_gate1 import run_trial
from .urban_acceptance import candidate
from .urban_bank import repository_commit, require
from .urban_gate2_reversal import forecast_support
from .urban_native_controls import branch_job, verify_pilot


def with_cohorts(job, cohorts, key, demand_seed):
    """Enter new trips with fixed release times and plausible destinations on the existing network."""
    fps, cut = job["fps"], job["issue_frame"]
    portals = {piece["node"] for piece in job["pieces"] if piece["role"] == "portal"}
    footprints = {piece["id"] for piece in job["pieces"] if piece["role"] == "test_portal"}
    job["activity_nodes"] = dict(job["activity_nodes"])
    ids = {row["route"] for row in job["roster"]}
    for index, cohort in enumerate(cohorts):
        flow = identifier(cohort["id"])
        size = cohort["people"]
        start = cut + cohort["start_after_issue_s"] * fps
        width = cohort["arrival_window_s"] * fps
        destinations = cohort["destinations"]
        origin = cohort["origin"]
        share = cohort["first_share"][key]
        require(flow not in ids and type(size) is int and size > 0 and type(start) is int and type(width) is int
                and cut <= start < start + width <= job["duration_frames"] and 0 <= share <= 1
                and len(destinations) in (1, 2) and (len(destinations) == 2 or share == 1),
                f"Invalid or duplicate future cohort {flow}")
        ids.add(flow)
        for node in [origin, *(d["visit"] for d in destinations if d.get("visit"))]:
            if node not in portals and node not in job["activity_nodes"]:
                require("test_" + node in footprints, f"Unknown visit or origin footprint {node}")
                job["activity_nodes"][node] = node
        require(all(d["exit"] in portals for d in destinations), f"Unknown destination from {origin}")
        ranks = list(range(size))
        Random(demand_seed + index).shuffle(ranks)
        first = set(ranks[:round(size * share)])
        for slot in range(size):
            choice = destinations[0 if slot in first else 1]
            job["roster"].append({"arrival_frame": start + (2 * slot + 1) * width // (2 * size),
                                  "route": flow, "origin": origin, "destination": choice["exit"],
                                  "activity": choice.get("visit"), "initial": False, "dwell_frames": 0})
    job["roster"].sort(key=lambda row: row["arrival_frame"])
    for i, row in enumerate(job["roster"]):
        row["roster_index"] = i
    job["roster_sha256"] = digest(job["roster"])
    return job


def command(args, preset):
    stages = ("plan", "register", "qualify", "evaluate", "verify")
    require(args.stage in stages and args.config is None and args.bank_dir is None
            and not any(getattr(args, key) for key in ("initializer", "policy", "assessment"))
            and args.workers in ((None, 1, MAX_WORKERS) if args.stage == "qualify" else (None,)),
            "Use plan, register, qualify, evaluate or verify for the development panel")
    root = args.workspace.resolve()
    out = (args.out or root/"artifacts/unified").resolve() / identifier(preset["id"])
    previous = read(root/preset["reversal_preset"])
    native_preset = read(root/previous["native_preset"])
    parent = read(root/native_preset["parent"])
    scene, protocol, splits, _, identity = candidate(root, parent, root/parent["candidate_archive"])
    archive = root/previous["native_archive"]
    registered = read(archive/"release.json")
    model = archive/"model/controls.mm"
    model_hash = sha(model)
    require(model_hash == read(model.parent/"build_files.json")[model.name] and registered["native_threads"] == THREADS,
            "The development panel requires the registered control model and threads")
    scene = {**scene, "model": str(model), "model_sha256": model_hash, "simulation_threads": THREADS}
    histories = {h["id"]: h for h in splits["calibration"]}
    cases = {}
    for group in preset["groups"]:
        history = histories[group["history"]]
        require(not forecast_support(group["background"], history), "Future demand is outside the issued forecast")
        for key in group["alternatives"]:
            name = f"{identifier(group['id'])}-{identifier(key)}"
            require(name not in cases, f"Duplicate development world {name}")
            cases[name] = (history, group, key)
    require(bool(cases), "Register at least one development world")
    settings = {**previous["scoring"], "south_approach_flows": [*previous["scoring"]["south_approach_flows"],
                                                               *preset.get("south_approach_flows", [])]}
    actions = {a["id"]: a for a in scene["actions"]}
    action_ids = preset["actions"]
    require(len(set(action_ids)) == len(action_ids) and set(action_ids) <= set(actions)
            and action_ids[0] == "u0" and set(settings["opposed_actions"]) <= set(action_ids), "Invalid action menu")
    seed = preset["seed"]
    reserved = {seed for split in splits.values() for h in split for k in ("history_seed", "search_seeds", "certification_seeds",
                                                                         "evaluation_seeds")
                for seed in ([h[k]] if k == "history_seed" else h[k])}
    require(type(seed) is int and 0 < seed <= 2**31 - 1 and seed not in reserved, "Use a separate pilot seed")
    contract = {"model_sha256": model_hash, "control_release_sha256": sha(archive/"release.json"),
                "candidate_identity": identity, "base_commit": repository_commit(root), "seed": seed,
                "preset": preset, "source_sha256": sha(Path(__file__)), "scoring": settings, "native_threads": THREADS,
                "actions": [actions[a] for a in action_ids], "development_only": True,
                "worlds": [{"id": name, "prefix_group": group["id"]} for name, (_, group, _) in cases.items()]}
    reference = out/"route_enrollment.json"
    if args.stage == "plan":
        return {"enrollment": str(reference), "native_branches": len(cases) * len(action_ids), **contract}

    def planned(world, action):
        name = world["id"]
        history, group, key = cases[name]
        folder = out/"native"/name/action["id"]
        job = branch_job(root, folder, scene, protocol, history, {"id": name, **group["background"]}, seed,
                         registered["layout"], action)
        cohorts = [preset["cohorts"][identifier(ident)] for ident in group["cohorts"]]
        return folder, with_cohorts(job, cohorts, key, history["history_seed"] + 715)

    with exclusive(out):
        if args.stage == "register":
            freeze(reference, contract)
            return {"enrollment": str(reference), "worlds": len(cases), "actions": action_ids, "native_threads": THREADS}
        require(read(reference) == contract and (args.stage == "qualify" or args.reference.resolve() == reference),
                "The registered development panel or reference has changed")
        if args.stage == "qualify":
            with ThreadPoolExecutor(max_workers=args.workers or MAX_WORKERS) as pool:
                tasks = {pool.submit(run_trial, *planned(world, action)): (world["id"], action["id"])
                         for world in contract["worlds"] for action in contract["actions"]}
                for task in as_completed(tasks):
                    receipt = task.result()
                    print(*tasks[task], "departed", receipt["departed"], file=sys.stderr, flush=True)
            for world in contract["worlds"]:
                folder = out/"native"/world["id"]
                freeze(folder/"actuation_verified.json", verify_pilot(folder, contract["actions"]))
            return {"native_branches": len(tasks), "worlds": len(cases)}
        return evaluation.evaluate(out, planned, scene, protocol, contract, args.stage == "verify")
