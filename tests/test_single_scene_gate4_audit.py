from pathlib import Path

import pytest

from crowd_control_agent.cli import main
from crowd_control_agent.evaluation import single_scene_gate4_audit as audit
from crowd_control_agent.experiments import single_scene_gate4_audit as entry
from crowd_control_agent.provenance import read, sha, write


def test_legacy_registration_does_not_supply_certified_counts(tmp_path):
    files = {}
    number = 0
    for split, destination in (("calibration", "calibration/recipes.json"),
                               ("validation", "evaluation_inputs/validation_recipes.json")):
        rows = []
        for label, n in audit.QUOTAS[split].items():
            for _ in range(n):
                number += 1
                base = 100 * number
                rows.append({"id": f"fixture-{number}", "split": split, "target_regime": label,
                             "history_seed": base, "search_seeds": [base + 1],
                             "certification_seeds": [base + 2], "evaluation_seeds": [base + 3]})
        write(tmp_path / destination, {"histories": rows})
        files[destination] = sha(tmp_path / destination)
    write(tmp_path / "release.json", {"status": "candidate_registration", "files": files})
    result = audit.audit_registration(tmp_path)
    assert result["registered_counts"] == {"calibration": 10, "validation": 24}
    assert result["label_certificates"] == 0
    write(tmp_path / "calibration/recipes.json", {"histories": []})
    with pytest.raises(ValueError, match="receipt changed or is missing"):
        audit.audit_registration(tmp_path)


def development_fixture(tmp_path):
    cal, proj = tmp_path / "calibration", tmp_path / "projection"
    write(cal / "release.json", {"stage": "development_calibration", "formal_benchmark_allowed": False})
    write(cal / "prefix/gate1_launch.json", {"fixture": True})
    # Pure abstract evidence metadata; these numbers are not pedestrian inputs.
    case = {"history": "fixture", "seed": 1, "stock": 0, "noise": 0, "dropout": None,
            "pool_size": 0, "lambda_star": 1, "status": "severe_mismatch",
            "native_state_inside_accepted_region": False}
    write(cal / "development_compatibility.json", {"audit": [case],
          "native_launches": {"prefix": sha(cal / "prefix/gate1_launch.json")}})
    projected = {**case, "pool_size": 96, "status": "nominal", "previous_pool_size": 0,
                 "previous_lambda_star": 1}
    write(proj / "compatibility_projection.json", {
        "development_only": True, "formal_benchmark_allowed": False,
        "prefix_release_sha256": sha(cal / "release.json"),
        "original_evaluation_sha256": sha(cal / "development_compatibility.json"), "audit": [projected]})
    return cal, proj


def test_projection_checks_exact_case_population_and_does_not_promote(tmp_path):
    cal, proj = development_fixture(tmp_path)
    result = audit.audit_development_projection(cal, proj)
    assert result["original_coverage"]["complete_size_pools"] == 0
    assert result["projected_coverage"]["complete_size_pools"] == 1
    assert result["projected_coverage"]["complete_and_truth_covered"] == 0
    assert result["projected_coverage"]["complete_but_truth_outside"] == 1
    assert result["projected_coverage"]["quality_failed_cases"] == 1
    assert result["status"] == "development_only" and result["label_certificates"] == 0
    p = proj / "compatibility_projection.json"
    d = read(p)
    d["audit"][0]["seed"] = 2
    write(p, d)
    with pytest.raises(ValueError, match="predeclared case population"):
        audit.audit_development_projection(cal, proj)


def test_projection_rejects_changed_receipt(tmp_path):
    cal, proj = development_fixture(tmp_path)
    write(cal / "prefix/gate1_launch.json", {"changed": True})
    with pytest.raises(ValueError, match="receipt changed or is missing"):
        audit.audit_development_projection(cal, proj)


def test_successful_point_evidence_cannot_fill_oracle_quotas(tmp_path, monkeypatch):
    monkeypatch.setattr(audit, "audit_registration", lambda _: {"registered_counts": {"calibration": 10, "validation": 24}})
    monkeypatch.setattr(audit, "audit_recorded_gates", lambda _: {"gates_0_to_3_recorded_passed": True})
    monkeypatch.setattr(audit, "audit_development_projection", lambda *args: {"status": "development_only"})
    monkeypatch.setattr(audit, "point_truth_readiness", lambda _: {"verified_score_groups": 120,
                       "complete_five_order_histories": 24, "pair_readiness": {"unscored_ready_groups": 0}})
    preset = {"scene": "fixture", **{key: "source" for key in ("candidate_archive", "acceptance_archive",
              "development_prefix_archive", "development_projection_archive", "point_truth_archive")}}
    result = audit.report(tmp_path, preset)
    assert not result["gate4"]["pass_gate"] and not result["formal_benchmark_allowed"]
    assert result["gate4"]["quota_deficits"] == audit.QUOTAS
    assert result["post_run_intake"]["whole_pool_labeling"] == "not_ready_without_independent_full_pool_evidence"
    assert result["native_branches_launched"] == result["demand_changes"] == 0


def test_point_truth_recheck_distinguishes_ready_partial_and_invalid_history(tmp_path, monkeypatch):
    arms = [f"a{i}" for i in range(6)]
    write(tmp_path / "release.json", {"actions": arms, "history_ids": ["h1", "h2"], "replicates": 5})
    manifest = {}
    for order in range(5):
        group = {"history": "h1", "seed": order, "roster_sha256": "fixture-roster", "paired_preissue": True,
                 "actions": {arm: {"safety": {"complete": True, "worst": None}, "J_person_s": 1,
                                  "physical_effect": False, "space_safe": True,
                                  "initial_residents_unplaced_at_issue": (1 if order == 0 else 0)} for arm in arms}}
        for arm in arms:
            write(tmp_path / "native" / "h1" / str(order) / arm / "gate1_launch.json", {"fixture": True})
        relative = f"evaluation/orders/h1/{order}.json"
        write(tmp_path / relative, group)
        manifest[relative] = sha(tmp_path / relative)
    for arm in arms:
        write(tmp_path / "native" / "h2" / "0" / arm / "gate1_launch.json", {"fixture": True})
    write(tmp_path / "native/h2/1/a0/gate1_launch.json", {"fixture": True})
    write(tmp_path / "evaluation/heldout_truth_partial.json", {"reference_manifest": manifest})
    monkeypatch.setattr(audit, "audit_partial_truth", lambda _: {"native_seal_files": 37,
                        "complete_five_order_histories": 1, "initialization_flagged_histories": 1,
                        "planned_native_branches": 60})
    result = audit.point_truth_readiness(tmp_path)
    assert result["pair_readiness"] == {"planned_groups": 10, "fully_sealed_groups": 6, "scored_groups": 5,
                                         "unscored_ready_groups": 1, "partially_sealed_groups": 1,
                                         "no_seal_groups": 3}
    assert result["quality_recheck"]["admissible_point_histories"] == 0
    assert result["quality_recheck"]["rejection_reasons"] == {"initialization_unplaced": 1}
    assert result["quality_recheck"]["full_pool_labels_established"] == 0


def test_cli_snapshots_are_versioned_without_overwriting_evidence(tmp_path, capsys, monkeypatch):
    workspace = tmp_path / "repo"
    preset = {"id": "fixture", "benchmark": "paper_b_single_scene_gate4_audit", "scene": "fixture",
              **{key: "source" for key in ("candidate_archive", "acceptance_archive", "development_prefix_archive",
                                          "development_projection_archive", "point_truth_archive")}}
    write(workspace / "config/experiments/presets/fixture.json", preset)
    state = {"count": 1}
    monkeypatch.setattr(entry, "report", lambda *args: dict(state))
    output = tmp_path / "out"
    args = ["--workspace", str(workspace), "--preset", "fixture", "--out", str(output)]
    main(["diagnose", *args])
    folder = output / "fixture"
    old = folder / read(folder / "current_status.json")["snapshot"]
    main(["verify", *args, "--reference", str(old)])
    assert '"verified": true' in capsys.readouterr().out
    state["count"] = 2
    main(["diagnose", *args])
    new = folder / read(folder / "current_status.json")["snapshot"]
    assert new != old and old.is_file() and read(old)["count"] == 1
    with pytest.raises(SystemExit, match="2"):
        main(["verify", *args, "--reference", str(old)])
