"""Enroll and audit the Itaewon development stress worlds."""

from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
from pathlib import Path

import numpy as np

from ..config.experiment import identifier
from ..evaluation import urban_gate2_replay
from ..evaluation.open_scene_metrics import service_cost
from ..orchestration.native_capacity import MAX_WORKERS, THREADS
from ..provenance import digest, exclusive, freeze, read, sha
from ..simulation.urban_gate1 import run_trial, select_pilot, verify_trial
from .urban_acceptance import candidate
from .urban_bank import require
from .urban_native_controls import branch_job, verify_pilot


def forecast_support(pilot, history):
    forecast = history["demand"]["future_forecast"]
    values = {"station_pulse_people": (pilot["station_pulse_people"], forecast["station_pulse_people"]["range"]),
              "station_share_to_north_west": (pilot["station_share_to_north_west"],
                                               forecast["station_share_to_north_west"]["range"])}
    for route, forecast_flow in forecast["south_lateral_people_min"].items():
        values[route + "_people_min"] = (forecast_flow["point"] * pilot["south_horizontal_rate_multiplier"],
                                         forecast_flow["range"])
    return {key: {"value": value, "range": bounds} for key, (value, bounds) in values.items()
            if not bounds[0] - 1e-9 <= value <= bounds[1] + 1e-9}


def public_packet(path, issue, cameras):
    packet = read(path)
    rows = {}
    require(packet["issue_time"] == issue, "The audit packet has a different issuance time")
    for row in packet["observations"]:
        key = (row["camera"], row["observed_at"])
        require(key not in rows and row["camera"] in cameras and
                row["observed_at"] <= row["available_at"] <= issue, "Invalid or duplicate public observation")
        rows[key] = tuple(row[k] for k in ("available_at", "occupancy_people", "forward_crossings_people",
                                          "reverse_crossings_people"))
    require(bool(rows), "The audit requires actual predecision observations")
    return rows


def cost_row(metric, base, terminal_weight, speed_reference):
    paired = sorted(set(metric["completed_roster_ids"]) & set(base["completed_roster_ids"]))
    delta = np.array(metric["distance_m_by_roster"])[paired] - np.array(base["distance_m_by_roster"])[paired]
    # Paired extra 3D walking distance is charged only where both trajectories complete the same roster trip.
    extra = float(np.maximum(delta, 0).sum() / speed_reference)
    cost = service_cost(metric["B_wait_person_s"], metric["congestion_slowdown_person_s"] +
                        metric["congestion_exposure_person_s"], extra, metric["unserved_at_end"], terminal_weight)
    summary = {key: value for key, value in metric.items() if key not in {"completed_roster_ids", "distance_m_by_roster"}}
    return {**summary, "detour_person_s": extra, "detour_paired_completed_people": len(paired),
            "terminal_person_s": metric["unserved_at_end"] * terminal_weight, "J_person_s": cost}


def compare_worlds(worlds, packets, opposed):
    pairs = []
    a, b = opposed
    for one, two in combinations(worlds, 2):
        left, right = worlds[one], worlds[two]
        if left["prefix_group"] != right["prefix_group"]:
            continue
        before_a, before_b = packets[one], packets[two]
        different = sum(before_a.get(key) != before_b.get(key) for key in before_a.keys() | before_b.keys())
        a1, b1, a2, b2 = (world["actions"][arm] for world in (left, right) for arm in opposed)
        states = [row["safe"] for row in (a1, b1, a2, b2)]
        gaps = [row_a["J_person_s"] - row_b["J_person_s"] for row_a, row_b in ((a1, b1), (a2, b2))]
        raw_crossing = gaps[0] * gaps[1] < 0
        safety_crossing = states in ([True, False, False, True], [False, True, True, False])
        controlled = all(row["effective"] for row in (a1, b1, a2, b2))
        reasons = []
        if different:
            reasons.append("different_predecision_public_observations")
        if left["forecast_outside_band"] or right["forecast_outside_band"]:
            reasons.append("future_outside_issued_band")
        if left["initial_residents_unplaced_at_issue"] or right["initial_residents_unplaced_at_issue"]:
            reasons.append("unplaced_issued_resident_stock")
        if not controlled:
            reasons.append("missing_or_failed_native_actuation")
        pairs.append({"worlds": [one, two], "opposed_actions": [a, b],
                      "different_public_observation_rows": different, "proof_exclusions": reasons,
                      "safety_states": {one: states[:2], two: states[2:]}, "cost_gaps_person_s": gaps,
                      "raw_cost_crossover": raw_crossing, "safety_reversal": not reasons and safety_crossing,
                      "safe_ranking_reversal": not reasons and raw_crossing and all(state is True for state in states)
                      and not any(row["unserved_at_end"] for row in (a1, b1, a2, b2))})
    return pairs


def screen_worlds(worlds, actions, stable):
    action_ids = [action["id"] for action in actions]
    hurdles = {action["id"]: action["activation_hurdle"] for action in actions}
    loses_to_baseline = {name: [] for name in action_ids[1:]}
    positives, transfers = [], []
    for pilot, result in worlds.items():
        valid = not result["forecast_outside_band"] and not result["initial_residents_unplaced_at_issue"]
        base = result["actions"]["u0"]
        for name in action_ids[1:]:
            row = result["actions"][name]
            row["delta_J_person_s"] = row["J_person_s"] - base["J_person_s"]
            if valid and base["safe"] is True and (row["safe"] is False or row["delta_J_person_s"] >= 0):
                loses_to_baseline[name].append(pilot)
            if (valid and row["effective"] and row["safe"] is True and
                    (base["A_exceeded"] or row["delta_J_person_s"] < -hurdles[name])):
                positives.append({"world": pilot, "action": name, "clears_baseline_A_event": base["A_exceeded"],
                                  "delta_J_person_s": row["delta_J_person_s"]})
            if not valid or not row["effective"]:
                continue
            baseline_exposure = sum(part["density_exposed_person_s"] for part in base["A"].values())
            exposure = sum(part["density_exposed_person_s"] for part in row["A"].values())
            baseline_lock = sum(part["low_speed_lock_person_s"] for part in base["A"].values())
            lockdown = sum(part["low_speed_lock_person_s"] for part in row["A"].values())
            a_relief = exposure < baseline_exposure or lockdown < baseline_lock
            if a_relief:
                added_wait = row["B_wait_person_s"] - base["B_wait_person_s"]
                c_delta = {link: value - base["C_link_slowdown_person_s"][link]
                           for link, value in row["C_link_slowdown_person_s"].items()}
                if added_wait > 0 or any(value > 0 for value in c_delta.values()):
                    transfers.append({"world": pilot, "action": name, "A_density_exposure_change_person_s": exposure - baseline_exposure,
                                      "A_lock_change_person_s": lockdown - baseline_lock,
                                      "B_wait_change_person_s": added_wait, "C_slowdown_change_person_s": c_delta})
    light = worlds[stable]["actions"]
    high_staff = max(actions, key=lambda row: row["staff_posts"])["id"]
    return {"non_dominance_witnesses": loses_to_baseline, "light_load_high_staff_action": high_staff,
            "light_load_high_staff_delta_J_person_s": light[high_staff]["delta_J_person_s"],
            "positive_mechanisms": positives, "risk_transfers": transfers}


def _require_branch_job(folder, job, expected, previous_fifo):
    filename = "urban_gate2_fifo.py"
    parts = job["actuator_sources"]
    if parts[filename] == previous_fifo:
        # Successful earlier runs only queried reachable waypoints. Admit their exact registered FIFO revision.
        expected = {**expected, "actuator_sources": {**expected["actuator_sources"], filename: previous_fifo}}
    require(digest(job) == digest(expected), f"Native job differs from its frozen plan: {folder}")


def _branch_metrics(folder, cache, job, scene, settings, grids, verify):
    launch = folder / "gate1_launch.json"
    path = cache / (folder.name + ".json")
    source = sha(launch)
    if path.is_file():
        saved = read(path)
        require(saved["launch_sha256"] == source, f"Replayed branch receipt changed: {folder}")
        if verify:
            verify_trial(folder)
        return saved["measurement"]
    require(not verify, f"A branch measurement was not sealed: {folder}")
    receipt = verify_trial(folder)
    require(receipt["success"] and receipt["sqlite_quick_check"] == "ok" and receipt["max_mass_residual"] == 0,
            f"Native trajectory receipt is incomplete: {folder}")
    measured = urban_gate2_replay.replay_branch(folder, job, receipt, scene, settings, grids)
    freeze(path, {"launch_sha256": source, "measurement": measured})
    return measured


def command(args, preset):
    require(args.stage in ("plan", "register", "qualify", "evaluate", "verify") and args.config is None and
            args.workers in ((None, 1, MAX_WORKERS) if args.stage == "qualify" else (None,)) and
            not any(getattr(args, name) for name in ("initializer", "assessment", "policy", "bank_dir")),
            "Use plan, register, qualify, evaluate or verify with the registered Gate 2 preset")
    root = args.workspace.resolve()
    out = (args.out or root/"artifacts/unified").resolve() / identifier(preset["id"])
    native = root / preset["native_archive"]
    native_preset = read(root/preset["native_preset"])
    parent = read(root/native_preset["parent"])
    scene, protocol, splits, _, _ = candidate(root, parent, root/parent["candidate_archive"])
    native_release = read(native/"release.json")
    layout = native_release["layout"]
    model = native / "model/controls.mm"
    model_sha = sha(model)
    require(native_release["native_threads"] == THREADS and sha(root/native_preset["layout"]) == native_release["layout_sha256"]
            and model_sha == read(native/"model/build_files.json")[model.name], "Unexpected native archive geometry or threads")
    effective = {**scene, "model": str(model), "model_sha256": model_sha, "simulation_threads": THREADS}
    histories = {"histories": splits["calibration"]}
    sources = {"archive_release": sha(native/"release.json"), "model_sha256": model_sha,
               "replay_code": sha(Path(urban_gate2_replay.__file__)), "comparison_code": sha(Path(__file__))}
    settings = preset["scoring"]
    previous_fifo = preset["fifo_before_path_check_sha256"]
    acts = scene["actions"]
    pilots = [row["id"] for row in protocol["pilot"]]
    supplement = preset["supplementary_contrast"]
    supp_history, = [h for h in splits["calibration"] if h["id"] == supplement["calibration_history"]]
    supp_pilots = {row["id"]: row for row in supplement["pilots"]}
    supp_acts = [row for row in acts if row["id"] in ("u0", *settings["opposed_actions"])]
    require(len(supp_pilots) == 2 and not set(supp_pilots) & set(pilots) and
            len({(row["prefix_group"], row["north_blind_stock_people"]) for row in supp_pilots.values()}) == 1 and
            all(not forecast_support(row, supp_history) and
                all(bounds[0] <= row[key] <= bounds[1] for key, bounds in protocol["feature_bounds"].items())
                for row in supp_pilots.values()), "The supplementary pair must share its prior stock and respect the forecast")
    supp_seed = supplement["comparison_seed"]
    contract = {"source": sources, "scoring": settings, "native_threads": THREADS, "pilots": pilots,
                "actions": [a["id"] for a in acts], "issue_s": protocol["issue_s"],
                "evaluation_window": scene["evaluation_window"], "development_only": True,
                "supplementary_contrast": supplement, "fifo_before_path_check_sha256": previous_fifo,
                "fifo_after_path_check_sha256": sha(Path(urban_gate2_replay.__file__).parents[1] /
                                                      "simulation/urban_gate2_fifo.py")}
    enrollment = out / "gate2_enrollment_v2.json"
    if args.stage == "plan":
        return {"enrollment": str(enrollment), **contract}
    with exclusive(out):
        if args.stage == "register":
            freeze(enrollment, contract)
            return {"enrollment": str(enrollment), **contract}
        require(read(enrollment) == contract and (args.stage == "qualify" or args.reference.resolve() == enrollment),
                "Gate 2 scoring protocol changed")
        if args.stage == "qualify":
            def run(item):
                world, action = item
                folder = out/"supplementary_native"/identifier(world)/action["id"]
                job = branch_job(root, folder, effective, protocol, supp_history, supp_pilots[world], supp_seed, layout, action)
                if (folder/"gate1_launch.json").is_file():
                    _require_branch_job(folder, read(folder/"gate1_job.json"), job, previous_fifo)
                    return verify_trial(folder)
                return run_trial(folder, job)

            with ThreadPoolExecutor(max_workers=args.workers or MAX_WORKERS) as pool:
                list(pool.map(run, [(world, arm) for world in supp_pilots for arm in supp_acts]))
            for world in supp_pilots:
                folder = out/"supplementary_native"/world
                freeze(folder/"actuation_verified.json", verify_pilot(folder, supp_acts))
            return {"completed_supplementary_worlds": list(supp_pilots), "native_threads": THREADS}
        worlds, packets, pending = {}, {}, []
        grids = None
        comparisons = []
        for pilot in pilots:
            history, design, seed = select_pilot(protocol, histories, pilot)
            comparisons.append((pilot, history, design, seed, native/pilot, acts))
        comparisons.extend((world, supp_history, design, supp_seed, out/"supplementary_native"/world, supp_acts)
                           for world, design in supp_pilots.items())
        for pilot, history, design, seed, folder, world_actions in comparisons:
            trials = {}
            for action in world_actions:
                ident = action["id"]
                branch = folder / ident
                if not (branch/"gate1_launch.json").is_file():
                    pending.append([pilot, ident])
                    continue
                job = read(branch/"gate1_job.json")
                expected = branch_job(root, branch, effective, protocol, history, design, seed, layout, action)
                _require_branch_job(branch, job, expected, previous_fifo)
                if grids is None:
                    grids = urban_gate2_replay.registered_grids(job, scene, settings)
                trials[ident] = _branch_metrics(branch, out/"branch_metrics"/pilot, job, scene,
                                                settings, grids, args.stage == "verify")
            if len(trials) != len(world_actions):
                continue
            actuated = verify_pilot(folder, world_actions)
            if (folder/"actuation_verified.json").is_file():
                require(read(folder/"actuation_verified.json") == actuated, f"Changed actuation evidence: {pilot}")
            packets[pilot] = public_packet(folder/"u0/observations.json", protocol["issue_s"],
                                           {row["id"] for row in scene["observations"]["public_sensors"]})
            weight = scene["evaluation_window"]["terminal_unserved_weight_s"]
            result = {arm: cost_row(m, trials["u0"], weight, settings["walking_reference_m_s"])
                      for arm, m in trials.items()}
            for arm, row in result.items():
                controls = actuated["actions"][arm]["checks"]
                row["effective"] = all(value for key, value in controls.items() if key != "full_clearance")
            worlds[pilot] = {"prefix_group": design["prefix_group"], "seed": seed,
                             "forecast_outside_band": forecast_support(design, history),
                             "initial_residents_unplaced_at_issue": trials["u0"]["initial_residents_unplaced_at_issue"],
                             "actions": result}
        if len(worlds) != len(comparisons):
            require(args.stage != "verify", "The registered panel is still incomplete")
            return {"completed_worlds": list(worlds), "missing_native_branches": pending, "complete": False}
        base_worlds = {key: worlds[key] for key in pilots}
        pairs = compare_worlds(base_worlds, packets, settings["opposed_actions"])
        supp_pairs = compare_worlds({key: worlds[key] for key in supp_pilots}, packets, settings["opposed_actions"])
        mechanisms = screen_worlds(base_worlds, acts, pilots[0])
        gate = {"non_dominance": all(mechanisms["non_dominance_witnesses"].values()) and
                                 mechanisms["light_load_high_staff_delta_J_person_s"] > 0,
                "two_positive_cases": len({row["world"] for row in mechanisms["positive_mechanisms"]}) >= 2,
                "safety_reversal": any(row["safety_reversal"] for row in pairs),
                "safe_ranking_reversal": any(row["safe_ranking_reversal"] for row in pairs),
                "risk_transfer": bool(mechanisms["risk_transfers"])}
        result = {"complete": True, "scored_branches": sum(len(world["actions"]) for world in worlds.values()), "worlds": worlds,
                  "paired_reversals": pairs, "supplementary_reversal": supp_pairs, **mechanisms,
                  "gate2_checks": gate, "gate2_pass": all(gate.values()),
                  "formal_benchmark_allowed": False}
        report = out / "gate2_reversal.json"
        if args.stage == "verify":
            require(result == read(report), "Stored Gate 2 conclusions differ from the sealed branch replays")
        else:
            freeze(report, result)
        evidence = [enrollment, report, *(out/"branch_metrics"/pilot/(arm + ".json")
                                          for pilot, record in worlds.items() for arm in record["actions"])]
        seals = {p.relative_to(out).as_posix(): sha(p) for p in evidence}
        if args.stage == "verify":
            require(read(out/"gate2_evidence.json") == seals, "The Gate 2 evidence seal does not match")
        else:
            freeze(out/"gate2_evidence.json", seals)
        return {"report": str(report), **{key: result[key] for key in
                ("complete", "scored_branches", "paired_reversals", "supplementary_reversal", "gate2_checks", "gate2_pass")}}
