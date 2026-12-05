"""Read-only Gate 4 evidence inventory for one scene.

Count what the archived evidence can establish. In particular, a registered
target, a development compatibility pool and a point-truth score are three
different evidence scopes. This audit does not generate demand, schedule native
simulation, or infer unobserved full-pool labels.
"""
from collections import Counter, defaultdict
from pathlib import Path

from ..provenance import digest, read, sha
from .point_truth_quality import assess_point_quality
from .single_scene_bank import REGIMES, SPLITS, audit_partial_truth, require


QUOTAS = {
    "calibration": dict(zip(REGIMES, (1, 3, 3, 1, 2), strict=True)),
    "validation": dict(zip(REGIMES, (3, 6, 8, 3, 4), strict=True)),
}


def _within(root, relative):
    path = (root / relative).resolve()
    require(path.is_relative_to(root), "Evidence path leaves its registered archive")
    return path


def _hashed(path, expected):
    require(path.is_file() and sha(path) == expected, "An archived evidence receipt changed or is missing")


def audit_registration(archive):
    archive = Path(archive).resolve()
    release_path = archive / "release.json"
    release = read(release_path)
    require(release["status"] == "candidate_registration", "Unexpected legacy bank release status")
    for relative, checksum in release["files"].items():
        _hashed(_within(archive, relative), checksum)
    entries = {"calibration": "calibration/recipes.json", "validation": "evaluation_inputs/validation_recipes.json"}
    require(set(entries.values()) <= set(release["files"]), "Candidate recipes lack frozen checksums")
    counts, seen_ids, seen_seeds = {}, set(), set()
    for split in SPLITS:
        rows = read(archive / entries[split])["histories"]
        counts[split] = len(rows)
        require(dict(Counter(r["target_regime"] for r in rows)) == QUOTAS[split],
                "Legacy candidate target counts do not match their archived protocol")
        for row in rows:
            seeds = [row["history_seed"], *row["search_seeds"], *row["certification_seeds"], *row["evaluation_seeds"]]
            require(row["split"] == split and row["id"] not in seen_ids
                    and len(set(seeds)) == len(seeds) and not seen_seeds.intersection(seeds),
                    "Archived candidate identity or random-stream overlap")
            seen_ids.add(row["id"])
            seen_seeds.update(seeds)
    return {"status": "legacy_target_registration_only", "registered_counts": counts,
            "verified_frozen_files": len(release["files"]), "release_sha256": sha(release_path),
            "label_certificates": 0}


def _coverage(rows):
    require(isinstance(rows, list) and rows and all(isinstance(r, dict) for r in rows),
            "Missing development coverage cases")
    require(all(type(r["pool_size"]) is int and r["pool_size"] >= 0
                and type(r.get("native_state_inside_accepted_region")) is bool for r in rows),
            "Invalid development pool size or truth-containment flag")
    complete = [r for r in rows if r["pool_size"] == 96]
    covered = sum(r["native_state_inside_accepted_region"] for r in complete)
    return {"cases": len(rows), "distinct_histories": len({r["history"] for r in rows}),
            "complete_size_pools": len(complete), "complete_and_truth_covered": covered,
            "complete_but_truth_outside": len(complete) - covered,
            "incomplete_pools": len(rows) - len(complete),
            "quality_failed_cases": len(rows) - covered,
            "status_counts": dict(Counter(r["status"] for r in rows))}


def audit_development_projection(calibration, projection):
    calibration, projection = Path(calibration).resolve(), Path(projection).resolve()
    release_path = calibration / "release.json"
    original_path = calibration / "development_compatibility.json"
    projection_path = projection / "compatibility_projection.json"
    release, original, projected = read(release_path), read(original_path), read(projection_path)
    require(release["stage"] == "development_calibration" and release["formal_benchmark_allowed"] is False
            and projected["development_only"] is True and projected["formal_benchmark_allowed"] is False,
            "Development evidence cannot be promoted to native bank certification")
    require(projected["prefix_release_sha256"] == sha(release_path)
            and projected["original_evaluation_sha256"] == sha(original_path),
            "Development projection source changed")
    manifests = original["native_launches"]
    require(isinstance(manifests, dict) and bool(manifests), "Missing development prefix receipts")
    for relative, checksum in manifests.items():
        _hashed(_within(calibration, relative) / "gate1_launch.json", checksum)
    before, after = _coverage(original["audit"]), _coverage(projected["audit"])
    # Audit exact case identity without reporting scenario values or locations.
    def case_digest(row):
        return digest([row[k] for k in ("history", "seed", "stock", "noise", "dropout")])

    def case_digests(rows):
        return Counter(case_digest(row) for row in rows)
    old_cases, new_cases = case_digests(original["audit"]), case_digests(projected["audit"])
    require(old_cases == new_cases and all(n == 1 for n in old_cases.values()),
            "Development projection changed or duplicated the predeclared case population")
    old = {case_digest(row): row for row in original["audit"]}
    require(all(row["previous_pool_size"] == old[case_digest(row)]["pool_size"]
                and row["previous_lambda_star"] == old[case_digest(row)]["lambda_star"]
                for row in projected["audit"]), "Development projection changed its source coverage values")
    return {"status": "development_only", "verified_prefix_receipts": len(manifests),
            "original_coverage": before, "projected_coverage": after,
            "source_sha256": {"release": sha(release_path), "original_evaluation": sha(original_path),
                              "projection": sha(projection_path)}, "label_certificates": 0}


def audit_recorded_gates(archive):
    archive = Path(archive).resolve()
    launch, status = archive / "release.json", archive / "status.json"
    recorded = read(status)
    gates = recorded["gates"]
    require(all(str(i) in gates for i in range(6)), "Incomplete prior gate record")
    return {"scope": "previous_recorded_status_not_new_acceptance", "status_sha256": sha(status),
            "release_sha256": sha(launch), "gate_status": {str(i): gates[str(i)]["status"] for i in range(6)},
            "gates_0_to_3_recorded_passed": all(gates[str(i)]["pass_gate"] is True for i in range(4)),
            "formal_benchmark_allowed": recorded["formal_benchmark_allowed"]}


def point_truth_readiness(archive):
    """Reconcile existing score groups and initialization masks without new native work."""
    archive = Path(archive).resolve()
    point = audit_partial_truth(archive)
    release = read(archive / "release.json")
    summary = read(archive / "evaluation/heldout_truth_partial.json")
    actions = set(release["actions"])
    planned_histories = set(release["history_ids"])
    groups, by_history, scored = defaultdict(set), defaultdict(list), set()
    native = archive / "native"
    for path in native.rglob("gate1_launch.json"):
        parts = path.relative_to(native).parts
        require(len(parts) == 4 and parts[0] in planned_histories and parts[2] in actions,
                "Unexpected sealed branch identity")
        groups[parts[0], int(parts[1])].add(parts[2])
    require(sum(len(arms) for arms in groups.values()) == point["native_seal_files"],
            "Paired seal count does not reconcile")
    complete = {key for key, arms in groups.items() if arms == actions}
    for relative, checksum in summary["reference_manifest"].items():
        path = _within(archive, relative)
        _hashed(path, checksum)
        row = read(path)
        key = row["history"], row["seed"]
        require(key in complete and key not in scored, "Score group is not a complete sealed pair")
        scored.add(key)
        by_history[row["history"]].append(row)
    quality_counts = Counter()
    admissible = 0
    complete_histories = [rows for rows in by_history.values() if len(rows) == release["replicates"]]
    require(len(complete_histories) == point["complete_five_order_histories"], "Quality recheck history count changed")
    for rows in complete_histories:
        quality = assess_point_quality(rows, release["actions"])
        admissible += quality["point_truth_admissible"]
        quality_counts.update(quality["reasons"])
    require(quality_counts["initialization_unplaced"] == point["initialization_flagged_histories"],
            "Initialization count differs from archived receipt audit")
    expected_groups = point["planned_native_branches"] // len(actions)
    require(len(groups) <= expected_groups, "Too many groups in archived truth")
    return {**point, "pair_readiness": {"planned_groups": expected_groups, "fully_sealed_groups": len(complete),
                                       "scored_groups": len(scored), "unscored_ready_groups": len(complete - scored),
                                       "partially_sealed_groups": len(groups) - len(complete),
                                       "no_seal_groups": expected_groups - len(groups)},
            "quality_recheck": {"complete_histories": len(complete_histories), "admissible_point_histories": admissible,
                                "rejected_point_histories": len(complete_histories) - admissible,
                                "rejection_reasons": dict(quality_counts), "full_pool_labels_established": 0}}


def audit_reference_intake(archive, native_roots, expected_source):
    """Bind candidate split evidence and check whether archived jobs used its certification orders."""
    contract = read(archive/"release.json")
    intake = read(archive/"intake.json")
    require(contract["source"]["candidate_release"] == expected_source
            and intake["release_sha256"] == sha(archive/"release.json")
            and intake["item9_candidate_isolation_verified"] is True, "Unbound reference intake")
    enrolled = {r["id"]: r for r in contract["reference_histories"]}
    rows = {r["id"]: r for r in intake["history_evidence"]}
    require(len(rows) == len(intake["history_evidence"]) == len(enrolled) == len(contract["reference_histories"])
            and set(rows) == set(enrolled), "Missing or duplicate reference history")
    expected_paths = {f"native/{r['split']}/{r['id']}" for r in enrolled.values()}
    require(expected_paths == set(intake["native_launches"]), "Unenrolled or missing public prefix receipt")
    for key in enrolled:
        row = enrolled[key]
        require(row["split"] == rows[key]["split"] and len(set(row["streams"]["certification"])) == 5,
                "Changed split or label stream")
        path = f"native/{row['split']}/{key}"
        branch = _within(archive, path)
        _hashed(branch/"gate1_launch.json", intake["native_launches"][path])
        launch = read(branch/"gate1_launch.json")
        _hashed(branch/"gate1_job.json", launch["gate1_job.json"])
        _hashed(branch/"gate1_files.json", launch["gate1_files.json"])
        _hashed(branch/"observations.json", read(branch/"gate1_files.json")["observations.json"])
        require(digest(read(branch/"gate1_job.json")) == row["job_sha256"], "Unbound reference job")
    pairs = {(key, seed) for key, r in enrolled.items() for seed in r["streams"]["certification"]}
    inspected, matching = {}, Counter()
    seen = set()
    for root in native_roots:
        require(root.is_dir(), "Missing registered native evidence directory")
        count = 0
        for path in sorted(root.rglob("gate1_launch.json")):
            require(path not in seen, "Overlapping native receipt roots")
            seen.add(path)
            job_path = path.with_name("gate1_job.json")
            _hashed(job_path, read(path)["gate1_job.json"])
            job = read(job_path)
            count += 1
            if (job["history_id"], job["seed"]) in pairs and job["duration_frames"] > job["issue_frame"]:
                matching[job["history_id"]] += 1
        inspected[root.name] = count
    return {"release_sha256": sha(archive/"release.json"), "intake_sha256": sha(archive/"intake.json"),
            "candidate_isolation_verified": True, "scope": intake["scope"], "strata": intake["strata"],
            "final_selection_verified": intake["final_selection_verified"],
            "inspected_native_receipts": inspected, "matching_postissue_certification_branches": sum(matching.values()),
            "histories_with_matching_branches": len(matching),
            "certification_status": "needs_panel_verification" if matching else "no_matching_native_label_orders"}


def report(root, preset):
    root = Path(root).resolve()
    bank = audit_registration(_within(root, preset["candidate_archive"]))
    previous = audit_recorded_gates(_within(root, preset["acceptance_archive"]))
    development = audit_development_projection(_within(root, preset["development_prefix_archive"]),
                                               _within(root, preset["development_projection_archive"]))
    point = point_truth_readiness(_within(root, preset["point_truth_archive"]))
    extra = {}
    qualification = "not_established_by_legacy_registration"
    if "reference_intake" in preset:
        archive = _within(root, preset["reference_intake"])
        _hashed(archive/"intake.json", preset["intake_sha256"])
        search = [_within(root, path) for path in preset["native_evidence_roots"]]
        extra["items_9_and_10"] = audit_reference_intake(archive, search, bank["release_sha256"])
        qualification = "candidate_isolation_verified_final_selection_pending"
    # No whole-pool certification report is among these registered sources.
    # Partial point-truth is an explicit *diagnostic* source, never a label source.
    certified_counts = {split: {label: 0 for label in REGIMES} for split in SPLITS}
    return {
        **extra, "scene": preset["scene"], "scope": "single_scene_read_only_evidence_inventory",
        "previous_gates": previous, "registration": bank, "development_observation": development,
        "point_truth_diagnostic": point,
        "post_run_intake": {
            "verified_finished_score_groups": point["verified_score_groups"],
            "unscored_ready_groups": point["pair_readiness"]["unscored_ready_groups"],
            "point_truth_quality_audit": "available_for_sealed_groups",
            "whole_pool_labeling": "not_ready_without_independent_full_pool_evidence",
            "intake_mode": "read_only_snapshot_after_result_seal",
            "uses_final_truth_for_candidate_selection": False,
        },
        "gate4": {
            "status": "blocked_no_qualified_full_pool_certificate",
            "pass_gate": False,
            "qualified_native_counts": certified_counts,
            "quota_deficits": QUOTAS,
            "requirements": {
                "actual_reference_history_and_split_qualification": qualification,
                "calibrated_observation_operator": "development_coverage_incomplete",
                "complete_native_compatibility_and_oracle_panels": "not_present_in_registered_sources",
                "independent_stable_labels_and_specialized_coverage": "not_established",
                "final_independent_truth": "interrupted_prior_version_diagnostic_only",
            },
        },
        "final_scoring_must_not_drive_enrollment": True,
        "native_branches_launched": 0, "demand_changes": 0, "formal_benchmark_allowed": False,
    }
