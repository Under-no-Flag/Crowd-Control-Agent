"""Audit matched route contrasts and bound safety at unassigned grid edges."""

import csv
import gzip
from pathlib import Path

import numpy as np

from ..experiments.urban_bank import require
from ..experiments.urban_gate2_reversal import compare_worlds, cost_row, public_packet
from ..experiments.urban_native_controls import verify_pilot
from ..provenance import digest, freeze, read, sha
from ..simulation.urban_gate1 import verify_trial
from . import urban_gate2_replay as replay


def grid_upper_bounds(folder, job, grids, zone, settings):
    """Allow each unmapped sample to be in any cell of its grid at zero speed."""
    boundary_snap_m = replay.validate_boundary_snap_m(settings.get("grid_boundary_snap_m", 0.10))
    fps, cut, end = (job[name] for name in ("fps", "issue_frame", "duration_frames"))
    horizon = end - cut
    tallies = {g.name: (np.zeros((len(g.area), horizon), dtype=int), np.zeros((len(g.area), horizon), dtype=int),
                        np.zeros((len(g.area), horizon))) for g in grids}
    unknown_by_grid = {}
    labels = {surface for g in grids for surface in (*g.surfaces, *g.neighbors)}
    with gzip.open(folder/"trajectories.csv.gz", "rt", newline="", encoding="utf-8") as stream:
        # Read only trajectories near an A facility for the edge-coverage audit.
        eligible = [(int(row["frame"]) - cut - 1, row["object"], float(row["x_m"]), float(row["y_m"]),
                     float(row["speed_m_s"]), row["activity"] != "voluntary_dwell")
                    for row in csv.DictReader(stream) if row["object"] in labels and int(row["frame"]) > cut]
    values = np.array(eligible, dtype=[("ticks", int), ("surface", object), ("x", float), ("y", float),
                                       ("speed", float), ("mobile", bool)])
    for grid in grids:
        own = np.isin(values["surface"], grid.surfaces)
        near = own | np.isin(values["surface"], grid.neighbors)
        local = values[near]
        cell, _, unmapped = grid.map_points(local["x"], local["y"], own[near],
                                            boundary_snap_m=boundary_snap_m)
        unknown_by_grid[grid.name] = np.bincount(local["ticks"][unmapped], minlength=horizon)
        count, walking, speed = tallies[grid.name]
        known = cell >= 0
        keys = cell[known] * horizon + local["ticks"][known]
        mobile = local["mobile"][known]
        count[:] = np.bincount(keys, minlength=count.size).reshape(count.shape)
        walking[:] = np.bincount(keys[mobile], minlength=count.size).reshape(count.shape)
        speed[:] = np.bincount(keys[mobile], weights=local["speed"][known][mobile], minlength=count.size).reshape(count.shape)
    result = {}
    for grid in grids:
        count, walking, speed = tallies[grid.name]
        unknown = unknown_by_grid[grid.name]
        upper_density = (count + unknown) / grid.area[:, None]
        max_walkers = walking + unknown
        slow = (max_walkers >= settings["minimum_lock_walkers"]) & (speed < zone["low_speed_m_s"] * max_walkers)
        result[grid.name] = {"density_event_possible": bool(replay.persistent(upper_density > grid.limit,
                                                                              zone["density_duration_s"] * fps).any()),
                             "low_speed_event_possible": bool(replay.persistent(slow, zone["low_speed_duration_s"] * fps).any())}
    total_unknown = sum(unknown_by_grid.values(), np.zeros(horizon, dtype=int))
    return {"unknown_person_frames": int(sum(u.sum() for u in unknown_by_grid.values())),
            "simultaneous_unmapped_peak": int(total_unknown.max(initial=0)),
            "possible_events": result, "safe_under_worst_case_assignment": not any(any(r.values()) for r in result.values())}


def control_flows(receipt, job):
    entries = receipt["actuation"]["route_entries"]
    protected = {"main_slope": {}, "western_bypass": {}, "eastern_bypass": {}}
    for row in entries:
        if row["during_control"] and row["route"] in protected:
            person = row["roster_id"]
            flow = job["roster"][person]["route"]
            by_flow = protected[row["route"]]
            by_flow.setdefault(flow, set()).add(person)
    return {edge: {flow: len(people) for flow, people in flows.items()} for edge, flows in protected.items()}


def _read_measurement(folder, job, receipt, cache, source, scene, settings, grids, verify):
    if cache.is_file():
        record = read(cache)
        require(record["source"] == source, f"Changed replay input at {folder}")
        return record["measurement"]
    require(not verify, f"Unsealed route measure at {folder}")
    measured = replay.replay_branch(folder, job, receipt, scene, settings, grids)
    measured["strict_grid_safety"] = measured["safe"]
    if measured["safe"] is None:
        bound = grid_upper_bounds(folder, job, grids, scene["zones"]["A"], settings)
        require(bound["unknown_person_frames"] == sum(measured["A_unmapped_person_frames"].values()),
                "The independent edge-coverage recount disagrees with the native replay")
        measured["grid_coverage_bound"] = bound
        if bound["safe_under_worst_case_assignment"]:
            measured["safe"] = True
    freeze(cache, {"source": source, "measurement": measured})
    return measured


def evaluate(out, planned, scene, protocol, contract, verify):
    settings = contract["scoring"]
    worlds = {}
    packets = {}
    grids = None
    manifest = {}
    reduction = Path(replay.__file__)
    analysts = {file.name: sha(file) for file in (Path(__file__), reduction)}
    for world in contract["worlds"]:
        name = world["id"]
        native = out/"native"/name
        qualifications = verify_pilot(native, contract["actions"])
        require(qualifications == read(native/"actuation_verified.json"), f"Changed native action qualification at {name}")
        data = {}
        signatures = set()
        arm_flows = {}
        for action in contract["actions"]:
            arm = action["id"]
            folder, expected = planned(world, action)
            job = read(folder/"gate1_job.json")
            receipt = verify_trial(folder)
            require(digest(job) == digest(expected) and receipt["success"] and receipt["sqlite_quick_check"] == "ok"
                    and receipt["max_mass_residual"] == 0, f"Unexpected or incomplete route construction branch {folder}")
            signatures.add((receipt["preissue_roster_sha256"], receipt["preissue_state_sha256"],
                            receipt["public_observation_sha256"]))
            if grids is None:
                grids = replay.registered_grids(job, scene, settings)
            cache = out/"measurements"/name/(arm + ".json")
            source = {"branch_launch": sha(folder/"gate1_launch.json"), "analysts": analysts}
            data[arm] = _read_measurement(folder, job, receipt, cache, source, scene, settings, grids, verify)
            manifest[cache.relative_to(out).as_posix()] = sha(cache)
            arm_flows[arm] = control_flows(receipt, job)
        require(len(signatures) == 1, f"The matched actions altered the pre-issue state in {name}")
        packet = public_packet(native/"u0/observations.json", protocol["issue_s"],
                               {sensor["id"] for sensor in scene["observations"]["public_sensors"]})
        packets[name] = packet
        terms = scene["evaluation_window"]["terminal_unserved_weight_s"]
        rows = {arm: cost_row(metric, data["u0"], terms, settings["walking_reference_m_s"]) for arm, metric in data.items()}
        for arm, row in rows.items():
            check = qualifications["actions"][arm]["checks"]
            row["effective"] = all(value for key, value in check.items() if key != "full_clearance")
            row["route_entries_by_flow_during_control"] = arm_flows[arm]
        prefix, = signatures
        worlds[name] = {"prefix_group": world["prefix_group"], "forecast_outside_band": {},
                        "initial_residents_unplaced_at_issue": data["u0"]["initial_residents_unplaced_at_issue"],
                        "prefix_hashes": list(prefix), "actions": rows}

    comparisons = compare_worlds(worlds, packets, settings["opposed_actions"])
    for pair in comparisons:
        left, right = pair["worlds"]
        pair["same_microscopic_prefix"] = worlds[left]["prefix_hashes"] == worlds[right]["prefix_hashes"]
        require(pair["same_microscopic_prefix"], "Post-issue OD changes altered the registered microscopic prefix")
    result = {"seed": contract["seed"], "native_threads": contract["native_threads"], "worlds": worlds,
              "paired_reversals": comparisons, "analysis_sources": analysts, "formal_benchmark_allowed": False}
    path = out/"route_construction_result.json"
    if not verify:
        freeze(path, result)
    require(read(path) == result, "Changed route-construction result")
    manifest[path.name] = sha(path)
    manifest["route_enrollment.json"] = sha(out/"route_enrollment.json")
    evidence = out/"route_construction_evidence.json"
    if not verify:
        freeze(evidence, manifest)
    require(read(evidence) == manifest, "Changed evidence in the route-construction panel")
    return {"report": str(path), "seed": contract["seed"], "native_branches": len(manifest) - 2,
            "paired_reversals": comparisons, "formal_benchmark_allowed": False}
