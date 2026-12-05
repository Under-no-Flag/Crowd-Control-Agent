from pathlib import Path

import pytest

from crowd_control_agent.cli import main
from crowd_control_agent.evaluation import single_scene_bank as bank
from crowd_control_agent.provenance import read, sha, write


ROOT = Path(__file__).resolve().parents[1]
PRESET = "paper_b_single_scene_bank_pilot"
INDEX = ROOT / f"config/experiments/heldout/{PRESET}_index.json"
EVIDENCE = ROOT / f"config/experiments/heldout/{PRESET}_evidence.json"
PROTOCOL = ROOT / f"config/experiments/protocols/{PRESET}.json"


def design():
    return read(PROTOCOL), read(INDEX)


def test_enrollment_is_outcome_blind_and_roles_disjoint():
    protocol, reference = design()
    registry = bank.build_registry(protocol, reference)
    assert registry == bank.build_registry(protocol, reference)
    assert len(registry["records"]) == 10
    assert all("target_regime" not in row for row in registry["records"])
    seeds = [s for r in registry["records"] for stream in r["streams"].values() for s in stream]
    assert len(seeds) == len(set(seeds)) == 10 * sum(bank.STREAMS.values())
    assert not registry["formal_benchmark_allowed"]


@pytest.mark.parametrize("defect,match", [
    ("outcome_label", "cannot include outcome labels"),
    ("duplicate_prefix", "Duplicate or invalid prefix_ref"),
    ("family_overlap", "family crosses"),
    ("unreviewed", "Unreviewed reference"),
    ("stratum_deficit", "Insufficient reviewed reference records"),
    ("changed_oracle", "preflight supports only"),
])
def test_registry_rejects_invalid_protocol_or_source(defect, match):
    protocol, reference = design()
    rows = reference["records"]
    if defect == "outcome_label":
        rows[0]["target_regime"] = "I"
    elif defect == "duplicate_prefix":
        rows[2]["prefix_ref"] = rows[0]["prefix_ref"]
    elif defect == "family_overlap":
        rows[2]["family"] = rows[0]["family"]
    elif defect == "unreviewed":
        rows[0]["reviewed"] = False
    elif defect == "stratum_deficit":
        protocol["candidate_budget"]["validation"]["source_a"] += 1
    else:
        protocol["oracle_contract"]["world_count"] = 95
    with pytest.raises(ValueError, match=match):
        bank.build_registry(protocol, reference)


def test_abstract_pilot_classifies_before_selecting_and_preserves_rejections():
    registry = bank.build_registry(*design())
    result = bank.preflight(registry, read(EVIDENCE))
    assert result["pilot_quotas_met"]
    assert result["status_counts"] == {"certified_fixture": 7, "rejected": 3}
    assert result["certified_counts"]["validation"] == {r: 1 for r in bank.REGIMES}
    assert result["rejection_counts"] == {"quality_gate_failed": 1, "incomplete_or_invalid_oracle": 1,
                                         "unclassified_or_unstable": 1}
    assert not result["final_evaluation_used"]
    assert not result["formal_benchmark_allowed"]
    assert result["native_branches_launched"] == 0


def test_missing_certification_does_not_fill_quota_with_other_labels():
    registry = bank.build_registry(*design())
    evidence = read(EVIDENCE)
    evidence["rows"] = [row for row in evidence["rows"] if row["id"] != "f07"]
    result = bank.preflight(registry, evidence)
    assert not result["pilot_quotas_met"]
    assert result["quota_deficits"]["validation"]["IV"] == 1
    assert result["rejection_counts"]["missing_label_evidence"] == 1
    assert result["selected"]["validation"]["IV"] == []
    evidence["rows"][0]["final_evaluation"] = {}
    with pytest.raises(ValueError, match="must not contain final-evaluation"):
        bank.preflight(registry, evidence)


def test_cli_seals_and_verifies_offline_preflight(tmp_path, capsys):
    args = ["--workspace", str(ROOT), "--preset", PRESET, "--out", str(tmp_path)]
    folder = tmp_path / PRESET
    main(["plan", *args])
    assert not folder.exists()
    main(["register", *args])
    main(["evaluate", *args, "--reference", str(EVIDENCE)])
    main(["verify", *args, "--reference", str(EVIDENCE)])
    assert read(folder / "preflight.json")["pilot_quotas_met"]
    assert '"verified": true' in capsys.readouterr().out
    write(folder / "label_evidence.json", {"changed": True})
    with pytest.raises(SystemExit, match="2"):
        main(["verify", *args, "--reference", str(EVIDENCE)])
    assert "Changed or missing frozen bank input" in capsys.readouterr().err


def test_partial_point_truth_cannot_certify_pool_and_checks_receipts(tmp_path):
    archive = tmp_path / "partial"
    actions = list(bank.ACTIONS)
    release = archive / "release.json"
    write(release, {"replicates": 5, "actions": actions})
    manifest = {}
    prefixes = {}
    for seed in range(1, 6):
        native_sources = {}
        for arm in actions:
            folder = archive / "native" / "h" / str(seed) / arm
            write(folder / "gate1_launch.json", {"fixture": True})
            write(folder / "gate1_files.json", {"fixture": True})
            native_sources[arm] = {"launch": sha(folder / "gate1_launch.json"),
                                   "products": sha(folder / "gate1_files.json")}
        prefixes[str(seed)] = f"prefix-{seed}"
        path = archive / "evaluation" / "orders" / "h" / f"{seed}.json"
        write(path, {"history": "h", "seed": seed, "paired_preissue": True,
                     "actions": {arm: {"initial_residents_unplaced_at_issue": seed == 2} for arm in actions},
                     "roster_sha256": "roster", "public_prefix_sha256": prefixes[str(seed)],
                     "native_sources": native_sources})
        manifest[path.relative_to(archive).as_posix()] = sha(path)
    score = {"planned_native_branches": 60, "scored_native_branches": 30, "scored_histories": 1,
             "planned_histories": 2, "failed_seed_groups": {}, "formal_benchmark_allowed": False}
    write(archive / "run_progress.json", {"planned_native_branches": 60, "sealed_native_branches": 30})
    write(archive / "evaluation/score_progress.json", score)
    write(archive / "evaluation/heldout_truth_partial.json", {
        **score, "release_sha256": sha(release), "reference_manifest": manifest,
        "tasks": {"h": {"history": "h", "seeds": list(range(1, 6)), "roster_sha256": "roster",
                        "per_seed_public_prefixes": prefixes, "unplaced_initial_residents": True,
                        "unknown_actions": []}},
        "unknown_safety_histories": 0, "unplaced_initial_stock_histories": 1})
    report = bank.audit_partial_truth(archive)
    assert report["initialization_flagged_histories"] == 1
    assert report["verified_scored_native_receipt_pairs"] == 30
    assert report["qualified_for_single_scene_bank"] == 0
    write(archive / "native/h/1/a0/gate1_files.json", {"changed": True})
    with pytest.raises(ValueError, match="receipt or product manifest changed"):
        bank.audit_partial_truth(archive)
