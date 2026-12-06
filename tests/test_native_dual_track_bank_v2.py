"""Native bank tests: all native calls are mocked, no real simulator is launched."""
import json
from threading import Lock

import pytest

from crowd_control_agent.cli import main
from crowd_control_agent.experiments import native_dual_track_bank as native
from crowd_control_agent.provenance import digest, read, sha, write


ACTIONS = ["u0", "a", "b", "c", "d", "e"]


def history(name, split, point):
    return {"id": name, "split": split, "family": name, "history_seed": point + 1,
            "demand": {"preissue": {"arrivals": point, "phase": name},
                       "future_forecast": {"load": {"point": point, "range": [point-1, point+1]}}},
            "target_regime": "IV-a"}


def protocol():
    return {"schema": 2, "draw_namespace": "synthetic", "issue_s": 60,
            "pool_size": 12, "tau_cond": .6, "retain_transient_native": False,
            "random_streams": {"search": 8, "label_certification": 5, "final_evaluation": 5},
            "load_strata": [{"name": name, "feature": "load", "min_inclusive": lo, "max_exclusive": hi}
                            for name, lo, hi in [("low", None, 10), ("mid", 10, 20),
                                                  ("high", 20, 30), ("extreme", 30, None)]],
            "feature_bounds": {"load": [0, 40], "x": [0, 10], "y": [0, 10], "z": [0, 10]},
            "track_b": {"targets": ["envelope_boundary"], "target_quotas": {"envelope_boundary": 2},
                        "included_in_main_denominator": False}}


def splits():
    return {"calibration": [history("c1", "calibration", 3), history("c2", "calibration", 10),
                            history("c3", "calibration", 15)],
            "validation": [history("v1", "validation", 20), history("v2", "validation", 30)]}


def test_enrollment_is_outcome_blind_and_all_streams_disjoint():
    source, p = splits(), protocol()
    reg = native.enroll_native_dual_track(source, p, active_tracks=[native.TRACK_A, native.TRACK_B])
    rows = reg["track_a"]
    assert [r["source_stratum"] for r in rows] == ["low", "mid", "mid", "high", "extreme"]
    seeds = [s for row in rows for values in row["streams"].values() for s in values]
    assert len(seeds) == len(set(seeds)) == 5 * 18
    assert all(0 < s < 2**31 for s in seeds)
    for group in source.values():
        group.reverse()
        for h in group:
            h["target_regime"] = "I"
            h["outcome"] = {"ignored": True}
    assert reg == native.enroll_native_dual_track(source, p, active_tracks=[native.TRACK_A, native.TRACK_B])
    assert reg["track_b"]["included_in_main_denominator"] is False
    assert reg["track_b"]["target_quotas"] == {"envelope_boundary": 2}


@pytest.mark.parametrize("collision", ["id", "family", "prefix", "split"])
def test_split_isolation_even_when_validation_inactive(collision):
    source = splits()
    c, v = source["calibration"][0], source["validation"][0]
    if collision in ("id", "family"):
        v[collision] = c[collision]
    elif collision == "prefix":
        v["demand"]["preissue"] = c["demand"]["preissue"]
    else:
        v["split"] = "calibration"
    with pytest.raises(ValueError):
        native.enroll_native_dual_track(source, protocol(), active_splits=["calibration"])


def test_stratum_overlap_and_seed_collision_fail_closed(monkeypatch):
    p = protocol()
    p["load_strata"][0]["max_exclusive"] = 11
    with pytest.raises(ValueError, match="exactly one"):
        native.enroll_native_dual_track(splits(), p)
    monkeypatch.setattr(native, "digest", lambda _: "1" * 64)
    with pytest.raises(ValueError, match="Random stream overlap"):
        native.enroll_native_dual_track(splits(), protocol())


def cell(safe, effective=False, cost=100):
    return {"margin": 0 if safe else 1, "J": cost, "effective": effective}


def test_zero_rejection_including_mixed_and_seed_boundary():
    enrollment = native.enroll_native_dual_track(splits(), protocol())
    p = protocol()
    p["pool_size"] = 2
    reg = {**enrollment, "protocol": p, "preset": {"certification_orders": 2},
           "scene": {"actions": [{"id": a, "activation_hurdle": 0} for a in ACTIONS]}}
    panels = {}
    for row in reg["track_a"]:
        row["verification"] = {}
        rows = {}
        for o in range(2):
            for w in range(2):
                # Mixed baseline: no eligible intervention, not all worlds unsafe.
                facts = {a: cell(False) for a in ACTIONS}
                facts["u0"] = cell(w == 0 or o == 0)
                quality = dict.fromkeys(native.QUALITY, True)
                if row["id"] == "c3":
                    quality["accounting_valid"] = False
                rows[o, w] = {"quality": quality, "scores": facts}
        panels[row["id"]] = {"rows": rows, "centre": 0}
    del panels["v2"]["rows"][1, 1]
    report = native.evaluate_track_a(reg, panels)
    assert report["denominator"] == 5
    assert report["admitted_count"] == report["quality_passed"] == 3
    assert report["quality_rejected"] == report["incomplete"] == 1
    assert report["regime_counts"]["IV-b"] == report["seed_boundary_count"] == 3
    assert report["admitted_ids"] == ["c1", "c2", "v1"]
    for result in report["records"][:2]:
        assert result["seed_boundary"] is True
        assert {"coverage_profile", "map_trap", "scarcity_tier", "field_verification"} <= result.keys()


@pytest.fixture
def synthetic(tmp_path, monkeypatch):
    p = protocol()
    source = splits()
    scene = {"id": "synthetic", "geometry_sha256": "f"*64,
             "actions": [{"id": a, "activation_hurdle": 0} for a in ACTIONS],
             "control_assumptions": {"control_duration_s": 30}, "scoring": {"walking_reference_m_s": 1.2}}
    cap = {"scene_id": scene["id"], "control_layout_id": "layout",
           "queue_storage": {"spillback_min_duration_s": 5, "spillback_min_people": 3}}
    preset = {"id": "native-test", "benchmark": native.BENCHMARK, "scene_config": "scene.json",
              "capacity_config": "capacity.json", "protocol": "protocol.json", "acceptance_preset": "parent.json",
              "native_archive": "native", "prefix_archive": "prefix", "identifiability_thresholds": {},
              "action_band_thresholds": {"min_safe_rate": .2}, "initial_resident_method": "native_default",
              "certification_orders": 1}
    for filename, data in [("scene.json", scene), ("capacity.json", cap), ("protocol.json", p),
                           ("parent.json", {"candidate_archive": "candidate"}),
                           ("config/experiments/presets/native-test.json", preset)]:
        write(tmp_path/filename, data)
    model = tmp_path/"native/model/controls.mm"
    model.parent.mkdir(parents=True)
    model.write_bytes(b"synthetic model")
    write(model.parent/"build_files.json", {model.name: sha(model)})
    write(tmp_path/"native/release.json", {"layout": {"id": "layout"}, "native_threads": 8})
    write(tmp_path/"prefix/release.json", {"split": "calibration", "formal_benchmark_allowed": False, "plans": {}})
    monkeypatch.setattr(native.urban_acceptance, "candidate",
                        lambda *_: (scene, p, source, None, {"candidate": "synthetic"}))
    records = []
    for i, h in enumerate(source["calibration"]):
        for j in range(5):
            state = {"load": h["demand"]["future_forecast"]["load"]["point"], "x": j, "y": j*j/2, "z": (i+j)%3}
            packet = {"issue_time": 60, "observations": [
                {"camera": "sensor1", "observed_at": 59, "available_at": 60,
                 "occupancy_people": state["load"]+1, "forward_crossings_people": state["x"]+1,
                 "reverse_crossings_people": state["y"]+1},
                {"camera": "sensor2", "observed_at": 59, "available_at": 60,
                 "occupancy_people": state["z"]+1, "forward_crossings_people": 2, "reverse_crossings_people": 2}]}
            records.append({"history": h["id"], "state": state, "seed": i*5+j, "packet": packet})
    monkeypatch.setattr(native.calibration_v2_probe.urban_compatibility_projection, "archived_records",
                        lambda *_: (records, scene, p, source, {}))
    def forbidden(*args, **kwargs):
        pytest.fail("No native launch allowed in this test")
    monkeypatch.setattr(native.urban_gate1, "run_trial", forbidden)
    monkeypatch.setattr(native.resident_placement, "run_prepared", forbidden)
    return tmp_path, preset, source


def cli_args(root, stage, *extra):
    return [stage, "--workspace", str(root), "--preset", "native-test", "--out", str(root/"runs"), *extra]


@pytest.mark.parametrize("stage", ["plan", "register"])
def test_identifiability_gate_rejects_before_writes(synthetic, monkeypatch, capsys, stage):
    root, _, _ = synthetic
    monkeypatch.setattr(native.calibration, "fit_multivariate",
                        lambda *a, **k: {"identifiability": {"identifiability_pass": False}})
    with pytest.raises(SystemExit) as exc:
        main(cli_args(root, stage))
    assert exc.value.code == 2
    assert "identifiability gate failed" in capsys.readouterr().err
    assert not (root/"runs").exists()


def test_plan_register_cli_and_frozen_inputs(synthetic, capsys):
    root, _, _ = synthetic
    main(cli_args(root, "plan"))
    plan = json.loads(capsys.readouterr().out)
    assert plan["identifiability_pass"] is True
    assert plan["split_counts"] == {"calibration": 3, "validation": 2}
    assert plan["planned_native_branches"] == 5*12*6
    assert plan["threads_per_branch"] == 8 and plan["max_workers"] == 2
    assert plan["formal_benchmark_allowed"] is False
    assert not (root/"runs").exists()
    main(cli_args(root, "register"))
    registered = json.loads(capsys.readouterr().out)
    path = root/"runs/native-test/registration.json"
    reg = read(path)
    assert registered["registration"] == str(path)
    assert reg["operator"]["history_ids"] == ["c1", "c2", "c3"]
    assert len(reg["track_a"]) == 5 and reg["scoring"]["facility_exceedance_summary"] is True
    assert reg["sources"]["scene_config"] == sha(root/"scene.json")
    assert all("target_regime" not in row["history"] for row in reg["track_a"])
    assert all(row["pool_spec"]["operator"]["feature_bounds"]["load"] ==
               row["history"]["demand"]["future_forecast"]["load"]["range"] for row in reg["track_a"])
    initial = sha(path)
    main(cli_args(root, "register"))
    assert sha(path) == initial
    with pytest.raises(SystemExit):
        main(cli_args(root, "plan", "--workers", "3"))
    with pytest.raises(SystemExit):
        main(cli_args(root, "plan", "--policy", "different"))


@pytest.mark.parametrize("field,value", [("disc_shrinkage", 1.1), ("certification_orders", True),
    ("active_splits", ["unknown"]), ("active_tracks", ["unknown"]), ("formal_benchmark_allowed", "false"),
    ("initial_resident_method", "unknown"), ("extra", 1)])
def test_preset_validation(synthetic, field, value):
    _, preset, _ = synthetic
    with pytest.raises(ValueError):
        native.validate_preset({**preset, field: value})


def test_archive_is_checked_before_loading_prefix_records(synthetic, monkeypatch, capsys):
    root, _, _ = synthetic
    release = root/"prefix/release.json"
    write(root/"prefix/invalid/gate1_job.json", {"history_id": "v1"})
    write(release, {"split": "calibration", "formal_benchmark_allowed": False, "plans": {"invalid": "hash"}})
    monkeypatch.setattr(native.calibration_v2_probe.urban_compatibility_projection, "archived_records",
                        lambda *_: pytest.fail("Validation prefix must not be loaded"))
    with pytest.raises(SystemExit):
        main(cli_args(root, "plan"))
    assert "non-calibration history" in capsys.readouterr().err
    assert not (root/"runs").exists()


def facility():
    return {"facility": "test-zone", "metric": "density", "value": 2, "threshold": 3,
            "exceedance": False, "first_exceed_s": None, "max_continuous_s": 0,
            "cumulative_s": 0, "phase": "none", "grid_complete": True}


@pytest.mark.parametrize("retain", [False, True])
def test_mock_native_run_resume_evaluate_verify(synthetic, monkeypatch, capsys, retain):
    root, preset, source = synthetic
    p = protocol()
    p.update(pool_size=2, retain_transient_native=retain)
    write(root/"protocol.json", p)
    preset["active_splits"] = ["calibration"]
    write(root/"config/experiments/presets/native-test.json", preset)
    for h in source["calibration"]:
        h["public_packet"] = {"issue_time": 60, "observations": []}
    def pool(rows, issue, operator, *, seed, size):
        assert size == 2
        bounds = operator["feature_bounds"]
        return {"worlds": [{"state": {k: (v[0]+v[1])/2 for k, v in bounds.items()}, "distance": 0},
                           {"state": {k: v[0] for k, v in bounds.items()}, "distance": 1}],
                "sample_shortfall": 0, "status": "nominal"}
    monkeypatch.setattr(native, "compatible_pool", pool)
    calls = []
    lock = Lock()

    def job(root, folder, scene, protocol, history, design, seed, layout, action):
        return {"history_id": history["id"], "seed": seed, "simulation_threads": 8,
                "control_duration_s": 30, "roster_sha256": digest(design), "arm": action["id"]}

    def launch(folder, job):
        with lock:
            calls.append((job["history_id"], job["roster_sha256"], job["seed"], job["arm"]))
        write(folder/"gate1_job.json", job)
        write(folder/"gate1_process.json", {"threads": 8, "exit_code": 0, "other_console_pids_at_start": []})
        write(folder/"gate1_launch.json", {"mock": True})
        write(folder/"gate1_files.json", {"mock": True})
        (folder/"people.mmdb").write_bytes(b"mock")
        write(folder/"gate1_receipt.json", {"success": True, "history_id": job["history_id"],
            "seed": job["seed"], "simulation_threads": 8, "roster_sha256": job["roster_sha256"],
            "sqlite_quick_check": "ok", "max_mass_residual": 0, "exit_errors": 0})

    def score(folder, inputs, history, seed, source):
        assert inputs[-1]["scoring"]["facility_exceedance_summary"] is True
        assert inputs[4]["queue_storage"]["spillback_min_duration_s"] == 5
        sources = {a: {"launch": sha(folder/"native"/history["id"]/str(seed)/a/"gate1_launch.json"),
                       "products": sha(folder/"native"/history["id"]/str(seed)/a/"gate1_files.json")} for a in ACTIONS}
        return {"paired_preissue": True, "native_sources": sources, "actions": {a: {
            "space_safe": True, "J_person_s": 100 if a == "u0" else 80,
            "safety": {"worst": None, "complete": True},
            "physical_effect": a != "u0", "control_checks": {"actual": True},
            "initial_residents_unplaced_at_issue": int(history["id"] == "c3"), "max_mass_residual": 0,
            "facility_summary": [facility()]} for a in ACTIONS}}

    monkeypatch.setattr(native.urban_native_controls, "branch_job", job)
    monkeypatch.setattr(native.urban_gate1, "run_trial", launch)
    monkeypatch.setattr(native.urban_gate1, "verify_trial", lambda folder: read(folder/"gate1_receipt.json"))
    monkeypatch.setattr(native.scoring, "_score_group", score)
    main(cli_args(root, "register"))
    capsys.readouterr()
    main(cli_args(root, "run", "--workers", "2"))
    result = json.loads(capsys.readouterr().out)
    out = root/"runs/native-test"
    assert result["sealed_native_branches"] == len(calls) == 3*2*6
    assert len(set(calls)) == len(calls)
    assert bool(list((out/"temporary_native").rglob("*.mmdb"))) is retain
    score_file = out/"scores/c1/o0/w0.json"
    saved = read(score_file)
    assert set(saved["facility_summaries"]) == set(saved["receipts"]) == set(ACTIONS)
    before = sha(score_file)
    main(cli_args(root, "run"))
    assert len(calls) == 36 and sha(score_file) == before
    capsys.readouterr()
    main(cli_args(root, "evaluate"))
    report = json.loads(capsys.readouterr().out)
    assert report["track_a"]["denominator"] == 3
    assert report["track_a"]["admitted_count"] == 2
    assert report["track_a"]["quality_rejected"] == 1
    assert report["identifiability"]["action_band_pass"] is True
    assert report["track_b"]["included_in_main_denominator"] is False
    assert read(out/"release.json")["evaluation_sha256"] == sha(out/"bank_evaluation.json")
    main(cli_args(root, "verify"))
    verified = json.loads(capsys.readouterr().out)
    assert verified["verified"] and not verified["formal_benchmark_allowed"]
    saved["scores"]["a"]["J"] += 1
    saved["content_sha256"] = digest({k: v for k, v in saved.items() if k != "content_sha256"})
    write(score_file, saved)
    with pytest.raises(SystemExit):
        main(cli_args(root, "verify"))


def test_track_b_reference_is_separate_and_bound(synthetic):
    root, preset, _ = synthetic
    preset["active_tracks"] = [native.TRACK_A, native.TRACK_B]
    reg = native._design(root, native.validate_preset(preset))
    bank = native.bank
    p = {"schema": 2, "scope": bank.SCOPE, "formal_benchmark_allowed": False,
         "draw_namespace": "separate-stress", "stop_rule": "fixed_input_strata_no_reroll",
         "random_streams": reg["protocol"]["random_streams"],
         "oracle_contract": {"actions": ACTIONS, "hurdles": dict.fromkeys(ACTIONS, 0),
                             "world_count": 12, "tau_cond": .6},
         "candidate_budget": {native.TRACK_A: {"calibration": {"low": 1}, "validation": {}},
                              native.TRACK_B: {"calibration": {}, "validation": {"low": 1}}}}
    rows = [{"id": name, "track": track, "split": split, "source_stratum": "low",
             "family": name, "history_ref": name, "roster_ref": name, "prefix_ref": name, "reviewed": True}
            for name, track, split in [("abstract-a", native.TRACK_A, "calibration"),
                                       ("stress-b", native.TRACK_B, "validation")]]
    registry = bank.build_dual_track_registry(p, {"schema": 2, "scope": bank.SCOPE,
                                "formal_benchmark_allowed": False, "records": rows})
    candidate = registry["records"][1]
    panel = {w: {a: cell(a != "u0" or w == 0, a != "u0", 80 if a != "u0" else 100)
                 for a in ACTIONS} for w in range(12)}
    macro = {"stress-b": {"panel": panel, "centre": 0, "verification": {}}}
    screen = bank.prescreen_macro_candidates(registry, macro, ["envelope_boundary"])
    evidence = {"schema": 2, "scope": bank.SCOPE, "registry_digest": digest(registry), "track": native.TRACK_B,
                "rows": [{"id": "stress-b", "source_record_digest": candidate["source_record_digest"],
                          "label_seeds": candidate["streams"]["label_certification"],
                          "quality": dict.fromkeys(bank.QUALITY, True),
                          "blocks": [{"count": 1, "scores": [[0, 100, False]] + [[0, 80, True]]*5},
                                     {"count": 11, "scores": [[1, 100, False]] + [[0, 80, True]]*5}],
                          "centre": 0, "verification": {}, "order_changes": []}]}
    reference = {"registration_sha256": digest(reg), "registry": registry, "macro_panels": macro,
                 "prescreen_log": screen["prescreen_log"], "track_b": evidence}
    reference = json.loads(json.dumps(reference))
    report = native._evaluation(root/"unstarted", reg, reference)
    assert report["track_a"]["denominator"] == 5
    assert report["track_b"]["scanned"] == report["track_b"]["quality_passed"] == 1
    assert report["track_b"]["included_in_main_denominator"] is False
    assert report["track_b"]["target_quotas_met"] is False
    reference["registration_sha256"] = "wrong"
    with pytest.raises(ValueError, match="Unregistered Track B"):
        native._evaluation(root/"unstarted", reg, reference)


def test_mock_dispatch_cohort_materialize_score_and_purge(synthetic, monkeypatch):
    root, preset, source = synthetic
    p = protocol()
    p.update(pool_size=2, retain_transient_native=False)
    write(root/"protocol.json", p)
    geom = root/"geom.json"
    geom.write_text("{}", encoding="utf8")
    scene_cfg = read(root/"scene.json")
    scene_cfg.update(geometry="geom.json", geometry_sha256=sha(geom))
    write(root/"scene.json", scene_cfg)
    parent_cfg = read(root/"parent.json")
    preset.update(active_splits=["calibration"], engine_sha256="a" * 64)
    write(root/"config/experiments/presets/native-test.json", preset)
    for h in source["calibration"]:
        h["public_packet"] = {"issue_time": 60, "observations": []}
    monkeypatch.setattr(native.urban_acceptance, "candidate", lambda *a, **k: (
        {"geometry_sha256": sha(geom)}, {"issue_s": 60}, source, {}, {"id": "p"}))
    reg = native._design(root, native.validate_preset(preset))
    out = root/"runs/native-test"
    write(out/"registration.json", reg)

    monkeypatch.setattr(native, "compatible_pool", lambda rows, issue, operator, *, seed, size: {
        "worlds": [{"state": {k: (v[0]+v[1])/2 for k, v in operator["feature_bounds"].items()}, "distance": 0},
                   {"state": {k: v[0] for k, v in operator["feature_bounds"].items()}, "distance": 1}],
        "sample_shortfall": 0, "status": "nominal"})
    monkeypatch.setattr(native.urban_native_controls, "branch_job", lambda root, folder, scene, protocol, history, design, seed, layout, action: {
        "history_id": history["id"], "seed": seed, "simulation_threads": 8,
        "control_duration_s": 30, "roster_sha256": digest(design), "arm": action["id"],
        "model": scene["model"], "geometry": str(root / scene["geometry"]),
        "source_dir": str(root), "folder": str(folder), "roster": []})

    def score(folder, inputs, history, seed, source):
        sources = {}
        for a in ACTIONS:
            b = folder/"native"/history["id"]/str(seed)/a
            proc = read(b/"gate1_process.json")
            assert proc["started_unix_ns"] <= proc["finished_unix_ns"]
            assert "Threading initialized with a maximum of 8 thread" in (b/"UrbanODLog.txt").read_text(encoding="utf8")
            sources[a] = {"launch": sha(b/"gate1_launch.json"), "products": sha(b/"gate1_files.json")}
        return {"paired_preissue": True, "native_sources": sources, "actions": {a: {
            "space_safe": True, "J_person_s": 100 if a == "u0" else 80,
            "safety": {"worst": None, "complete": True},
            "physical_effect": a != "u0", "control_checks": {"actual": True},
            "initial_residents_unplaced_at_issue": 0, "max_mass_residual": 0,
            "facility_summary": [facility()]} for a in ACTIONS}}

    monkeypatch.setattr(native.urban_gate1, "verify_trial", lambda folder: read(folder/"gate1_receipt.json"))
    monkeypatch.setattr(native.scoring, "_score_group", score)

    class FakeCenter:
        def __init__(self, state_root):
            self.root = state_root
            self.config = {"poll_seconds": 0.01}
            self.nodes = {
                "win-a": {"id": "win-a", "enabled": True, "runtime_group": "rg-win"},
                "lnx-a": {"id": "lnx-a", "enabled": True, "runtime_group": "rg-wine"},
            }
            self._cohorts = {}
            self._counter = 0

        def submit(self, spec_file):
            spec = read(spec_file)
            job = read(spec["job_file"])
            self._counter += 1
            tid = digest([spec["label"], self._counter])
            bundle = self.root/"bundles"/(tid + ".zip")
            bundle.parent.mkdir(parents=True, exist_ok=True)
            bundle.write_bytes(b"zip")
            rec = {"task_id": tid, "state": "QUEUED", "submitted": 1000.0 + self._counter,
                   "task": {**spec, "job": job}, "archive": str(bundle)}
            write(self.root/"tasks"/(tid + ".json"), rec)
            return rec

        def tick(self):
            for p in sorted((self.root/"tasks").glob("*.json")):
                rec = read(p)
                if rec["state"] != "QUEUED":
                    continue
                rg = rec["task"]["runtime_group"]
                node = self._cohorts.setdefault(rec["task"]["cohort"], "win-a" if rg == "rg-win" else "lnx-a")
                if not getattr(self, "_did_transient_fail", False):
                    self._did_transient_fail = True
                    rec.update(state="FAILED", node=node, assigned=1005.0, acknowledged=True, error="CPU busy")
                    write(p, rec)
                    continue
                out_dir = self.root/"results"/rec["task_id"]/"extract"/"output"
                out_dir.mkdir(parents=True, exist_ok=True)
                job = rec["task"]["job"]
                for name in ("people.mmdb", "ledger.csv", "events.csv", "trajectories.csv.gz", "observations.json"):
                    (out_dir/name).write_bytes(b"ok")
                (out_dir/"UrbanODLog.txt").write_text("Threading initialized with a maximum of 8 threads\n", encoding="utf8")
                (out_dir/"console.log").write_text("ok\n", encoding="utf8")
                write(out_dir/"runtime.json", {"started": 1010.0})
                write(out_dir/"gate1_receipt.json", {"success": True, "history_id": job["history_id"],
                    "seed": job["seed"], "simulation_threads": 8, "roster_sha256": job["roster_sha256"],
                    "sqlite_quick_check": "ok", "max_mass_residual": 0, "exit_errors": 0})
                rec.update(state="SUCCEEDED", node=node, assigned=1005.0, acknowledged=True,
                           remote={"finished": 1020.0},
                           collection={"output": str(out_dir), "collected": 1021.0})
                write(p, rec)

    center = FakeCenter(root/"dispatch_center")
    scored = native._collect_via_dispatch(root, out, reg, None, center=center, sleep_fn=lambda _: None)
    assert scored == 3 * 2
    assert list((center.root/"bundles").glob("*.zip")) == []
    assert list((center.root/"results").iterdir()) == []
    assert not list((out/"temporary_native").rglob("*.mmdb"))
    saved = read(out/"scores/c1/o0/w0.json")
    assert saved["dispatch_provenance"]["node"] in {"win-a", "lnx-a"}
    assert len(saved["dispatch_provenance"]["task_ids"]) == 6


def test_mock_hybrid_local_workers_and_remote_dispatch(synthetic, monkeypatch):
    root, preset, source = synthetic
    p = protocol()
    p.update(pool_size=2, retain_transient_native=False)
    write(root/"protocol.json", p)
    geom = root/"geom.json"
    geom.write_text("{}", encoding="utf8")
    scene_cfg = read(root/"scene.json")
    scene_cfg.update(geometry="geom.json", geometry_sha256=sha(geom))
    write(root/"scene.json", scene_cfg)
    preset.update(active_splits=["calibration"], engine_sha256="a" * 64)
    write(root/"config/experiments/presets/native-test.json", preset)
    for h in source["calibration"]:
        h["public_packet"] = {"issue_time": 60, "observations": []}
    monkeypatch.setattr(native.urban_acceptance, "candidate", lambda *a, **k: (
        {"geometry_sha256": sha(geom)}, {"issue_s": 60}, source, {}, {"id": "p"}))
    reg = native._design(root, native.validate_preset(preset))
    out = root/"runs/native-test"
    write(out/"registration.json", reg)

    monkeypatch.setattr(native, "compatible_pool", lambda rows, issue, operator, *, seed, size: {
        "worlds": [{"state": {k: (v[0]+v[1])/2 for k, v in operator["feature_bounds"].items()}, "distance": 0},
                   {"state": {k: v[0] for k, v in operator["feature_bounds"].items()}, "distance": 1}],
        "sample_shortfall": 0, "status": "nominal"})
    monkeypatch.setattr(native.urban_native_controls, "branch_job", lambda root, folder, scene, protocol, history, design, seed, layout, action: {
        "history_id": history["id"], "seed": seed, "simulation_threads": 8,
        "control_duration_s": 30, "roster_sha256": digest(design), "arm": action["id"],
        "model": scene["model"], "geometry": str(root / scene["geometry"]),
        "source_dir": str(root), "folder": str(folder), "roster": []})

    local_calls = []
    def launch(folder, job):
        local_calls.append((job["history_id"], job["arm"]))
        write(folder/"gate1_job.json", job)
        write(folder/"gate1_process.json", {"threads": 8, "exit_code": 0, "other_console_pids_at_start": []})
        write(folder/"gate1_launch.json", {"mock": True})
        write(folder/"gate1_files.json", {"mock": True})
        (folder/"people.mmdb").write_bytes(b"mock")
        write(folder/"gate1_receipt.json", {"success": True, "history_id": job["history_id"],
            "seed": job["seed"], "simulation_threads": 8, "roster_sha256": job["roster_sha256"],
            "sqlite_quick_check": "ok", "max_mass_residual": 0, "exit_errors": 0})

    def score(folder, inputs, history, seed, source):
        sources = {a: {"launch": sha(folder/"native"/history["id"]/str(seed)/a/"gate1_launch.json"),
                       "products": sha(folder/"native"/history["id"]/str(seed)/a/"gate1_files.json")} for a in ACTIONS}
        return {"paired_preissue": True, "native_sources": sources, "actions": {a: {
            "space_safe": True, "J_person_s": 100 if a == "u0" else 80,
            "safety": {"worst": None, "complete": True},
            "physical_effect": a != "u0", "control_checks": {"actual": True},
            "initial_residents_unplaced_at_issue": 0, "max_mass_residual": 0,
            "facility_summary": [facility()]} for a in ACTIONS}}

    monkeypatch.setattr(native.urban_gate1, "run_trial", launch)
    monkeypatch.setattr(native.urban_gate1, "verify_trial", lambda folder: read(folder/"gate1_receipt.json"))
    monkeypatch.setattr(native.scoring, "_score_group", score)

    class HybridCenter:
        def __init__(self, state_root):
            self.root = state_root
            self.config = {"poll_seconds": 0.01}
            self.nodes = {
                "local-win": {"id": "local-win", "enabled": True, "transport": "local", "runtime_group": "rg-win"},
                "remote-lnx": {"id": "remote-lnx", "enabled": True, "transport": "ssh", "runtime_group": "rg-wine"},
            }
            self._counter = 0

        def submit(self, spec_file):
            spec = read(spec_file)
            assert spec["runtime_group"] == "rg-wine"  # local-win must be excluded from remote Center
            job = read(spec["job_file"])
            self._counter += 1
            tid = digest([spec["label"], self._counter])
            bundle = self.root/"bundles"/(tid + ".zip")
            bundle.parent.mkdir(parents=True, exist_ok=True)
            bundle.write_bytes(b"zip")
            rec = {"task_id": tid, "state": "QUEUED", "submitted": 1000.0 + self._counter,
                   "task": {**spec, "job": job}, "archive": str(bundle)}
            write(self.root/"tasks"/(tid + ".json"), rec)
            return rec

        def tick(self):
            for p in sorted((self.root/"tasks").glob("*.json")):
                rec = read(p)
                if rec["state"] != "QUEUED":
                    continue
                out_dir = self.root/"results"/rec["task_id"]/"extract"/"output"
                out_dir.mkdir(parents=True, exist_ok=True)
                job = rec["task"]["job"]
                for name in ("people.mmdb", "ledger.csv", "events.csv", "trajectories.csv.gz", "observations.json"):
                    (out_dir/name).write_bytes(b"ok")
                (out_dir/"UrbanODLog.txt").write_text("Threading initialized with a maximum of 8 threads\n", encoding="utf8")
                write(out_dir/"runtime.json", {"started": 1010.0})
                write(out_dir/"gate1_receipt.json", {"success": True, "history_id": job["history_id"],
                    "seed": job["seed"], "simulation_threads": 8, "roster_sha256": job["roster_sha256"],
                    "sqlite_quick_check": "ok", "max_mass_residual": 0, "exit_errors": 0})
                rec.update(state="SUCCEEDED", node="remote-lnx", assigned=1005.0, acknowledged=True,
                           remote={"finished": 1020.0}, collection={"output": str(out_dir), "collected": 1021.0})
                write(p, rec)

    center = HybridCenter(root/"dispatch_center")
    scored = native._collect_via_dispatch(root, out, reg, None, local_workers=2, center=center, sleep_fn=lambda _: None)
    assert scored == 3 * 2
    assert local_calls  # local 2-worker thread completed worlds
    assert center._counter > 0  # remote node completed worlds too
    assert len(list((out/"scores").rglob("*.json"))) == 6
