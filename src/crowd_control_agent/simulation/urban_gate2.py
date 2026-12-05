"""Compare native controls on the same registered urban pedestrian roster."""

from pathlib import Path

from ..config.experiment import identifier
from ..provenance import exclusive, freeze, read, sha
from .urban_gate1 import make_job, run_trial, select_pilot, verify_trial
from .urban_gate2_native import CONTROL_ROUTES, DIVERSION_ROUTES, DIRECTIONS, MAIN, SOUTH_MOUTH


PROBE_ACTIONS = ("u0", "u1a", "u1b", "u2")
ACTUATION_AUDIT_VERSION = 2


def model_gaps(scene):
    return {action["id"]: [row["target"] for row in action["mechanisms"]
                           if row["target"] not in CONTROL_ROUTES or row["kind"] == "lane_to_walkable_buffer"]
            for action in scene["actions"] if action["id"] not in PROBE_ACTIONS}


def audit_actuation(branches, scene, include_fifo=True):
    """Distinguish achieved physical changes, workload coverage and unresolved gates."""
    registered = {row["id"]: row for row in scene["actions"]}
    paired = {(row["roster_sha256"], row["seed"], row["simulation_threads"]) for row in branches.values()}
    if not branches or "u0" not in branches or len(paired) != 1:
        raise ValueError("Actuation proof requires a common pedestrian roster and random stream")
    baseline = branches["u0"]["actuation"]

    def admitted(audit, routes, direction=None):
        return {row["roster_id"] for row in audit["route_entries"]
                if row["route"] in routes and row["during_control"]
                and (direction is None or row["direction"] == direction)}

    baseline_flow = {direction: admitted(baseline, (MAIN,), direction) for direction in DIRECTIONS}
    outcomes = {}
    for action, branch in branches.items():
        audit = branch["actuation"]
        if audit["action"] != action:
            raise ValueError("Actuation receipt names a different measure")
        final = {"native_gate_state_errors": len(audit["state_errors"]),
                 "forbidden_new_entries": len(audit["forbidden_new_entries"]),
                 "native_run": True}
        checks = {"native_gate_consistency": not audit["state_errors"],
                  "zero_forbidden_entries": not audit["forbidden_new_entries"]}
        mechanisms = registered[action]["mechanisms"]
        for row in mechanisms:
            if row["kind"] != "one_way":
                continue
            blocked_direction = next(d for d in DIRECTIONS if d != row["allowed"])
            affected = baseline_flow[blocked_direction]
            detours = affected & admitted(audit, DIVERSION_ROUTES)
            final.update(affected_baseline_walkers=len(affected), rerouted_walkers=len(detours),
                         diverted_fraction=len(detours) / len(affected) if affected else None)
            checks["native_window_switches"] = all(event in audit["state_changes"] for event in (
                [audit["start_frame"], MAIN, blocked_direction, False],
                [audit["stop_frame"], MAIN, blocked_direction, True],
            ))
            checks["observed_legal_diversion"] = bool(detours)
        wave = audit["wave"]
        if wave:
            actual = wave["throughput"]
            final["wave"] = {"crossing_people": sum(row["actual"] for row in actual),
                             "red_crossings": sum(row["actual"] for row in actual if not row["limit"]),
                             "capacity_or_phase_violations": len(wave["capacity_or_phase_violations"]),
                             "waiting_people_near_gate": wave["waiting_people"],
                             "waiting_frames_by_native_surface": wave["waiting_frames_by_native_surface"]}
            checks["wave_crossed_within_measured_limits"] = (bool(actual) and final["wave"]["crossing_people"] > 0
                                                              and not wave["capacity_or_phase_violations"])
            if include_fifo and "fifo" in wave:
                fifo = wave["fifo"]
                final["wave"]["fifo"] = {"captured": len(fifo["arrivals"]),
                                         "observed_crossings": len(fifo["crossings"]),
                                         "unissued_crossings": len(fifo["unissued_crossings"]),
                                         "held_at_end": len(fifo["held_at_end"])}
                checks["fifo_physical_admissions"] = (bool(fifo["arrivals"]) and bool(fifo["crossings"])
                                                      and not fifo["unissued_crossings"] and not fifo["held_at_end"])
            # The native trace samples an approach radius. The formal B queue catchment and
            # its overflow boundaries still need a calibrated polygon and demand ledger.
            checks["every_held_walker_observed_in_b_zone"] = False
        if action == "u0":
            final["native_main_entries"] = {direction: len(ids) for direction, ids in baseline_flow.items()}
            checks["nonvacuous_bidirectional_baseline"] = all(baseline_flow.values())
        if audit.get("approach_diversions") is not None:
            diversion = audit["approach_diversions"]
            orders = diversion["orders"]
            actual = {(row["roster_id"], row["route"]) for row in audit["route_entries"]}
            final["approach_diversions"] = {"issued": len(orders), "observed_chosen_route": sum(
                (order["roster_id"], order["route"]) in actual for order in orders),
                "agents_without_legal_path": diversion["agents_without_legal_path"]}
            checks["zero_mass_residual_and_full_clearance"] = (branch["max_mass_residual"] == 0
                and branch["desired_arrivals"] == branch["departed"] and branch["exit_errors"] == 0)
        final["checks"] = checks
        final["probed_requirements_passed"] = all(checks.values())
        outcomes[action] = final

    for action, targets in model_gaps(scene).items():
        outcomes[action] = {"native_run": False, "missing_native_targets": targets,
                            "probed_requirements_passed": False}
    for action in PROBE_ACTIONS:
        if action not in outcomes:
            outcomes[action] = {"native_run": False, "status": "outside_probe_scope",
                                "probed_requirements_passed": False}
    return {"pass_gate": False, "paired_input_verified": True,
            "mechanism_reversal_proven": False, "actions": outcomes}


def run_gate2(root, folder, scene, protocol, reference, threads=None, route_choice=False, gate_fifo=False):
    """Run the first registered native actuation pilot before attempting a larger grid."""
    history, design, seed = select_pilot(protocol, reference)
    actions = {row["id"]: row for row in scene["actions"]}
    location = folder / design["id"]
    results = {}
    variant = {"route_choice": route_choice, "gate_fifo": gate_fifo}
    selected_actions = PROBE_ACTIONS[:-1] if route_choice and not gate_fifo else PROBE_ACTIONS
    with exclusive(folder):
        archive = folder/"actuation.json"
        if archive.exists():
            prior = read(archive)
            if prior.get("variant", {"route_choice": False, "gate_fifo": False}) != variant:
                raise ValueError("Use a separate output directory for an alternative Gate 2 probe")
            return verify_gate2(folder, scene)
        for action in selected_actions:
            branch = location / action
            job = make_job(root, branch, scene, protocol, history, design, seed, threads=threads,
                           issue_anchored_resident_dwell=True)
            job.update(action=actions[action], control_duration_s=scene["control_assumptions"]["control_duration_s"],
                       actuation_sha256=sha(Path(__file__).with_name("urban_gate2_native.py")))
            if route_choice:
                job.update(use_legal_rerouting=route_choice,
                           diversion_sha256=sha(Path(__file__).with_name("urban_gate2_diversion.py")))
            if gate_fifo and action == "u2":
                job.update(use_gate_fifo=True, fifo_sha256=sha(Path(__file__).with_name("urban_gate2_fifo.py")))
            results[action] = run_trial(branch, job)
        result = {"pilot_id": design["id"], **audit_actuation(results, scene)}
        if route_choice or gate_fifo:
            result["variant"] = variant
            result["audit_version"] = ACTUATION_AUDIT_VERSION
        freeze(archive, result)
    return result


def verify_gate2(folder, scene):
    archive = read(folder/"actuation.json")
    location = folder/identifier(archive["pilot_id"])
    variant = archive.get("variant", {})
    selected = PROBE_ACTIONS[:-1] if variant.get("route_choice") and not variant.get("gate_fifo") else PROBE_ACTIONS
    branches = {action: verify_trial(location/action) for action in selected}
    version = archive.get("audit_version", 1)
    if version not in (1, ACTUATION_AUDIT_VERSION):
        raise ValueError("Unknown Gate 2 actuation audit version")
    recomputed = {"pilot_id": archive["pilot_id"], **audit_actuation(branches, scene, include_fifo=version >= 2)}
    if "variant" in archive:
        recomputed["variant"] = archive["variant"]
    if "audit_version" in archive:
        recomputed["audit_version"] = version
    if recomputed != archive:
        raise ValueError("Changed Gate 2 actuation pilot summary")
    return recomputed
