"""Calibration-only native action-band probe, independent of formal benchmark runners."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from numbers import Real
from statistics import mean

import numpy as np

from ..config.experiment import identifier
from ..evaluation import urban_prefix_calibration as calibration, urban_heldout_truth as scoring
from ..evaluation.dual_track_bank import audit_identifiability_and_band
from ..evaluation.urban_oracle_v2 import build_facility_exceedance_summary
from ..orchestration.native_capacity import MAX_WORKERS, THREADS
from ..provenance import digest, exclusive, freeze, read, sha
from ..simulation import resident_placement, urban_gate1
from . import urban_acceptance, urban_native_controls, urban_compatibility_projection
from .urban_bank import require


def calibration_histories(splits):
    """Validate the split membership before accessing any probe or prefix evidence."""
    histories = {}
    excluded = {row["id"] for name, rows in splits.items() if name != "calibration" for row in rows}
    for row in splits["calibration"]:
        ident = identifier(row["id"])
        require(row.get("split") == "calibration" and ident not in excluded and ident not in histories,
                f"Not a unique calibration history: {ident}")
        histories[ident] = row
    return histories


def validate_cases(cases, histories):
    require(isinstance(cases, list) and bool(cases), "Select nonempty calibration probe cases")
    for case in cases:
        ident = case.get("history_id")
        require(ident in histories and histories[ident].get("split") == "calibration",
                f"History is not in the calibration split: {ident}")
        order = case.get("order_index")
        require(type(order) is int and 0 <= order < len(histories[ident]["search_seeds"]),
                "Use a registered calibration search order")
        require(("world_indices" in case) != ("states" in case),
                "Select world_indices or explicit states, not both")
        if "world_indices" in case:
            indices = case["world_indices"]
            require(isinstance(indices, list) and bool(indices) and
                    all(type(i) is int and i >= 0 for i in indices) and len(set(indices)) == len(indices),
                    "Expected distinct nonnegative world indices")
        else:
            states = case["states"]
            require(isinstance(states, list) and bool(states), "Expected explicit states")
            ids = [identifier(row["id"]) for row in states]
            require(len(ids) == len(set(ids)) and all(isinstance(row["state"], dict) for row in states),
                    "Expected distinct explicit state IDs and state mappings")
    return cases


def facility_summary(measurement):
    """Extract validated time-resolved records; never substitute worst-event durations."""
    records = measurement.get("facility_summary")
    require(isinstance(records, list) and bool(records), "Missing measured facility summary")
    rows = build_facility_exceedance_summary(records)
    require(len({(row["facility"], row["metric"]) for row in rows}) == len(rows),
            "Duplicate facility metrics")
    return rows


def _scoring_settings(root, preset, parent, scene, protocol, controls):
    for source in (preset, scene, protocol, controls):
        if "scoring" in source:
            return source["scoring"]
    # Reuse the acceptance panel's registered base scoring settings if not
    # explicitly supplied. No scene-specific defaults or guessed thresholds.
    registered = read(root / parent["gate3"]["five_order_archive"] / "release.json")
    panel = registered["design"]["panel"]
    return read(root / panel["reversal_preset"])["scoring"]


def _fit(records, histories, protocol, preset):
    require(bool(records) and all(r["history"] in histories for r in records),
            "Prefix archive contains a non-calibration history")
    forecasts = {h: histories[h]["demand"]["future_forecast"] for h in sorted({r["history"] for r in records})}
    issue, bounds = protocol["issue_s"], protocol["feature_bounds"]
    disc_shrinkage = preset.get("disc_shrinkage", 0.0)
    rules = preset.get("feature_scales_rule", {})
    require(isinstance(rules, dict) and all(name in bounds and rule == "sum_south_lateral_point"
                                           for name, rule in rules.items()), "Invalid feature_scales_rule")
    scales_by_history = {}
    if rules:
        scales_by_history = {
            h: dict.fromkeys(rules, sum(v["point"] for v in forecast["south_lateral_people_min"].values()))
            for h, forecast in forecasts.items()
        }
        records = [{**r, "feature_scales": {**r.get("feature_scales", {}), **scales_by_history[r["history"]]}}
                   for r in records]
    fit = calibration.fit_multivariate(records, issue, bounds,
                                       identifiability_thresholds=preset["identifiability_thresholds"],
                                       disc_shrinkage=disc_shrinkage)
    cases, pools = calibration.audit_multivariate(records, issue, bounds, forecasts,
                                                 feature_scales_by_history=scales_by_history,
                                                 disc_shrinkage=disc_shrinkage)
    return fit, cases, pools


def _resolve_states(cases, histories, pools, bounds, out):
    resolved = []
    seen = set()
    for case in cases:
        history_id = case["history_id"]
        history = histories[history_id]
        order = case["order_index"]
        seed = history["search_seeds"][order]
        if "states" in case:
            states = case["states"]
        else:
            worlds = pools.get(history_id, {}).get("worlds", [])
            require(all(i < len(worlds) for i in case["world_indices"]), "World index outside the calibration LOO pool")
            states = [{"id": f"w{i:03}", "state": worlds[i]["state"]} for i in case["world_indices"]]
        domain = calibration.forecast_domain(bounds, history["demand"]["future_forecast"])
        for row in states:
            ident, state = identifier(row["id"]), row["state"]
            require(set(state) == set(domain) and all(isinstance(state[k], Real) and not isinstance(state[k], (bool, np.bool_))
                    and np.isfinite(state[k]) and lo-1e-9 <= state[k] <= hi+1e-9
                    for k, (lo, hi) in domain.items()), "State outside registered forecast support")
            key = (history_id, ident, order)
            require(key not in seen, "Duplicate calibration state/order")
            seen.add(key)
            resolved.append({"history_id": history_id, "id": ident, "order_index": order, "seed": seed,
                             "state": {name: float(value) for name, value in state.items()}, "folder": (out/"cases"/history_id/ident/f"order-{order}").as_posix()})
    return resolved


def _archive_prefix(root, preset, histories, *, expected_binding=None):
    path = root / preset["prefix_archive"]
    if path.is_dir() or expected_binding is not None and path.suffix != ".json":
        path /= "release.json"
    if expected_binding is not None:
        require(path.is_file(), f"Collect and evaluate the dedicated versioned prefix calibration first: {path}")
    base = read(path)
    require(base.get("split") == "calibration" and base.get("formal_benchmark_allowed") is False,
            "Require a calibration-only prefix release")
    if expected_binding is not None:
        require(base.get("candidate_identity") == {"versioned_design": expected_binding},
                "Incompatible versioned calibration prefix design; legacy operators cannot be reused")
        require((path.parent/"development_compatibility.json").is_file(),
                "Evaluate the dedicated versioned prefix calibration before registering the bank")
    # Check each archived job before asking the existing loader to read its packet.
    for name in base["plans"]:
        branch = (path.parent / name).resolve()
        require(branch.is_relative_to(path.parent.resolve()), "Invalid prefix path")
        require(read(branch/"gate1_job.json")["history_id"] in histories,
                "Prefix archive contains a non-calibration history")
    records, _, old_protocol, _, _ = urban_compatibility_projection.archived_records(root, preset, path)
    require(all(row["history"] in histories for row in records), "Non-calibration prefix record")
    return records, old_protocol, path


def _branch_path(case, action):
    return Path(case["folder"])/"native"/case["history_id"]/str(case["seed"])/action


def _job(root, case, history, scene, protocol, layout, action, placement):
    branch = _branch_path(case, action["id"])
    job = urban_native_controls.branch_job(root, branch, scene, protocol, history,
                                          {"id": case["id"], **case["state"]}, case["seed"], layout, action)
    require(job["simulation_threads"] == THREADS and
            job["control_duration_s"] == scene["control_assumptions"]["control_duration_s"],
            "Native job changed threads or v2 control duration")
    return resident_placement.prepare_job(job, placement) if placement is not None else job


def _verify_branch(branch, job):
    require(digest(read(branch/"gate1_job.json")) == digest(job), "Changed registered native job")
    receipt = urban_gate1.verify_trial(branch)
    require(receipt["success"] and receipt["simulation_threads"] == THREADS and
            receipt["history_id"] == job["history_id"] and receipt["seed"] == job["seed"] and
            receipt["sqlite_quick_check"] == "ok" and receipt["max_mass_residual"] == receipt["exit_errors"] == 0,
            "Invalid native probe receipt")
    if "resident_plan" in job:
        require(read(branch/"resident_start.json")["quality_passed"] is True, "Native resident placement failed")
    return {"launch": sha(branch/"gate1_launch.json"), "products": sha(branch/"gate1_files.json")}


def summarize_group(group):
    """Reduce paired action scores, preserving unknown safety and signed savings."""
    actions = group["actions"]
    base = actions["u0"]
    rows = {}
    for arm, row in actions.items():
        safe, effective = row["space_safe"], row["physical_effect"]
        require((safe is None or type(safe) is bool) and type(effective) is bool and
                np.isfinite(row["J_person_s"]) and row["J_person_s"] >= 0, "Invalid native probe score")
        rescue = (None if safe is None or base["space_safe"] is None else
                  arm != "u0" and safe and not base["space_safe"] and effective)
        rows[arm] = {"safe": safe, "effective": effective, "rescue": rescue,
                     "J": row["J_person_s"], "dJ": base["J_person_s"] - row["J_person_s"],
                     "facility_summary": facility_summary(row)}
    return rows


def _report(fit, loo, scores, preset):
    action_ids = list(scores[0]["actions"])
    bands = {}
    for arm in action_ids:
        rows = [case["actions"][arm] for case in scores]
        bands[arm] = {"safe_rate": mean(r["safe"] is True for r in rows),
                      "unknown_safety": sum(r["safe"] is None for r in rows),
                      "effective_rate": mean(r["effective"] for r in rows),
                      "rescue_rate": mean(r["rescue"] is True for r in rows),
                      "mean_J": mean(r["J"] for r in rows), "mean_dJ": mean(r["dJ"] for r in rows)}
    thresholds = {**preset["identifiability_thresholds"], **preset["action_band_thresholds"]}
    cov = fit["covariance"]
    audit = audit_identifiability_and_band(
        fit["response_physical"], list(fit["feature_bounds"]),
        obs_trace=float(np.trace(cov["observation"])), disc_trace=float(np.trace(cov["discrepancy"])),
        sim_trace=float(np.trace(cov["simulation"])),
        action_summaries={arm: row for arm, row in bands.items() if arm != "u0"}, **thresholds)
    coverage = [{"noise": noise, "cases": len(rows),
                 "coverage": mean(r["native_state_inside_accepted_region"] for r in rows)}
                for noise in sorted({r["noise"] for r in loo})
                for rows in [[r for r in loo if r["noise"] == noise]]]
    return {"split": "calibration", "formal_benchmark_allowed": False, "operator": fit,
            "identifiability_pass": audit["identifiability_pass"], "loo_coverage": coverage,
            "loo_cases": loo, "states": scores, "actions": bands, "audit": audit}


def command(args, preset):
    """Plan, register, run, evaluate or verify a small calibration-only probe."""
    require(args.stage in ("plan", "register", "run", "evaluate", "verify") and
            args.workers in (None, *range(1, MAX_WORKERS+1)) and
            not any(getattr(args, key, None) is not None for key in
                    ("config", "bank_dir", "policy", "initializer", "assessment", "frozen_workspace")),
            "Use calibration probe stages without overrides and at most two workers")
    root = args.workspace.resolve()
    parent_path = root/preset["acceptance_preset"]
    parent = read(parent_path)
    previous_scene, previous_protocol, splits, _, identity = urban_acceptance.candidate(
        root, parent, root/parent["candidate_archive"])
    histories = calibration_histories(splits)
    cases = validate_cases(preset["probe_cases"], histories)
    scene, capacity, protocol = (read(root/preset[k]) for k in ("scene_config", "capacity_config", "protocol"))
    require(scene["geometry_sha256"] == previous_scene["geometry_sha256"] and
            protocol["issue_s"] == previous_protocol["issue_s"] and capacity["scene_id"] == scene["id"],
            "Probe scene, geometry or issue time differs from the calibration inputs")
    archive = root/preset["native_archive"]
    controls = read(archive/"release.json")
    layout = controls["layout"]
    model = archive/"model/controls.mm"
    model_hash = sha(model)
    require(model_hash == read(model.parent/"build_files.json")[model.name] and controls["native_threads"] == THREADS
            and capacity["control_layout_id"] == layout["id"], "Changed native control model or layout")
    scene = {**scene, "model": str(model), "model_sha256": model_hash, "simulation_threads": THREADS}
    require(type(scene["control_assumptions"]["control_duration_s"]) in (int, float)
            and np.isfinite(scene["control_assumptions"]["control_duration_s"])
            and scene["control_assumptions"]["control_duration_s"] > 0, "Invalid v2 control duration")
    from ..evaluation.open_scene_metric_replay import _spillback_thresholds
    _spillback_thresholds(capacity["queue_storage"])
    actions = [identifier(a["id"]) for a in scene["actions"]]
    require("u0" in actions and len(actions) > 1 and len(set(actions)) == len(actions), "Invalid action menu")
    scoring_settings = {**_scoring_settings(root, preset, parent, scene, protocol, controls),
                        "facility_exceedance_summary": True}
    records, prefix_protocol, prefix_release = _archive_prefix(root, preset, histories)
    require(protocol["issue_s"] == prefix_protocol["issue_s"], "Calibration prefix issue time changed")
    require(bool(records) and all(r["history"] in histories for r in records),
            "Prefix archive contains a non-calibration history")
    fit, loo, pools = (None, None, {})
    if args.stage in ("evaluate", "verify") or any("world_indices" in case for case in cases):
        fit, loo, pools = _fit(records, histories, protocol, preset)

    require(args.out is not None or args.stage == "plan", "Supply --out outside artifacts/ for a calibration probe")
    out = ((args.out or root/"calibration_probes").resolve()/identifier(preset["id"])).resolve()
    require(not out.is_relative_to((root/"artifacts").resolve()), "Keep calibration probe outputs outside artifacts/")
    resolved = _resolve_states(cases, histories, pools, protocol["feature_bounds"], out)
    summary = {"release": str(out/"release.json"), "registration": str(out/"registration.json"),
               "split": "calibration", "histories": sorted({r["history_id"] for r in resolved}),
               "states": len(resolved), "actions": actions, "planned_native_branches": len(resolved)*len(actions),
               "threads_per_branch": THREADS, "max_workers": MAX_WORKERS, "formal_benchmark_allowed": False}
    if args.stage == "plan":
        return summary

    method = preset.get("initial_resident_method", resident_placement.METHOD)
    require(method in (resident_placement.METHOD, "native_default"), "Unknown resident placement method")
    placement = resident_placement.policy(model) if method == resident_placement.METHOD else None
    jobs = [(_branch_path(case, action["id"]), _job(root, case, histories[case["history_id"]],
             scene, protocol, layout, action, placement)) for case in resolved for action in scene["actions"]]
    package = Path(__file__).resolve().parents[1]
    sources = {p.relative_to(package).as_posix(): sha(p) for folder in
               ("simulation", "analysis", "evaluation", "observations", "experiments")
               for p in sorted((package/folder).glob("*.py"))}
    contract = {"preset": preset, "candidate_identity": identity, "split": "calibration",
                "scene": scene, "capacity": capacity, "protocol": protocol, "layout": layout,
                "prefix_release_sha256": sha(prefix_release), "prefix_records_sha256": digest(records),
                "model_release_sha256": sha(archive/"release.json"), "model_sha256": model_hash,
                "scoring": scoring_settings, "resident_placement": placement, "sources": sources,
                "states": resolved, "jobs": {p.relative_to(out).as_posix(): digest(j) for p, j in jobs},
                "formal_benchmark_allowed": False}
    registration, release, report_path = (out/name for name in ("registration.json", "release.json", "probe_report.json"))
    with exclusive(out):
        if args.stage == "register":
            freeze(registration, contract)
            return summary
        require(registration.is_file() and digest(read(registration)) == digest(contract),
                "Register unchanged calibration probe inputs before continuing")
        if args.stage == "run":
            def run(item):
                branch, job = item
                if not (branch/"gate1_launch.json").is_file():
                    if placement is None:
                        urban_gate1.run_trial(branch, job)
                    else:
                        resident_placement.run_prepared(branch, job)
                return _verify_branch(branch, job)

            with ThreadPoolExecutor(max_workers=args.workers or MAX_WORKERS) as workers:
                list(workers.map(run, jobs))
            return {**summary, "sealed_native_branches": len(jobs)}
        reference = args.reference.resolve()
        require(reference == (release if args.stage == "verify" else registration),
                "Evaluate with registration.json and verify with release.json")
        native = {p.relative_to(out).as_posix(): _verify_branch(p, j) for p, j in jobs}
        scores = []
        for case in resolved:
            history = histories[case["history_id"]]
            folder = Path(case["folder"])
            inputs = (scene, protocol, None, layout, capacity, {history["id"]: {"state": case["state"]}},
                      {"scoring": scoring_settings})
            if args.stage == "verify":
                require(all((folder/"evaluation"/"measurements"/history["id"]/str(case["seed"])/(arm+".json")).is_file()
                            for arm in actions), "Missing frozen native measurement")
            group = scoring._score_group(folder, inputs, history, case["seed"], sources)
            require(group["paired_preissue"] is True, "Unpaired calibration native group")
            scores.append({**case, "actions": summarize_group(group)})
        report = _report(fit, loo, scores, preset)
        measurement_paths = [Path(case["folder"])/"evaluation"/"measurements"/case["history_id"]/
                             str(case["seed"])/(arm+".json") for case in resolved for arm in actions]
        measurements = {p.relative_to(out).as_posix(): sha(p) for p in measurement_paths}
        final = {"registration_sha256": sha(registration), "report_digest": digest(report), "native": native,
                 "measurements": measurements, "formal_benchmark_allowed": False}
        if args.stage == "evaluate":
            freeze(report_path, report)
            freeze(release, {**final, "report_sha256": sha(report_path)})
        require(read(release) == {**final, "report_sha256": sha(report_path)} and
                digest(read(report_path)) == digest(report), "Changed calibration probe report or evidence")
        return {**summary, "report": str(report_path), "identifiability_pass": report["identifiability_pass"],
                "loo_coverage": report["loo_coverage"], "action_band_pass": report["audit"]["action_band_pass"],
                "verified": args.stage == "verify"}
