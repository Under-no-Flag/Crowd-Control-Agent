"""Prospective split and reference-prefix audit using complete, frozen source recipes."""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from inspect import getfile
from pathlib import Path

from ..config.experiment import identifier
from ..evaluation.single_scene_gate4_audit import QUOTAS
from ..evaluation.urban_compatibility_projection import project_operator, project_readings
from ..evaluation.urban_prefix_calibration import contains_state, forecast_domain, summarize
from ..observations.urban_compatibility import compatible_pool
from ..orchestration.native_capacity import MAX_WORKERS, THREADS
from ..provenance import digest, exclusive, freeze, read, sha
from ..simulation import urban_gate1
from .urban_acceptance import candidate
from .urban_bank import require
from .urban_native_controls import branch_job
from .urban_prefix_calibration import measurements, state_at_forecast


def audit_unique(rows, fields):
    """Compare content across distinct histories, independently of their IDs."""
    for field in fields:
        values = [r[field] for r in rows]
        require(len(values) == len(set(values)), f"Duplicate {field} among reference histories")


def visible_fingerprint(rows, issue):
    """Fingerprint only issued public counts, in canonical sensor/time order."""
    keys = ("camera", "observed_at", "available_at", "occupancy_people", "forward_crossings_people",
            "reverse_crossings_people")
    observed = sorted(tuple(row[k] for k in keys) for row in rows if row["available_at"] <= issue)
    require(observed and all(0 < r[1] <= r[2] and min(r[3:]) >= 0 for r in observed)
            and len({r[:2] for r in observed}) == len(observed), "Invalid issued public counts")
    return digest([issue, observed])


def enrollment(root, out, preset):
    parent = read(root/preset["acceptance_preset"])
    scene, protocol, splits, _, identity = candidate(root, parent, root/parent["candidate_archive"])
    dev = root/preset["development_archive"]
    training = read(dev/"release.json")
    require(training["candidate_identity"] == identity and training["split"] == "calibration"
            and sha(dev/"development_compatibility.json") == preset["development_fit_sha256"],
            "Unexpected source or measurement fit")
    prior = read(root/preset["noise_calibration_release"])
    minute = read(dev/"development_compatibility.json")["operator"]
    op, matrix = project_operator(minute)
    require(prior["training_release_sha256"] == sha(dev/"release.json") and op == prior["registered_operators"]["original"],
            "The frozen reference operator must match the archived development fit")
    native = root/preset["native_archive"]
    model = native/"model/controls.mm"
    require(sha(model) == training["model_sha256"] and sha(native/"release.json") == training["model_release_sha256"],
            "Changed native source")
    scene = {**scene, "model": str(model), "model_sha256": training["model_sha256"], "simulation_threads": THREADS}
    layout = read(native/"release.json")["layout"]
    action = next(a for a in scene["actions"] if a["id"] == "u0")
    reserved = set()
    for histories in splits.values():
        for h in histories:
            reserved.update(range(h["history_seed"], h["history_seed"] + 3))
            for k in ("search_seeds", "certification_seeds", "evaluation_seeds"):
                reserved.update(h[k])
    for h in prior["histories"]:
        reserved.update(range(h["history_seed"], h["history_seed"] + 3))
        reserved.add(h["simulation_seed"])
    rows, jobs, forecasts = [], [], {}
    for split in QUOTAS:
        for source in sorted(splits[split], key=lambda r: r["id"]):
            base = preset["seed_base"] + 32 * len(rows)
            # Independent draws for the roster (three streams), native reference,
            # observation perturbation, pool sampling, search, certification and final score.
            streams = {"roster": list(range(base, base+3)), "reference": [base+3], "noise": [base+4],
                       "pool": [base+5], "search": list(range(base+6, base+14)),
                       "certification": list(range(base+14, base+19)), "evaluation": list(range(base+19, base+24))}
            seeds = [s for group in streams.values() for s in group]
            require(len(seeds) == len(set(seeds)) and reserved.isdisjoint(seeds) and 0 < min(seeds) <= max(seeds) < 2**31,
                    "Overlapping or invalid reference random streams")
            reserved.update(seeds)
            name = identifier("ref-" + source["id"])
            history = {"id": name, "history_seed": base, "demand": source["demand"]}
            state = state_at_forecast(history, preset["reference_stock_people"], preset["reference_remaining_dwell_s"])
            forecasts[name] = source["demand"]["future_forecast"]
            folder = out/"native"/split/name
            job = branch_job(root, folder, scene, protocol, history, {"id": "reference", **state}, base+3, layout, action)
            roster = job["roster_sha256"]
            job["duration_frames"] = job["issue_frame"]
            job["roster"] = [p for p in job["roster"] if p["arrival_frame"] < job["issue_frame"]]
            job["roster_sha256"] = digest(job["roster"])
            job["collection_role"] = "gate4_reference_prefix"
            rows.append({"id": name, "split": split, "source_id": source["id"], "source_sha256": digest(history["demand"]),
                         "family_sha256": digest(history["demand"]["preissue"]), "streams": streams,
                         "full_roster_sha256": roster, "prefix_roster_sha256": job["roster_sha256"], "job_sha256": digest(job)})
            jobs.append((folder, job, state))
    audit_unique(rows, ("id", "source_id", "source_sha256", "family_sha256", "full_roster_sha256", "prefix_roster_sha256"))
    require(Counter(r["split"] for r in rows) == {k: sum(v.values()) for k, v in QUOTAS.items()},
            "Reference intake must preserve the entire frozen split population")
    contract = {"settings": preset, "source": identity, "previous_calibration_release": sha(root/preset["noise_calibration_release"]),
                "analysis_hashes": {f.__module__: sha(Path(getfile(f))) for f in
                                    (project_readings, summarize, compatible_pool, measurements, branch_job)},
                "operator_sha256": digest(op), "code_sha256": sha(Path(__file__)), "reference_histories": rows,
                "formal_selection": False, "native_threads": THREADS, "max_native_workers": MAX_WORKERS}
    return contract, jobs, forecasts, scene, protocol, minute, op, matrix


def command(args, preset):
    require(args.stage in ("plan", "register", "collect", "evaluate", "verify") and args.config is None and args.bank_dir is None
            and not any(getattr(args, k) for k in ("initializer", "policy", "assessment"))
            and args.workers in ((None, 1, MAX_WORKERS) if args.stage == "collect" else (None,)), "Invalid intake command")
    root = args.workspace.resolve()
    out = (args.out or root/"artifacts/unified").resolve()/identifier(preset["id"])
    release = out/"release.json"
    contract, jobs, forecasts, scene, protocol, minute, op, matrix = enrollment(root, out, preset)
    rows = contract["reference_histories"]
    if args.stage == "plan":
        return {"reference_histories": len(rows), "native_prefixes": len(jobs), "formal_selection": False}
    with exclusive(out):
        if args.stage == "register":
            require(release.exists() or not (out/"native").exists(), "Prospective registration must precede observations")
            freeze(release, contract)
            return {"registered": len(rows), "sha256": sha(release)}
        require(read(release) == contract, "Reference registration changed")
        if args.stage == "collect":
            with ThreadPoolExecutor(max_workers=args.workers or MAX_WORKERS) as pool:
                list(pool.map(lambda job: urban_gate1.run_trial(job[0], job[1]), jobs))
            return {"sealed": len(jobs)}
        require(args.reference.resolve() == release, "Use the registered reference release")
        records, manifests = measurements(out, jobs, scene, protocol)
        outcomes = []
        issue = protocol["issue_s"]
        for row, rec in zip(rows, records, strict=True):
            require(rec["history"] == row["id"] and rec["seed"] == row["streams"]["reference"][0], "Misaligned native reference")
            raw = rec["packet"]["observations"]
            adjusted = {**op, "feature_bounds": forecast_domain(op["feature_bounds"], forecasts[row["id"]])}
            noisy = summarize(rec["packet"], issue, noise=preset["pool_noise_fraction"], seed=row["streams"]["noise"][0])
            public = project_readings(noisy, minute, op, matrix, issue)
            pool = compatible_pool(public, issue, adjusted, size=preset["size"], seed=row["streams"]["pool"][0])
            covered = contains_state(public, issue, adjusted, pool, rec["state"])
            outcomes.append({"id": row["id"], "split": row["split"], "public_fingerprint": visible_fingerprint(raw, issue),
                             "issued_features_sha256": digest(public), "pool_members_sha256": digest(pool["worlds"]),
                             "members": len(pool["worlds"]), "reference_covered": covered,
                             "ready_for_certification": len(pool["worlds"]) == preset["size"] and covered})
        audit_unique(outcomes, ("public_fingerprint",))
        strata = {split: {"references": sum(r["split"] == split for r in rows),
                          "unique_prefixes": len({r["public_fingerprint"] for r in outcomes if r["split"] == split}),
                          "pool_ready": sum(r["ready_for_certification"] for r in outcomes if r["split"] == split)}
                  for split in QUOTAS}
        summary = {"item9_candidate_isolation_verified": True, "scope": "frozen_source_recipe_families",
                   "strata": strata, "final_selection_verified": False, "independent_certification_orders_per_history": 5}
        result = {**summary, "release_sha256": sha(release), "native_launches": manifests, "history_evidence": outcomes}
        path = out/"intake.json"
        if args.stage == "evaluate":
            freeze(path, result)
        require(result == read(path), "Reference intake audit changed")
        return {**summary, "report": str(path), "sha256": sha(path)}
