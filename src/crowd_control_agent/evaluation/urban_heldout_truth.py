"""Reduce sealed native hold-out groups to paired physical reference facts."""

from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict
from pathlib import Path
from time import sleep
import sys

from ..analysis import urban_capacity
from ..experiments import urban_gate2_reversal
from ..experiments.urban_bank import require
from ..experiments.urban_heldout_truth import native_path
from ..experiments.urban_native_controls import verify_pilot
from ..orchestration import urban_wine
from ..orchestration.native_capacity import MAX_WORKERS
from ..provenance import digest, exclusive, freeze, read, sha, write
from ..simulation.urban_control_geometry import STATION_SOURCE
from ..simulation.urban_gate1 import FPS, build_roster
from . import open_scene_metric_replay as capacity_replay
from . import open_scene_metrics as metrics
from . import point_truth_quality
from . import urban_gate2_replay, urban_route_construction


def _sealed_input(out, history, seed, arm):
    folder = native_path(out, history, seed, arm)
    return {"launch": sha(folder / "gate1_launch.json"), "products": sha(folder / "gate1_files.json")}


def _score_group(out, inputs, history, seed, source, *, expected_closed_links=(),
                 branch_folder=None, paired_reference=None):
    """Optionally replay a short-path action subset against a sealed same-order u0."""
    scene, protocol, _, layout, profile, witnesses, contract = inputs
    actions, settings = scene["actions"], contract["scoring"]
    history_id = history["id"]
    folder = branch_folder or native_path(out, history_id, seed, "u0").parent
    state = witnesses[history_id]["state"]
    roster = build_roster(scene, protocol, history, state, issue_anchored_resident_dwell=True)
    for person in roster:
        if person["origin"] == "S_STATION":
            person["origin"] = STATION_SOURCE
    roster_sha = digest(roster)
    native = verify_pilot(folder, actions, threads=scene["simulation_threads"],
                          max_workers=None if scene["simulation_threads"] == 1 else MAX_WORKERS)
    reference_arm = "u0" if paired_reference is None else actions[0]["id"]
    public_path = folder / reference_arm / "observations.json"
    issue = protocol["issue_s"]
    urban_gate2_reversal.public_packet(public_path, issue, {row["id"] for row in scene["observations"]["public_sensors"]})
    prefix_sha = digest(read(public_path))
    if paired_reference is not None:
        require((history_id, seed, roster_sha, prefix_sha) == tuple(paired_reference[k] for k in
                ("history_id", "seed", "roster_sha256", "public_prefix_sha256")), "Mispaired detour reference")
    branch_measures = {}
    evaluated = {}
    proof = {}
    grids = None
    for action in actions:
        arm = action["id"]
        branch = folder / arm
        job = read(branch / "gate1_job.json")
        receipt = read(branch / "gate1_receipt.json")
        require(job["action"] == action and job["control_layout"] == layout and
                job["model_sha256"] == scene["model_sha256"] and job["geometry_sha256"] == scene["geometry_sha256"]
                and job["duration_frames"] == (issue + scene["evaluation_window"]["after_issue_s"]) * FPS
                and job["issue_frame"] == issue * FPS and job["fps"] == FPS
                and job["issue_anchored_resident_dwell"] is True and job["use_legal_rerouting"] == "graph"
                and job["use_gate_fifo"] == any(item["kind"] == "wave_meter" for item in action["mechanisms"])
                and tuple(job["closed_links"]) == tuple(expected_closed_links),
                f"The native reference changed the registered action or window at {branch}")
        require(receipt["history_id"] == history_id and receipt["seed"] == seed
                and receipt["roster_sha256"] == roster_sha and receipt["desired_arrivals"] == len(roster)
                and receipt["simulation_threads"] == scene["simulation_threads"] and receipt["public_observation_sha256"] == prefix_sha
                and receipt["sqlite_quick_check"] == "ok" and receipt["success"]
                and receipt["max_mass_residual"] == receipt["exit_errors"] == 0,
                f"The reference roster, seed or prefix changed at {branch}")
        geometry = urban_wine.host_path(job["geometry"])
        host_job = {**job, "geometry": str(geometry)}
        if grids is None:
            require(sha(geometry) == scene["geometry_sha256"], "Changed native geometry before truth scoring")
            grids = urban_gate2_replay.registered_grids(host_job, scene, settings)
            sections, buffers = capacity_replay._regions(host_job, scene, read(geometry), profile)
        binding = {"launch": sha(branch / "gate1_launch.json"), "products": sha(branch / "gate1_files.json")}
        proof[arm] = binding
        cache = out / "evaluation" / "measurements" / history_id / str(seed) / (arm + ".json")
        if branch_folder is not None:
            cache = branch / "measurement.json"
        measured = urban_route_construction._read_measurement(branch, host_job, receipt, cache, {"native": binding, "analysis": source},
                                                            scene, settings, grids, False)
        branch_measures[arm] = measured
        scored = capacity_replay._physical_replay(branch, host_job, receipt, scene, settings, sections, buffers,
                                                 profile["rolling_flow"], measured,
                                                 queue_storage=profile["queue_storage"])
        require(receipt["departed"] + measured["unserved_at_end"] == len(roster),
                f"Terminal count disagrees with the native roster at {branch}")
        actuated = native["actions"][arm]
        checks = actuated["checks"]
        effective = arm != "u0" and all(value for key, value in checks.items() if key != "full_clearance")
        evaluated[arm] = {**scored, "physical_effect": effective, "control_checks": checks,
                          "departed": receipt["departed"], "unserved_at_end": measured["unserved_at_end"],
                          "initial_residents_unplaced_at_issue": measured["initial_residents_unplaced_at_issue"],
                          "max_mass_residual": receipt["max_mass_residual"], "engine_process": native["processes"][arm]}
    weight = scene["evaluation_window"]["terminal_unserved_weight_s"]
    for arm, measure in branch_measures.items():
        cost = urban_gate2_reversal.cost_row(measure, paired_reference or branch_measures["u0"], weight, settings["walking_reference_m_s"])
        evaluated[arm].update({name: cost[name] for name in ("B_wait_person_s", "congestion_slowdown_person_s",
                               "congestion_exposure_person_s", "detour_person_s", "terminal_person_s", "J_person_s")})
    return {"history": history_id, "seed": seed, "roster_sha256": roster_sha, "public_prefix_sha256": prefix_sha,
            "people": len(roster), "paired_preissue": native["same_preissue_prefix"], "native_sources": proof,
            "analysis_sources": source, "actions": evaluated}


def _task(groups, actions):
    quality = point_truth_quality.assess_point_quality(groups, actions)
    history = groups[0]["history"]
    seeds = [group["seed"] for group in groups]
    require(len({group["roster_sha256"] for group in groups}) == 1, f"Evaluation orders changed the arrivals for {history}")
    rows = {}
    for arm in actions:
        rows[arm] = []
        for group in groups:
            branch = group["actions"][arm]
            safety = branch.get("safety")
            if isinstance(safety, dict) and type(safety.get("complete")) is bool and "worst" in safety:
                event = capacity_replay._event(safety["worst"]) if safety["worst"] is not None else None
                result = metrics.Safety(safety["complete"], event)
            else:
                result = metrics.Safety(False, None)
            rows[arm].append(metrics.NativeOrder(group["seed"], group["roster_sha256"],
                                                result, branch.get("J_person_s")))
    facts = metrics.paired_facts(rows, seeds)
    diagnostic = {arm: {**asdict(fact), "space_safe": None if fact.safety.violated is None else not fact.safety.violated,
                        "effective_orders": (sum(group["actions"][arm]["physical_effect"] for group in groups)
                                             if all(type(group["actions"][arm].get("physical_effect")) is bool
                                                    for group in groups) else None)}
                  for arm, fact in facts.items()}
    options = point_truth_quality.mask_reference_options(diagnostic, actions, quality)
    feasible = [arm for arm in actions if options[arm]["space_safe"] is True]
    unknown = [arm for arm in actions if options[arm]["space_safe"] is None]
    return {"history": history, "seeds": seeds, "five_seed_results": options, "safe_actions": feasible,
            "unknown_actions": unknown, "roster_sha256": groups[0]["roster_sha256"],
            "per_seed_public_prefixes": {str(group["seed"]): group["public_prefix_sha256"] for group in groups},
            "best_feasible_action": min(feasible, key=lambda arm: options[arm]["cost"]) if feasible and not unknown else None,
            "unplaced_initial_residents": "initialization_unplaced" in quality["reasons"],
            "quality": quality,
            "diagnostic_five_seed_results": None if quality["point_truth_admissible"] else diagnostic}


def _collecting(out):
    try:
        with exclusive(out):
            return False
    except RuntimeError:
        return True


def evaluate(out, inputs, verify, workers):
    _, _, histories, _, _, _, contract = inputs
    actions = contract["actions"]
    planned = {(row["id"], seed): row for row in histories for seed in row["evaluation_seeds"]}
    totals = len(planned) * len(actions)
    reports = out / "evaluation"
    evidence_path = reports / "heldout_truth.json"
    progress_path = reports / "score_progress.json"
    source = {Path(mod.__file__).name: sha(Path(mod.__file__)) for mod in (
        sys.modules[__name__], urban_gate2_replay, urban_route_construction, capacity_replay,
        urban_capacity, metrics, urban_gate2_reversal, point_truth_quality,
    )}
    groups, seals, failures = {}, {}, {}

    def assess(key):
        hist, seed = key
        path = reports / "orders" / hist / (str(seed) + ".json")
        if path.is_file():
            row = read(path)
            native = {arm: _sealed_input(out, hist, seed, arm) for arm in actions}
            require(row["native_sources"] == native and row["analysis_sources"] == source
                    and row["history"] == hist and row["seed"] == seed and set(row["actions"]) == set(actions),
                    f"Changed reference evidence at {path}")
            if verify:
                from ..simulation.urban_gate1 import verify_trial

                for arm in actions:
                    verify_trial(native_path(out, hist, seed, arm))
        else:
            require(not verify, f"Missing held-out score {path}")
            row = _score_group(out, inputs, planned[key], seed, source)
            freeze(path, row)
        return row, (path.relative_to(out).as_posix(), sha(path))

    def progress():
        return {"planned_native_branches": totals, "scored_native_branches": len(groups) * len(actions),
                "scored_histories": sum(all((row["id"], seed) in groups for seed in row["evaluation_seeds"]) for row in histories),
                "planned_histories": len(histories), "failed_seed_groups": failures, "formal_benchmark_allowed": False}

    with exclusive(reports), ThreadPoolExecutor(max_workers=workers) as pool:
        if not verify:
            write(progress_path, progress())
        while True:
            running = not verify and _collecting(out)
            ready = [pair for pair in planned if pair not in groups and f"{pair[0]}/{pair[1]}" not in failures
                     and all((native_path(out, *pair, arm) / "gate1_launch.json").is_file() for arm in actions)]
            pending = {pool.submit(assess, key): key for key in ready}
            for result in as_completed(pending):
                key = pending[result]
                try:
                    row, (path, checksum) = result.result()
                    groups[key], seals[path] = row, checksum
                    message = f"{len(groups) * len(actions)}/{totals} scored {key[0]}/{key[1]}"
                except (ValueError, RuntimeError, OSError) as error:
                    if verify:
                        raise
                    failures[f"{key[0]}/{key[1]}"] = str(error)
                    message = f"{key[0]}/{key[1]} could not be scored: {error}"
                if not verify:
                    write(progress_path, progress())
                    print(message, file=sys.stderr, flush=True)
            if not running:
                break
            sleep(10)
        tasks = {row["id"]: _task([groups[row["id"], seed] for seed in row["evaluation_seeds"]], actions)
                 for row in histories if all((row["id"], seed) in groups for seed in row["evaluation_seeds"])}
        summary = {**progress(), "analysis_sources": source, "release_sha256": sha(out / "release.json"),
                   "reference_manifest": seals, "tasks": tasks,
                   "unknown_safety_histories": sum(bool(row["unknown_actions"]) for row in tasks.values()),
                    "unplaced_initial_stock_histories": sum(row["unplaced_initial_residents"] for row in tasks.values()),
                    "quality_admissible_point_histories": sum(row["quality"]["point_truth_admissible"]
                                                              for row in tasks.values()),
                    "quality_rejected_point_histories": sum(not row["quality"]["point_truth_admissible"]
                                                            for row in tasks.values())}
        ready_for_verification = len(tasks) == len(histories) and not failures
        if verify:
            require(ready_for_verification and digest(read(evidence_path)) == digest(summary),
                    "Held-out truth has not been completely evaluated or its evidence changed")
        elif ready_for_verification:
            freeze(evidence_path, summary)
        else:
            write(reports / "heldout_truth_partial.json", summary)
    return {**progress(), "report": str(evidence_path if ready_for_verification else reports / "heldout_truth_partial.json"),
            "unknown_safety_histories": summary["unknown_safety_histories"],
             "unplaced_initial_stock_histories": summary["unplaced_initial_stock_histories"],
             "quality_admissible_point_histories": summary["quality_admissible_point_histories"],
             "quality_rejected_point_histories": summary["quality_rejected_point_histories"]}
