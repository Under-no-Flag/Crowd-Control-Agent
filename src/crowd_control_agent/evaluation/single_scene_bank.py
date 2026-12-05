"""Evidence-only preflight for a single-scene bank.

This module does not construct journeys, change demand, or launch an engine.
The score fixtures are dimensionless, non-spatial software test data. An
interrupted native point-truth archive can be audited, but cannot supply an
oracle label for a whole compatibility pool.
"""
from collections import Counter, defaultdict
from pathlib import Path

from ..provenance import digest, read, sha
from .urban_oracle import classify_history


REGIMES = ("0", "I", "II", "III", "IV")
SPLITS = ("calibration", "validation")
SCOPE = "abstract_no_geometry"
ACTIONS = tuple(f"a{i}" for i in range(6))
STREAMS = {"search": 8, "label_certification": 5, "final_evaluation": 5}
QUALITY = ("initialization_complete", "accounting_valid", "prefix_compatible", "paired_inputs")
ORACLE_CONTRACT = {"world_count": 96, "action_count": 6, "require_stable_orders": True}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fields(row, keys, message):
    require(isinstance(row, dict) and set(row) == set(keys), message)


def nonnegative(value):
    return type(value) is int and value >= 0


def build_registry(protocol, reference):
    """Enroll intact, pre-reviewed reference records without seeing outcomes.

    The preflight index holds opaque *fixture* fingerprints, not native
    arrivals or spatial inputs. Keep the split and source record intact.
    """
    fields(protocol, ("schema", "scene", "scope", "traffic_rule", "draw_namespace",
                      "candidate_budget", "quotas", "random_streams", "oracle_contract", "stop_rule"),
           "Invalid single-scene protocol fields")
    require(protocol["schema"] == 1 and protocol["scope"] == SCOPE
            and isinstance(protocol["scene"], str) and protocol["scene"]
            and isinstance(protocol["draw_namespace"], str) and protocol["draw_namespace"]
            and protocol["traffic_rule"] == "immutable_reviewed_whole_history"
            and protocol["random_streams"] == STREAMS and protocol["oracle_contract"] == ORACLE_CONTRACT
            and protocol["stop_rule"] == "fixed_candidate_budget_no_reroll",
            "This preflight supports only non-spatial reference fixtures")
    fields(protocol["candidate_budget"], SPLITS, "Candidate budgets must be split-specific")
    fields(protocol["quotas"], SPLITS, "Quotas must be split-specific")
    for split in SPLITS:
        budget = protocol["candidate_budget"][split]
        quota = protocol["quotas"][split]
        fields(quota, REGIMES, "Invalid regime quotas")
        require(isinstance(budget, dict) and budget
                and all(isinstance(k, str) and k and nonnegative(n) and n > 0 for k, n in budget.items())
                and all(nonnegative(n) for n in quota.values())
                and 0 < sum(quota.values()) <= sum(budget.values()), f"Invalid budget or quotas for {split}")

    fields(reference, ("schema", "scene", "scope", "records"), "Invalid reference index fields")
    require(reference["schema"] == 1 and reference["scope"] == SCOPE
            and reference["scene"] == protocol["scene"] and isinstance(reference["records"], list),
            "Reference scope or scene changed")
    by_stratum = defaultdict(list)
    unique = {k: set() for k in ("id", "history_ref", "roster_ref", "prefix_ref")}
    families = {}
    for row in reference["records"]:
        fields(row, ("id", "split", "source_stratum", "family", "history_ref", "roster_ref", "prefix_ref", "reviewed"),
               "Reference records cannot include outcome labels or generated demand")
        require(row["reviewed"] is True and row["split"] in SPLITS
                and isinstance(row["family"], str) and row["family"]
                and isinstance(row["source_stratum"], str)
                and row["source_stratum"] in protocol["candidate_budget"][row["split"]],
                "Unreviewed reference or invalid split/source stratum")
        for key, seen in unique.items():
            value = row[key]
            require(isinstance(value, str) and value and value not in seen, f"Duplicate or invalid {key}")
            seen.add(value)
        require(families.setdefault(row["family"], row["split"]) == row["split"],
                "Reference family crosses calibration and validation")
        by_stratum[row["split"], row["source_stratum"]].append(row)

    records = []
    used_seeds = set()
    for split in SPLITS:
        for stratum, budget in sorted(protocol["candidate_budget"][split].items()):
            candidates = sorted(by_stratum[split, stratum], key=lambda row: digest({
                "namespace": protocol["draw_namespace"], "record": row["id"], "role": "enrollment"}))
            require(len(candidates) >= budget, f"Insufficient reviewed reference records for {split}/{stratum}")
            for row in candidates[:budget]:
                streams = {
                    role: [int(digest({"namespace": protocol["draw_namespace"], "record": row["id"],
                                       "role": role, "index": i})[:15], 16) for i in range(count)]
                    for role, count in STREAMS.items()
                }
                generated = [seed for stream in streams.values() for seed in stream]
                require(len(set(generated)) == len(generated) and not used_seeds.intersection(generated),
                        "Random stream overlap")
                used_seeds.update(generated)
                records.append({"id": row["id"], "split": split, "source_stratum": stratum,
                                "source_record_digest": digest(row), "streams": streams})
    return {"schema": 1, "scene": protocol["scene"], "scope": SCOPE,
            "protocol_digest": digest(protocol), "reference_digest": digest(reference),
            "records": records, "quotas": protocol["quotas"],
            "status": "candidate_registration", "formal_benchmark_allowed": False}


def _score_cell(values):
    require(isinstance(values, list) and len(values) == 3
            and type(values[0]) in (int, float) and type(values[1]) in (int, float)
            and type(values[2]) is bool, "Invalid abstract score cell")
    return {"margin": values[0], "J": values[1], "effective": values[2]}


def _abstract_oracle(row, seeds):
    """Expand dimensionless score blocks; never interpret them as crowd inputs."""
    require(isinstance(row["blocks"], list), "Missing abstract panel")
    panel = {}
    for block in row["blocks"]:
        fields(block, ("count", "scores"), "Invalid abstract score block")
        count = block["count"]
        require(type(count) is int and 0 < count <= 96 and len(panel) + count <= 96
                and isinstance(block["scores"], list) and len(block["scores"]) == len(ACTIONS),
                "Invalid abstract panel dimensions")
        cells = [_score_cell(v) for v in block["scores"]]
        for w in range(len(panel), len(panel) + count):
            panel[w] = {arm: {seed: dict(cell) for seed in seeds}
                        for arm, cell in zip(ACTIONS, cells, strict=True)}
    require(len(panel) == 96, "Incomplete oracle panel")
    require(isinstance(row["order_changes"], list), "Invalid abstract order changes")
    changed = set()
    for change in row["order_changes"]:
        fields(change, ("world", "arm", "order", "scores"), "Invalid abstract order change")
        w, arm, order = change["world"], change["arm"], change["order"]
        require(type(w) is int and w in panel and arm in ACTIONS and type(order) is int
                and 0 <= order < len(seeds) and (w, arm, order) not in changed,
                "Invalid or duplicate abstract coordinate")
        changed.add((w, arm, order))
        panel[w][arm][seeds[order]] = _score_cell(change["scores"])
    require(type(row["centre"]) is int and isinstance(row["verification"], dict)
            and all(isinstance(v, list) and all(type(w) is int for w in v)
                    for v in row["verification"].values()), "Invalid abstract verification")
    return classify_history(panel, ACTIONS, {arm: 1 for arm in ACTIONS}, row["centre"], row["verification"], seeds)


def preflight(registry, evidence):
    """Use independent label fixtures and quality gates, not target labels.

    Final-evaluation data is deliberately not an input to this stage.
    """
    fields(evidence, ("schema", "scope", "reference_digest", "rows"), "Invalid label evidence fields")
    require(registry["scope"] == evidence["scope"] == SCOPE and evidence["schema"] == 1
            and evidence["reference_digest"] == registry["reference_digest"]
            and isinstance(evidence["rows"], list), "Label evidence has the wrong reference or scope")
    enrolled = {r["id"]: r for r in registry["records"]}
    seen = {}
    for row in evidence["rows"]:
        fields(row, ("id", "source_record_digest", "quality", "blocks", "centre", "verification", "order_changes"),
               "Label evidence must not contain final-evaluation outcomes")
        candidate = enrolled.get(row["id"])
        require(candidate is not None and row["id"] not in seen
                and candidate["source_record_digest"] == row["source_record_digest"],
                "Unregistered, changed or duplicated label evidence")
        seen[row["id"]] = row

    qualified = defaultdict(list)
    results = []
    for candidate in registry["records"]:
        key = candidate["id"]
        result = {"id": key, "split": candidate["split"], "regime": None, "status": "rejected"}
        row = seen.get(key)
        if row is None:
            result["reason"] = "missing_label_evidence"
        elif not isinstance(row["quality"], dict) or set(row["quality"]) != set(QUALITY) \
                or any(row["quality"][k] is not True for k in QUALITY):
            result["reason"] = "quality_gate_failed"
            result["failed_quality"] = [k for k in QUALITY if not isinstance(row["quality"], dict)
                                        or row["quality"].get(k) is not True]
        else:
            try:
                label = _abstract_oracle(row, candidate["streams"]["label_certification"])
            except (ValueError, TypeError, KeyError) as exc:
                result["reason"] = "incomplete_or_invalid_oracle"
                result["detail"] = str(exc)
            else:
                if not label["regime_stable"]:
                    result["reason"] = "unclassified_or_unstable"
                else:
                    result.update(status="certified_fixture", regime=label["regime"])
                    qualified[candidate["split"], label["regime"]].append(key)
        results.append(result)

    selected = {split: {} for split in SPLITS}
    deficits = {split: {} for split in SPLITS}
    for split in SPLITS:
        for label in REGIMES:
            quota = registry["quotas"][split][label]
            ordered = sorted(qualified[split, label], key=lambda key: digest({
                "registry": digest(registry), "split": split, "label": label, "candidate": key}))
            selected[split][label] = ordered[:quota]
            deficits[split][label] = max(0, quota - len(ordered))
    return {"scope": SCOPE, "candidate_count": len(results), "candidate_results": results,
            "status_counts": dict(Counter(r["status"] for r in results)),
            "rejection_counts": dict(Counter(r["reason"] for r in results if "reason" in r)),
            "certified_counts": {split: {label: len(qualified[split, label]) for label in REGIMES}
                                 for split in SPLITS},
            "selected": selected, "quota_deficits": deficits,
            "pilot_quotas_met": not any(n for split in deficits.values() for n in split.values()),
            "final_evaluation_used": False, "native_branches_launched": 0,
            "formal_benchmark_allowed": False}


def audit_partial_truth(archive):
    """Read-only audit of an interrupted point-truth report and its score seals."""
    archive = Path(archive).resolve()
    release_path = archive / "release.json"
    run_path = archive / "run_progress.json"
    score_path = archive / "evaluation/score_progress.json"
    report_path = archive / "evaluation/heldout_truth_partial.json"
    run, score, report = read(run_path), read(score_path), read(report_path)
    release = read(release_path)
    require(report["release_sha256"] == sha(release_path) and release["replicates"] == 5,
            "Changed partial-truth release or replica contract")
    require(all(report[k] == score[k] for k in ("planned_native_branches", "scored_native_branches",
                                               "scored_histories", "planned_histories", "failed_seed_groups")),
            "Partial truth report does not match score progress")
    require(report["formal_benchmark_allowed"] is False
            and score["planned_native_branches"] == run["planned_native_branches"],
            "Unexpected truth archive status")
    seen = defaultdict(set)
    prefix_by_history = defaultdict(dict)
    rosters = defaultdict(set)
    unplaced_from_groups = defaultdict(bool)
    native_seals_checked = 0
    prefix = (archive / "evaluation/orders").resolve()
    for relative, checksum in report["reference_manifest"].items():
        path = (archive / relative).resolve()
        require(path.is_relative_to(prefix) and path.is_file() and sha(path) == checksum,
                "A score seal is missing or changed")
        group = read(path)
        key, seed = group["history"], group["seed"]
        require(group["paired_preissue"] is True and len(release["actions"]) == 6
                and set(group["actions"]) == set(release["actions"]) == set(group["native_sources"])
                and seed not in seen[key], "Invalid paired score group")
        require(path == (prefix / key / f"{seed}.json").resolve(), "Unexpected score group identity")
        seen[key].add(seed)
        prefix_by_history[key][str(seed)] = group["public_prefix_sha256"]
        rosters[key].add(group["roster_sha256"])
        unplaced_from_groups[key] |= any(bool(row["initial_residents_unplaced_at_issue"])
                                        for row in group["actions"].values())
        for arm, hashes in group["native_sources"].items():
            folder = (archive / "native" / key / str(seed) / arm).resolve()
            require(folder.is_relative_to(archive / "native")
                    and all((folder / filename).is_file() and sha(folder / filename) == hashes[role]
                            for role, filename in (("launch", "gate1_launch.json"), ("products", "gate1_files.json"))),
                    "Native receipt or product manifest changed after scoring")
            native_seals_checked += 1
    tasks = report["tasks"]
    require(len(tasks) == score["scored_histories"]
            and all(set(t["seeds"]) == seen[k] and len(seen[k]) == 5 for k, t in tasks.items())
            and len(report["reference_manifest"]) * 6 == score["scored_native_branches"],
            "Incomplete score manifest or complete history mismatch")
    require(set(tasks) == {key for key, seeds in seen.items() if len(seeds) == 5}
            and all(len(seeds) <= 5 for seeds in seen.values()), "Incorrect complete-task manifest")
    require(all(task["history"] == key and rosters[key] == {task["roster_sha256"]}
                and prefix_by_history[key] == task["per_seed_public_prefixes"]
                and task["unplaced_initial_residents"] is unplaced_from_groups[key]
                for key, task in tasks.items()), "Task quality or paired-prefix summary changed")
    unplaced = sum(bool(task["unplaced_initial_residents"]) for task in tasks.values())
    unknown = sum(bool(task["unknown_actions"]) for task in tasks.values())
    require(unplaced == report["unplaced_initial_stock_histories"]
            and unknown == report["unknown_safety_histories"], "Changed summary quality counts")
    seals = sum(p.is_file() for p in archive.rglob("gate1_launch.json"))
    require(score["scored_native_branches"] <= run["sealed_native_branches"] <= seals
            <= run["planned_native_branches"], "Native seal counts do not reconcile")
    return {"scope": "archived_point_truth_diagnostic", "archive": str(archive),
            "planned_native_branches": run["planned_native_branches"], "native_seal_files": seals,
            "reported_sealed_native_branches": run["sealed_native_branches"],
            "scored_native_branches": score["scored_native_branches"],
            "verified_score_groups": len(report["reference_manifest"]),
            "verified_scored_native_receipt_pairs": native_seals_checked,
            "complete_five_order_histories": len(tasks), "planned_histories": score["planned_histories"],
            "initialization_flagged_histories": unplaced, "unknown_safety_histories": unknown,
            "complete_pool_oracle_certificates": 0, "qualified_for_single_scene_bank": 0,
            "reason": "point_truth_is_not_pool_label_evidence",
            "source_sha256": {p.relative_to(archive).as_posix(): sha(p)
                              for p in (release_path, run_path, score_path, report_path)},
            "native_branches_launched": 0, "formal_benchmark_allowed": False}
