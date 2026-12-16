"""Qualify the A/B/C metrics against archived runs from one open scene."""

import csv
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict
from math import ceil, floor, isclose, isfinite
from numbers import Real
from pathlib import Path
from statistics import mean

import numpy as np

from ..analysis import urban_capacity
from ..config.experiment import identifier
from ..experiments.urban_bank import require
from ..experiments.urban_gate2_reversal import cost_row
from ..orchestration.native_capacity import THREADS
from ..provenance import freeze, read, sha
from ..simulation.urban_gate1 import verify_trial
from . import open_scene_metrics as metrics


def _sealed_panel(folder):
    seal_path = folder / "route_construction_evidence.json"
    seal = read(seal_path)
    for name in ("route_enrollment.json", "route_construction_result.json"):
        require(sha(folder / name) == seal[name], f"Changed native panel {folder / name}")
    enrollment = read(folder / "route_enrollment.json")
    result = read(folder / "route_construction_result.json")
    require(enrollment["development_only"] is True and result["formal_benchmark_allowed"] is False
            and enrollment["seed"] == result["seed"] and enrollment["native_threads"] == result["native_threads"],
            f"Native replay scope or settings differ at {folder}")
    return enrollment, result, seal


def _branch(folder, world, arm, enrollment, geometry_sha):
    path = folder / "native" / identifier(world) / identifier(arm)
    receipt = verify_trial(path)
    job = read(path / "gate1_job.json")
    require(receipt["success"] and receipt["sqlite_quick_check"] == "ok" and receipt["exit_errors"] == 0
            and receipt["max_mass_residual"] == 0 and job["geometry_sha256"] == geometry_sha
            and enrollment["seed"] == receipt["seed"] == job["seed"]
            and enrollment["native_threads"] == receipt["simulation_threads"],
            f"Invalid or unpaired native proof at {path}")
    return path, job, receipt


def _regions(job, scene, geometry, profile):
    parts = {piece["id"]: piece for piece in job["pieces"]}
    flows = profile["rolling_flow"]
    links = {edge["id"]: edge for edge in geometry["links"]}
    require(set(flows["sections"]) == set(scene["zones"]["C"]["detour_throats_evaluated_in_A"]) | {"main_slope"},
            "Declare each A-class ramp capacity section")
    sections = {name: urban_capacity.section_for(links[name], geometry["nodes"], parts["route_" + name],
                                                 spec["chainage_fraction"], spec["slope_factor"])
                for name, spec in flows["sections"].items()}
    layout = job["control_layout"]
    storage = profile["queue_storage"]
    _spillback_thresholds(storage)
    require(layout["id"] == profile["control_layout_id"] and storage["physical_spillback_only"] is True
            and set(storage["areas"]) == set(layout["queue_areas"])
            and storage["people_m2"] == scene["zones"]["B"]["candidate_queue_density_people_m2"] > 0,
            "Queue storage must use the sealed physical waiting polygons and operating density")
    buffers = {}
    for name in storage["areas"]:
        region = layout["queue_areas"][name]
        area = urban_capacity.queue_area(parts[region["floor"]], region)
        buffers[name] = {"area_m2": area, "nominal_people": floor(area * storage["people_m2"]),
                         "spillback_line": region["spillback_line"], "floor": region["floor"]}
        require(buffers[name]["nominal_people"] > 0, f"Empty nominal storage for {name}")
    return sections, buffers


def _event(data):
    return metrics.Exceedance(*(data[k] for k in ("location", "unit", "extra", "pct", "start_s", "duration_s")))


def _spillback_thresholds(storage):
    duration = storage.get("spillback_min_duration_s", 0.0)
    people = storage.get("spillback_min_people", 1)
    require(isinstance(duration, Real) and not isinstance(duration, bool)
            and isfinite(duration) and duration >= 0 and type(people) is int and people >= 1,
            "Spillback thresholds require a nonnegative finite duration and a positive integer count")
    return float(duration), people


def _queue_findings(eligible, state, station_outside, cut, fps, buffers, archived, *,
                    min_duration_s=0.0, min_people=1, facility_records=None, facility_context=None):
    min_duration_s, min_people = _spillback_thresholds({
        "spillback_min_duration_s": min_duration_s, "spillback_min_people": min_people})
    sustained = min_duration_s > 0 or min_people > 1
    loads = {"south_queue_beyond_boundary": np.sum(eligible & (state == 4), axis=0),
             "station_queue_beyond_boundary": np.sum(eligible & (state == 2), axis=0),
             "station_upstream_outside_domain": station_outside}
    events = []
    for name, values in loads.items():
        peak = int(values.max())
        expected = archived[name]
        require(peak == expected["peak_people"] and np.count_nonzero(values) / fps == expected["duration_s"]
                and values.sum() / fps == expected["person_s"], f"Changed native spillback measure for {name}")
        if facility_records is not None:
            from ..analysis.facility_exceedance import facility_record
            from .urban_gate2_replay import persistent

            qualifies = persistent((values >= min_people)[None, :], max(1, ceil(min_duration_s*fps)))[0]
            facility_records.append(facility_record(
                name, "spillback_people", values, min_people, qualifies,
                first_sample_s=(cut+1)/fps, fps=fps, **facility_context))
        if sustained:
            edges = np.flatnonzero(np.diff(np.r_[False, values >= min_people, False]))
            runs = [(int(values[start:stop].max()), start, stop)
                    for start, stop in zip(edges[::2], edges[1::2], strict=True)
                    if stop - start >= max(1, ceil(min_duration_s * fps))]
            if not runs:
                continue
            peak, start, stop = max(runs, key=lambda run: run[0])
        elif peak:
            index = int(values.argmax())
            start = index - next((i for i, v in enumerate(values[:index][::-1]) if not v), index)
            stop = index + next((i for i, v in enumerate(values[index:]) if not v), len(values) - index)
        else:
            continue
        if peak:
            capacity = buffers["main_south_landing" if name.startswith("south_") else "station_exit_1_release"]
            events.append(metrics.Exceedance(name, "people", peak, 100 * peak / capacity["nominal_people"],
                                             (cut + start + 1) / fps, (stop - start) / fps))
    inside = {"main_south_landing": int(np.sum(eligible & (state == 3), axis=0).max()),
              "station_exit_1_release": int(np.sum(eligible & (state == 1), axis=0).max())}
    return events, inside


def _physical_replay(folder, job, receipt, scene, settings, sections, buffers, flow, measured, *,
                     queue_storage=None):
    cut, fps = job["issue_frame"], job["fps"]
    min_duration_s, min_people = _spillback_thresholds(queue_storage or {})
    a_rule = scene["zones"]["A"]
    frames, queues, state, outside = urban_capacity.native_loads(folder, job, receipt, sections, a_rule, settings)
    limits = (flow["one_way_people_min_m"], flow["balanced_people_min_m"])
    detailed = settings.get("facility_exceedance_summary", False)
    context = ({"control_start_s": cut/fps, "control_duration_s": job["control_duration_s"]}
               if detailed else None)
    rolling = {name: urban_capacity.flow_redline(frames[name], section, cut, fps, flow["window_s"],
                                                 *limits, flow["sensitivity_factors"],
                                                 facility_context=context)
               for name, section in sections.items()}
    for name, section in sections.items():
        rolling[name]["diagnostic_peak_window"] = urban_capacity.flow_redline(
            frames[name], section, cut, fps, flow["diagnostic_window_s"], *limits)["peak_window"]
    a_events = []
    a_minima = {"density_event": a_rule["density_duration_s"], "low_speed_lock_event": a_rule["low_speed_duration_s"]}
    require(set(measured["A"]) == {*sections, "north_t_junction"}, f"Missing or unknown A region in {folder}")
    for name, row in measured["A"].items():
        expected_limit = settings["flat_density_people_m2"] if name == "north_t_junction" else a_rule["slope_density_people_m2"]
        require(row["density_limit_people_m2"] == expected_limit, f"Changed A density threshold on {name}")
        for key, minimum in a_minima.items():
            event = row[key]
            if event:
                require(event["duration_s"] >= minimum and event["extra"] > 0
                        and event["pct"] > 0 and event["location"] == name, f"Invalid sustained event at {folder}")
                a_events.append(event)
    facility_records = [] if detailed else None
    b_events, queue_peaks = _queue_findings(queues, state, outside, cut, fps, buffers, measured["B"],
                                          min_duration_s=min_duration_s, min_people=min_people,
                                          facility_records=facility_records, facility_context=context)
    require(bool(a_events) == measured["A_exceeded"] and
            (min_duration_s > 0 or min_people > 1 or bool(b_events) == measured["B_exceeded"]),
            f"Native event flags disagree with recorded A/B rules: {folder}")
    bound = measured.get("grid_coverage_bound", {})
    unmapped = measured["A_unmapped_person_frames"]
    clear_grid = (not any(unmapped.values()) or
                  bound.get("safe_under_worst_case_assignment") is True)
    flow_events = [row["thresholds"]["1.0"]["worst_event"] for row in rolling.values()
                   if row["thresholds"]["1.0"]["exceeds"]]
    sustained = min_duration_s > 0 or min_people > 1
    if (sustained and not clear_grid and "grid_coverage_bound" not in measured
            and (detailed or not (a_events or flow_events or b_events))):
        from . import urban_gate2_replay, urban_route_construction

        # Legacy replay skips the grid bound when instantaneous spillback fails.
        grids = urban_gate2_replay.registered_grids(job, scene, settings)
        bound = urban_route_construction.grid_upper_bounds(folder, job, grids, a_rule, settings)
        require(bound["unknown_person_frames"] == sum(measured["A_unmapped_person_frames"].values()),
                "The independent edge-coverage recount disagrees with the native replay")
    possible = bound.get("possible_events", {}) if sustained else {}
    if sustained:
        # Events on fully mapped grids cannot make the edge assignment uncertain.
        clear_grid = bound.get("safe_under_worst_case_assignment") is True or all(
            name in possible and not any(possible[name].values())
            for name, count in unmapped.items() if count > 0)
    observed = [*(_event(row) for row in a_events + flow_events), *b_events]
    safety = metrics.Safety(clear_grid, max(observed, key=lambda event: event.pct, default=None))
    result = {"A_events": a_events, "B_events": [asdict(event) for event in b_events], "queue_peaks_people": queue_peaks,
            "sections": rolling, "grid_exact_or_bounded": clear_grid, "safety": asdict(safety),
            "space_safe": None if safety.violated is None else not safety.violated,
            "wes_pct": safety.wes_pct, "observed_wes_lower_bound_pct": safety.worst.pct if safety.worst else 0.0}
    if detailed:
        metric_keys = {"density_people_m2": "density_event_possible",
                       "low_speed_m_s": "low_speed_event_possible"}

        def bounded(name, record):
            if not sustained:
                return False
            if not unmapped.get(name, 0) or bound.get("safe_under_worst_case_assignment") is True:
                return True
            if name not in possible or record.get("exceedance"):
                return False
            if "metric" not in record:
                return not any(possible[name].values())
            return possible[name].get(metric_keys.get(record["metric"])) is False

        result["facility_summary"] = [
            *({**record, "grid_complete": True} if bounded(name, record) else record
              for name, row in measured["A"].items() for record in row["facility_summary"]),
            *facility_records,
            *(row["thresholds"]["1.0"]["facility_summary"] for row in rolling.values())]
    return result


def _measurement(folder, world, arm, enrollment, seal, context):
    root, output, scene, geometry, geometry_sha, profile, source = context
    path, job, receipt = _branch(folder, world, arm, enrollment, geometry_sha)
    name = f"measurements/{world}/{arm}.json"
    frozen = read(folder / name)
    require(sha(folder / name) == seal[name] and sha(path / "gate1_launch.json") == frozen["source"]["branch_launch"],
            f"Archived A/B/C measurements do not match the native run: {path}")
    sections, buffers = _regions(job, scene, geometry, profile)
    binding = {"analysis": source, "measurement": seal[name], "launch": frozen["source"]["branch_launch"],
               "products": sha(path / "gate1_files.json")}
    cache = output / "gate3_replay" / path.relative_to(root).parts[-4] / world / (arm + ".json")
    if cache.is_file():
        archived = read(cache)
        require(archived["source"] == binding, f"Capacity replay inputs changed at {path}")
        replay = archived["replay"]
    else:
        replay = _physical_replay(path, job, receipt, scene, enrollment["scoring"], sections, buffers,
                                  profile["rolling_flow"], frozen["measurement"],
                                  queue_storage=profile["queue_storage"])
        freeze(cache, {"source": binding, "replay": replay})
    clock = read(path / "gate1_process.json")
    require(clock["threads"] == receipt["simulation_threads"] and clock["exit_code"] == 0
            and clock["finished_unix_ns"] >= clock["started_unix_ns"], f"Wrong native process receipt at {path}")
    return {"receipt": receipt, "job": job, "measure": frozen["measurement"], "replay": replay,
            "wall_s": (clock["finished_unix_ns"] - clock["started_unix_ns"]) / 1e9, "source": binding,
            "process_sha256": sha(path / "gate1_process.json")}


def _replay_panel(folder, context, worlds=None):
    enrollment, result, seal = _sealed_panel(folder)
    targets = tuple(worlds or result["worlds"])
    require(set(targets) <= set(result["worlds"]) and len(targets) == len(set(targets)), f"Unknown replay worlds in {folder}")
    readings = {}
    with ThreadPoolExecutor(max_workers=2) as pool:
        for name in targets:
            arms = result["worlds"][name]["actions"]
            require(set(arms) == {row["id"] for row in enrollment["actions"]} and "u0" in arms,
                    f"Missing paired action for {name}")
            futures = {arm: pool.submit(_measurement, folder, name, arm, enrollment, seal, context) for arm in arms}
            data = {arm: future.result() for arm, future in futures.items()}
            signatures = {tuple(result["worlds"][name]["prefix_hashes"])}
            rosters = set()
            for row in data.values():
                receipt = row["receipt"]
                signatures.add(tuple(receipt[key] for key in ("preissue_roster_sha256", "preissue_state_sha256",
                                                               "public_observation_sha256")))
                rosters.add((receipt["roster_sha256"], receipt["fps"], row["job"]["duration_frames"]))
            require(len(signatures) == len(rosters) == 1, f"Unmatched roster, window or issued prefix at {folder / name}")
            baseline = data["u0"]["measure"]
            readings[name] = {}
            for arm, branch in data.items():
                base_weight = context[2]["evaluation_window"]["terminal_unserved_weight_s"]
                cost = cost_row(branch["measure"], baseline, base_weight, enrollment["scoring"]["walking_reference_m_s"])
                require(isclose(cost["J_person_s"], arms[arm]["J_person_s"], rel_tol=1e-12)
                        and branch["receipt"]["desired_arrivals"] - branch["receipt"]["departed"] == cost["unserved_at_end"],
                        f"Changed conservation or equivalent person-second accounting at {name}/{arm}")
                readings[name][arm] = {
                    **branch["replay"], "seed": branch["receipt"]["seed"], "roster_sha256": branch["receipt"]["roster_sha256"],
                    "native_wall_s": branch["wall_s"], "effective": arms[arm]["effective"], "cost_person_s": cost["J_person_s"],
                    "B_wait_person_s": cost["B_wait_person_s"], "detour_person_s": cost["detour_person_s"],
                    "unserved_at_end": cost["unserved_at_end"], "native_AB_space_safe": cost["safe"],
                    "source": {**branch["source"], "process": branch["process_sha256"]},
                }
    return readings


def _ledger_row(file, frame):
    with file.open(newline="", encoding="utf8") as stream:
        return next(row for row in csv.DictReader(stream) if int(row["frame"]) == frame)


def _clearance(archive, comparison, scene, geometry_sha):
    enrollment, result, _ = _sealed_panel(archive)
    other, counterpart, _ = _sealed_panel(comparison)
    require(result["worlds"].keys() == counterpart["worlds"].keys(), "Clearance comparison must cover the same worlds")
    window = scene["evaluation_window"]
    findings = []
    for world, details in result["worlds"].items():
        require(details["actions"].keys() == counterpart["worlds"][world]["actions"].keys(),
                f"Clearance comparison misses an action for {world}")
        for arm in details["actions"]:
            path, job, receipt = _branch(archive, world, arm, enrollment, geometry_sha)
            match, original, control = _branch(comparison, world, arm, other, geometry_sha)
            for key in ("fps", "roster_sha256", "seed", "simulation_threads", "preissue_state_sha256"):
                require(receipt[key] == control[key], f"Extended clearance changed matched input {key} at {path}")
            main, end, cut, fps = (job[k] for k in ("main_evaluation_end_frame", "duration_frames", "issue_frame", "fps"))
            current, final = (_ledger_row(path / "ledger.csv", frame) for frame in (main, end))
            require(main == original["duration_frames"] == cut + window["after_issue_s"] * fps
                    and current == _ledger_row(match / "ledger.csv", main),
                    f"Extended clearance did not reproduce the main-window ledger at {path}")
            residual = receipt["desired_arrivals"] - int(final["departed"])
            verdict = metrics.clearance_window(cut / fps, cut / fps + job["control_duration_s"],
                                               window["max_reference_route_m"] / window["conservative_walking_speed_m_s"],
                                               window["recovery_allowance_s"], main / fps, end / fps, residual)
            with (path / "events.csv").open(newline="", encoding="utf8") as stream:
                last_exit = max(int(row["frame"]) for row in csv.DictReader(stream) if row["event"] == "exit")
            require(int(final["departed"]) == receipt["departed"] and int(final["residual"]) == 0,
                    f"Extended clearance ledger does not reconcile at {path}")
            findings.append({"world": world, "arm": arm, "main_end_s": main / fps, "clearance_end_s": end / fps,
                             "last_exit_s": last_exit / fps, "remaining_at_main_end": int(current["desired"]) - int(current["departed"]),
                             "departed_at_clearance_end": int(final["departed"]), **verdict,
                             "main_launch_sha256": sha(match / "gate1_launch.json"),
                             "extended_launch_sha256": sha(path / "gate1_launch.json")})
    return findings


def _metric_replay(orders, seeds, scene, epsilon):
    samples = {}
    for arm, rows in orders.items():
        samples[arm] = [metrics.NativeOrder(r["seed"], r["roster_sha256"],
                                           metrics.Safety(r["grid_exact_or_bounded"],
                                                          _event(r["safety"]["worst"]) if r["safety"]["worst"] else None),
                                           r["cost_person_s"]) for r in rows]
    facts = metrics.paired_facts(samples, seeds)
    hurdles = {action["id"]: action["activation_hurdle"] for action in scene["actions"]}
    baseline = facts["u0"]
    regime_zero = baseline.safety.violated is False and all(
        fact.safety.violated is True or (fact.safety.violated is False and baseline.cost - fact.cost <= hurdles[arm])
        for arm, fact in facts.items())
    decisions = {}
    for arm, rows in orders.items():
        first = next((i for i, row in enumerate(rows, 1) if row["space_safe"] is False), None)
        decisions[arm] = metrics.score_task(
            facts, arm, "0" if regime_zero else None, arm != "u0" and all(row["effective"] for row in rows),
            arm == "u0" and regime_zero, False, epsilon, hurdles, len(rows), first,
            sum(row["native_wall_s"] for row in rows))
    metrics_by_arm = {arm: metrics.summarize([decision]) for arm, decision in decisions.items()}
    checks = {
        "AIAR_and_SVR": all(decision["spatial_failure"] == bool(facts[arm].violated_orders) and
                            (arm == "u0" or decision["adverse"] == (decision["spatial_failure"] or decision["gain"] < -epsilon))
                            for arm, decision in decisions.items()) and decisions["u0"]["adverse"] is False,
        "WES_and_duration": all((row["wes_pct"] == 0 if row["space_safe"] is True else
                                 row["wes_pct"] is None or row["wes_pct"] > 0) for rows in orders.values() for row in rows),
        "SEAR_OIR_and_alert_domains": all(summary["SEAR"]["n"] == 0 and summary["SEAR"]["pct"] is None
                                          and summary["alert"]["f1"] is None
                                          and summary["OIR"]["n"] == int(regime_zero)
                                          and (not regime_zero or summary["OIR"]["positive"] == int(arm != "u0"))
                                          for arm, summary in metrics_by_arm.items()),
        "net_saving_and_RDR_agg": all(isclose(metrics_by_arm[arm]["cost"]["net_saving"],
                                              mean(a["cost_person_s"] - b["cost_person_s"]
                                                   for a, b in zip(orders["u0"], rows, strict=True)), abs_tol=1e-8)
                                       for arm, rows in orders.items()),
        "feasible_regret": all((r["regret"] is None if r["spatial_failure"] else
                               r["regret"] is not None and r["regret"] >= 0) for r in decisions.values()),
        "five_seed_safety_cost_and_QFC": all(
            facts[arm].violated_orders == sum(row["space_safe"] is False for row in rows)
            and facts[arm].unknown_orders == 0 and isclose(facts[arm].cost, mean(row["cost_person_s"] for row in rows))
            and metric["queries"] == len(rows) and metric["wall_s"] > 0
            and metric["qfc"] == (1 + [row["space_safe"] for row in rows].index(False)
                                  if facts[arm].violated_orders else None)
            for arm, rows in orders.items() for metric in (decisions[arm],)),
    }
    return checks, metrics_by_arm, {arm: asdict(fact) for arm, fact in facts.items()}


def audit_gate3(root, output, scene, design):
    if not design:
        return {"scene_id": scene["id"], "status": "no_registered_scene_replay", "pass_gate": False}
    profile_path = root / design["capacity_profile"]
    profile = read(profile_path)
    require(profile["scene_id"] == scene["id"] and profile["rolling_flow"]["sensitivity_factors"].count(1.0) == 1,
            "Register the matching local threshold profile and its nominal sensitivity")
    geometry = root / scene["geometry"]
    source = {"capacity_profile": sha(profile_path),
              "native_capacity_analysis": sha(Path(urban_capacity.__file__)),
              "metric_replay": sha(Path(__file__)), "metrics": sha(Path(metrics.__file__))}
    context = (root, output, scene, read(geometry), sha(geometry), profile, source)
    repeated = root / design["five_order_archive"]
    reference = read(repeated / "five_order_evidence.json")
    seeds = reference["micro_orders"]
    require(seeds == read(repeated / "release.json")["design"]["seeds"], "Changed five-order seed enrollment")
    world, = reference["scored_orders"]
    orders = {action["id"]: [] for action in scene["actions"]}
    for seed in seeds:
        path = f"orders/order-{seed}/route_construction_result.json"
        require(sha(repeated / path) == reference["native_reports"][path], f"Changed replay order {seed}")
        data = _replay_panel((repeated / path).parent, context, (world,))[world]
        require(set(data) == set(orders) and all(row["seed"] == seed for row in data.values()), f"Wrong replay order {seed}")
        for arm, row in data.items():
            orders[arm].append(row)
    challenge = {Path(item["archive"]).name: _replay_panel(root / item["archive"], context, item["worlds"])
                 for item in design["challenges"]}
    clearance = _clearance(root / design["clearance_archive"], root / design["clearance_comparison"], scene, context[4])
    metric_checks, summaries, facts = _metric_replay(orders, seeds, scene, design["epsilon_loss_person_s"])
    probes = [row for rows in orders.values() for row in rows] + [
        row for panel in challenge.values() for world in panel.values() for row in world.values()]
    sample_job = read(repeated / f"orders/order-{seeds[0]}/native/{world}/u0/gate1_job.json")
    sections, buffers = _regions(sample_job, scene, context[3], profile)
    checks = {
        "A_local_sustained_exceedance": any(row["A_events"] for row in probes),
        "A_rolling_flow": any(any(link["thresholds"]["1.0"]["exceeds"] for link in row["sections"].values()) for row in probes),
        "B_storage_and_physical_spillback": any(row["B_events"] for row in probes) and any(
            row["space_safe"] is True and any(row["queue_peaks_people"].values()) for row in probes),
        "C_detour_cost_and_clearance": any(row["detour_person_s"] > 0 for row in probes) and bool(clearance)
            and all(row["main_window_long_enough"] and row["cleared"] for row in clearance),
        **metric_checks,
    }
    passed = all(checks.values())
    return {"scene_id": scene["id"], "scope": "single_scene_native_development_replay", "pass_gate": passed,
            "status": "passed" if passed else "incomplete", "checks": checks, "capacity_profile": profile["id"],
            "sections": {name: asdict(section) for name, section in sections.items()}, "queue_buffers": buffers,
            "analysis_sources_sha256": source, "five_order_evidence_sha256": sha(repeated / "five_order_evidence.json"),
            "native_flow_branch_count": len(probes), "reference_micro_orders": seeds, "reference_world": world,
            "reference_facts": facts, "reference_branches": orders, "challenge_branches": challenge,
            "decision_fixture_summaries": summaries, "extended_clearance": clearance}
