"""Stage 3 offline contracts. No native processes or neural training."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace

import pytest

from crowd_control_agent.analysis import paper_b_v2_multi_order as multi
from crowd_control_agent.analysis.paper_b_v2_diagnostic import _resolve_bank_adapter
from crowd_control_agent.evaluation.fuzimiao_replay import sensitivity
from crowd_control_agent.experiments import (fuzimiao_track_b as fzm, native_dual_track_bank as bank,
    track_b_regime_probe as probe, urban_prefix_calibration as prefix, urban_native_controls as controls)
from crowd_control_agent.methods.assessment.paper_b_v2.physres_v22 import PhysResActiveV22
from crowd_control_agent.orchestration import urban_wine as wine
from crowd_control_agent.provenance import digest, read, write
import test_fuzimiao_v2_adapter as fixture
from test_itaewon_v2_1 import args, preset
from test_native_dual_track_bank_v2 import facility
from test_paper_b_v22 import Scene, run, task
from test_paper_b_v2_multi_order import (_SyntheticMultiAdapter, _build_synthetic_multi_order_bank,
    _registry_with_stub_b5, _synthetic_task_loader)

ROOT = Path(__file__).resolve().parents[1]
PRESETS = ROOT/"config/experiments/presets"


def test_splits():
    folds = list(multi._splits(5, "m5"))
    assert len(set(folds)) == 30
    assert len(set(multi._splits(5, "m5", True))) == 60
    assert len(set(multi._splits(5, "m3"))) == 60
    assert all(len({s, *c, *e}) == 5 for s, c, e in folds)
    for col in zip(*[(s, *c) for s, c, _ in folds]):
        assert Counter(col) == dict.fromkeys(range(5), 6)
    assert Counter(i for _, _, pair in folds for i in pair) == dict.fromkeys(range(5), 12)
    with pytest.raises(ValueError):
        list(multi._splits(4, "m5"))
    with pytest.raises(ValueError):
        PhysResActiveV22(confirmation_mode="invalid")


@pytest.mark.parametrize("budget", [12, 16, 24, 32])
def test_depth(budget):
    result, calls = run(task(budget, seeds=(11, 22, 33)), Scene(), confirmation_reps=2, confirmation_mode="depth")
    d = result.diagnostics
    assert d["confirmation_plan"].d2 is None
    assert d["confirmation_checks"]
    assert all(set(c["seeds"]) == {22, 33} for c in d["confirmation_checks"])
    assert d["search_queries"] >= 6 and len(calls) <= budget


def test_m5_calibration(tmp_path, monkeypatch):
    _build_synthetic_multi_order_bank(tmp_path)
    adapter = _SyntheticMultiAdapter()
    histories, _ = multi.load_multi_order_bank(tmp_path, adapter, task_loader=_synthetic_task_loader)
    histories = [multi._history(h.task, h.bank, tuple(range(i*10, i*10+5)), h.outcomes+h.outcomes[:2], {})
                 for i, h in enumerate(histories)]
    b1, b5 = [], []
    original = multi._calibrate_b1_multi_order

    def fit(adapter, train, online):
        b1.append((tuple(h.task.history_id for h in train), online))
        return original(adapter, train, online)

    def train(rows, online, checkpoint, adapter):
        b5.append((tuple(h.task.history_id for h in rows), online))
        checkpoint.write_text("stub")
        return dict(online=online, train=[h.task.history_id for h in rows])

    monkeypatch.setattr(multi, "_calibrate_b1_multi_order", fit)
    data = multi.run_multi_order_evaluation(histories, adapter, budgets=(12,), b5_trainer=train,
                                            registry=_registry_with_stub_b5())
    assert sorted(b1) == sorted(b5) and len(set(b1)) == len(b1) == 30
    for key, receipt in data["training"].items():
        hid, pair = key.split("::eval_")
        assert hid not in receipt["train"]
        assert set(receipt["online"]) == set(range(5)) - {int(e[1:]) for e in pair.split("+")}
    for r in data["method_results"]["B6@12"]["decisions"]:
        assert not r["audit"]["eval_order_leaks"]
        assert {s % 10 for _, _, s in r["audit"]["paid_keys"]}.isdisjoint(r["eval_order_indices"])
    backend = multi.MultiOrderReplay(histories[0], 0, (1, 2), (3, 4))
    for seed in (3, 4):
        with pytest.raises(KeyError):
            backend(histories[0].task.history_id, 0, "u0", seed)
    with pytest.raises(ValueError):
        multi.MultiOrderReplay(histories[0], 0, (1, 2), (2, 4))


def test_additive_preflight_and_join(tmp_path, monkeypatch):
    extra = probe.validate_preset(read(PRESETS/"fzm_6r5o_o34.json"), adapter="fzm_v3")
    real = fzm.sha
    monkeypatch.setenv("MM_CONSOLE", "unused")
    monkeypatch.setattr(fzm, "sha", lambda p: extra["engine_sha256"] if p in (fzm.massmotion.CONSOLE, Path("unused")) else real(p))
    plan = fzm.design(ROOT, tmp_path/"fzm_6r5o_o34", extra)
    assert len(plan["people_mmdb_max_path"]) + 2*plan["wine"] < 185
    assert len(plan["candidates"]) == 12 and sum(len(c["corner_states"]) for c in plan["candidates"]) == 144
    assert probe.build_plan_summary(extra)["total_branches"] == 864
    names = ["fzm_6r3o", "fzm_6r5o_o34"]
    for name in names:
        part = tmp_path/name
        source = read(PRESETS/f"{name}.json")
        monkeypatch.setattr(fixture, "PRESET", source)
        fixture._bank(part, len(source["candidates"]))
        plan = read(part/"probe_plan.json")
        plan["sources"] = {"fixture": digest("same")}
        write(part/"probe_plan.json", plan)
        pid = digest(plan)
        for c in plan["candidates"]:
            for i, w in enumerate(c["corner_states"]):
                path = probe._score_path(part, c["id"], i)
                box = read(path)
                del box["content_sha256"]
                box["binding"] = probe._binding(pid, c, i, w)
                write(path, dict(box, content_sha256=digest(box)))
        write(part/"probe_evaluation.json", dict(probe._evaluate(part, plan, pid),
                                                 rolling_flow_sensitivity=sensitivity(part, plan)))
    adapter, _ = _resolve_bank_adapter(tmp_path, ROOT)
    write(tmp_path/"multi_order_parts.json", dict(adapter=adapter.scene_id, parts=names))
    histories, manifest = multi.load_fuzimiao_multi_order_bank(tmp_path)
    assert len(histories) == 6 and manifest["certification_orders"] == 5
    assert all(h.native_seeds == tuple(range(241221, 241226)) for h in histories)
    report = part/"probe_evaluation.json"
    write(report, dict(read(report), rolling_flow_sensitivity={}))
    with pytest.raises(ValueError, match="sensitivity"):
        multi.load_fuzimiao_multi_order_bank(tmp_path)


def test_vdi_plans(tmp_path, monkeypatch):
    monkeypatch.setattr(bank, "sys", SimpleNamespace(platform="linux"))
    monkeypatch.setattr(prefix, "sys", SimpleNamespace(platform="linux"))
    monkeypatch.setattr(prefix.urban_gate1, "sys", SimpleNamespace(platform="linux"))
    p = preset("prefix_vdi")
    assert p == dict(preset("prefix_cal"), id="i21p3_vdi")
    assert prefix.command(args(out=tmp_path), p)["native_threads"] == 1
    p = preset("m5_vdi")
    assert p == dict(preset("multi_pilot"), id="i21m5", prefix_archive="v21/i21p3_vdi", certification_orders=5)
    summary = bank.command(args(out=tmp_path), p)
    assert summary["threads_per_branch"] == 1 and summary["max_workers"] == 24
    assert summary["planned_native_branches"] == 4*5*12*6


def test_wine_paths_and_prefix(tmp_path, monkeypatch):
    raw = r"Z:\a\b"
    monkeypatch.setattr(wine, "WINE", False)
    assert wine.host_path(raw) == Path(raw)
    monkeypatch.setattr(wine, "WINE", True)
    assert wine.host_path(raw) == Path("/a/b")
    job = dict.fromkeys(("model", "geometry", "folder", "source_dir"), str(tmp_path))
    job.update(simulation_threads=1, roster=[])
    job = wine.wine_job(job)
    assert job["model"] == wine.win(tmp_path) and wine.wine_job(job) == job
    write(tmp_path/"gate1_job.json", job)
    receipt = dict(success=True, sqlite_quick_check="ok", max_mass_residual=0, pending_at_initial_frame=0,
                   exit_errors=0, desired_arrivals=0, simulation_threads=1, public_observation_rows=1)
    monkeypatch.setattr(prefix.urban_gate1, "verify_trial", lambda folder: receipt)
    monkeypatch.setattr(prefix, "public_packet", lambda *a: [("camera", 0)])
    process = dict(threads=1, exit_code=0, other_console_pids_at_start=list(range(23)))
    write(tmp_path/"gate1_process.json", process)
    (tmp_path/"UrbanODLog.txt").write_text("[VERBOSE] Threading disabled.\n")
    assert prefix.verify_prefix(tmp_path, job, 0, {"camera"}) == receipt
    write(tmp_path/"gate1_process.json", dict(process, other_console_pids_at_start=list(range(24))))
    with pytest.raises(ValueError):
        prefix.verify_prefix(tmp_path, job, 0, {"camera"})


def test_linux_collect_and_resume(tmp_path, monkeypatch):
    actions = ["u0", "a", "b", "c", "d", "e"]
    row = dict(id="h", history={"id": "h"}, streams={"label_certification": [123]})
    scene = dict(simulation_threads=1, control_assumptions={"control_duration_s": 30},
                 actions=[dict(id=a) for a in actions])
    reg = dict(track_a=[row], scene=scene, layout={}, capacity={}, scoring={}, sources={}, resident_placement=None,
               protocol=dict(pool_size=4, retain_transient_native=False),
               preset=dict(histories_file="h", certification_orders=1))
    waves, calls = [], []

    def pool(workers, function, tasks):
        waves.append((workers, len(tasks)))
        with ThreadPoolExecutor(max_workers=workers) as executor:
            list(executor.map(function, tasks))

    def branch(folder, job, worker):
        calls.append(folder)
        write(folder/"gate1_job.json", job)
        write(folder/"gate1_process.json", dict(threads=1, exit_code=0, other_console_pids_at_start=list(range(23))))
        write(folder/"gate1_launch.json", {})
        write(folder/"gate1_files.json", {})
        write(folder/"gate1_receipt.json", dict(job, success=True, sqlite_quick_check="ok", max_mass_residual=0, exit_errors=0))

    def score(folder, inputs, history, seed, source):
        fact = dict(space_safe=True, J_person_s=100, physical_effect=True, safety=dict(worst=None, complete=True),
                    facility_summary=[facility()], control_checks={"check": True},
                    initial_residents_unplaced_at_issue=0, max_mass_residual=0)
        return dict(paired_preissue=True, actions=dict.fromkeys(actions, fact),
                    native_sources={a: bank.scoring._sealed_input(folder, "h", seed, a) for a in actions})

    monkeypatch.setattr(bank, "sys", SimpleNamespace(platform="linux"))
    monkeypatch.setattr(wine, "run_pool", pool)
    monkeypatch.setattr(wine, "run_branch", branch)
    monkeypatch.setattr(bank, "_pool", lambda *a: {"worlds": [{"state": {"i": i}} for i in range(4)]})
    monkeypatch.setattr(controls, "branch_job", lambda *a: dict(history_id="h", seed=123, simulation_threads=1,
                                                               control_duration_s=30, roster_sha256="same"))
    monkeypatch.setattr(bank.urban_gate1, "verify_trial", lambda f: read(f/"gate1_receipt.json"))
    monkeypatch.setattr(bank.scoring, "_score_group", score)
    for _ in range(2):
        assert bank._collect(ROOT, tmp_path, reg, 24) == 4
    assert waves == [(24, 1), (24, 24), (24, 1)] and len(set(calls)) == len(calls) == 24
    assert not list((tmp_path/"n").rglob("owner.json"))
    paths = list((tmp_path/"scores").rglob("w*.json"))
    assert len(paths) == 4
    binding = read(paths[0])["binding"]
    bank._read_score(paths[0], binding, actions, expected_threads=1)
    with pytest.raises(ValueError):
        bank._read_score(paths[0], binding, actions, expected_threads=1, expected_max_workers=23)


def test_one_thread_scoring_and_pilot(tmp_path, monkeypatch):
    scoring = bank.scoring
    branch = scoring.native_path(tmp_path, "h", 42, "u0")
    action = dict(id="u0", mechanisms=[])
    geometry = tmp_path/"geometry.json"
    write(geometry, {})
    scene = dict(actions=[action], simulation_threads=1, model_sha256="model", geometry_sha256=wine.sha(geometry),
                 observations={"public_sensors": []}, evaluation_window=dict(after_issue_s=1, terminal_unserved_weight_s=1))
    write(branch/"gate1_job.json", dict(action=action, control_layout={}, model_sha256="model",
          geometry_sha256=wine.sha(geometry), geometry=str(geometry), duration_frames=10, issue_frame=5, fps=5,
          issue_anchored_resident_dwell=True, use_legal_rerouting="graph", use_gate_fifo=False, closed_links=[]))
    write(branch/"observations.json", {})
    write(branch/"gate1_process.json", dict(threads=1, started_unix_ns=1, finished_unix_ns=2,
          exit_code=0, other_console_pids_at_start=list(range(23))))
    (branch/"UrbanODLog.txt").write_text("[VERBOSE] Threading disabled.\n")
    for name in ("gate1_files.json", "gate1_launch.json"):
        write(branch/name, {})
    act = dict(borrowed_lane=dict(entry_outside_window=0, occupancy_at_end=0, used_floor=0),
               route_entries=[], approach_diversions=None, wave=None, forbidden_new_entries=[], state_errors=[])
    receipt = dict(history_id="h", seed=42, roster_sha256=digest([]), desired_arrivals=0, departed=0,
                   simulation_threads=1, public_observation_sha256=digest({}), preissue_state_sha256="same",
                   sqlite_quick_check="ok", success=True, max_mass_residual=0, exit_errors=0, pending_outside=0, actuation=act)
    write(branch/"gate1_receipt.json", receipt)
    monkeypatch.setattr(controls, "source_ledger", lambda *a: (set(), set(), 0))
    monkeypatch.setattr(controls, "verify_trial", lambda *a: receipt)
    assert controls.verify_pilot(branch.parent, [action], threads=1)["simulation_threads"] == 1
    monkeypatch.setattr(scoring, "build_roster", lambda *a, **kw: [])
    monkeypatch.setattr(scoring.urban_gate2_reversal, "public_packet", lambda *a: None)
    monkeypatch.setattr(scoring.urban_gate2_replay, "registered_grids", lambda *a: {})
    monkeypatch.setattr(scoring.capacity_replay, "_regions", lambda *a: ({}, {}))
    monkeypatch.setattr(scoring.capacity_replay, "_physical_replay", lambda *a, **kw: {})
    monkeypatch.setattr(scoring.urban_route_construction, "_read_measurement",
                        lambda *a: dict(unserved_at_end=0, initial_residents_unplaced_at_issue=0))
    monkeypatch.setattr(scoring.urban_gate2_reversal, "cost_row", lambda *a: Counter())
    inputs = (scene, {"issue_s": 1}, None, {}, dict(rolling_flow={}, queue_storage={}),
              {"h": {"state": {}}}, {"scoring": {"walking_reference_m_s": 1}})
    assert scoring._score_group(tmp_path, inputs, {"id": "h"}, 42, {})["paired_preissue"]


def test_wine_receipt_with_mock_process(tmp_path, monkeypatch):
    monkeypatch.setenv("MM_WINE", "fake-wine")
    monkeypatch.setenv("MM_CONSOLE", "fake-console")
    monkeypatch.setattr(wine, "_live", lambda: list(range(23)))
    monkeypatch.setattr(wine._worker, "cpu", 41, raising=False)
    monkeypatch.setattr(wine.resident_placement, "audit", lambda *a: {"quality_passed": True})
    (tmp_path/"partial").write_text("old")

    def fake(cmd, **kw):
        assert cmd[:3] == ["taskset", "-c", "41"] and cmd[-2:] == ["--threads", "1"]
        assert kw["env"][wine.urban_gate1.ENVIRONMENT_KEY] == wine.win(tmp_path/"gate1_job.json")
        for f in (*wine.urban_gate1.PRODUCTS, "UrbanODLog.txt"):
            (tmp_path/f).write_text("mock")
        write(tmp_path/"gate1_receipt.json", dict(simulation_threads=1, success=True, roster_sha256=digest([]),
                                                 native_database_sha256=wine.sha(tmp_path/"people.mmdb")))
        return SimpleNamespace(pid=123)

    monkeypatch.setattr(wine, "subprocess", SimpleNamespace(Popen=fake, STDOUT=-2))
    monkeypatch.setattr(wine, "wait_console", lambda process, cpu: (0, {"last_mask": [cpu]}))
    job = dict(simulation_threads=1, model=str(tmp_path/"model"), roster=[], resident_plan={})
    assert wine.run_branch(tmp_path, job, tmp_path/"worker")["success"]
    assert "resident_start.json" in read(tmp_path/"gate1_launch.json")
    assert list(tmp_path.glob("interrupted_*/partial"))
    assert read(tmp_path/"gate1_process.json")["affinity"]["last_mask"] == [41]


def test_pair_regime_execution_and_confirmation(tmp_path):
    from crowd_control_agent.methods.assessment.paper_b_v2.decision import decision

    _build_synthetic_multi_order_bank(tmp_path)
    adapter = _SyntheticMultiAdapter()
    adapter.verifiable_features = ("queue",)
    histories, _ = multi.load_multi_order_bank(tmp_path, adapter, task_loader=_synthetic_task_loader)
    h = histories[1]
    orders = [{w: dict(arms, u2=arms["u0"]) for w, arms in order.items()} for order in h.outcomes]
    h = multi._history(h.task, h.bank, tuple(range(5)), orders + [orders[0], orders[0]], {})
    result = decision("test", regime="II", thresholds=dict(action="u1a", thresholds={"queue": (15, 85)}),
                      diagnostics={"confirmation_checks": [dict(world=3, action="u1a", passed=True)]})
    evaluator = multi.ExecutedPolicyEvaluator(adapter)
    mixed = evaluator.evaluate(h, (0, 1), "mixed", result)
    safe = evaluator.evaluate(h, (3, 4), "safe", result)
    assert safe["regime"] == mixed["eval_order_regime"] == "II" and safe["eval_order_regime"] == "I"
    assert evaluator.summarize([mixed, safe])["ii_folds"] == 1
    assert evaluator.summarize([mixed, safe], "regime")["ii_folds"] == 2
    for name in ("nominal", "guaranteed", "possible"):
        assert mixed["executed_policy"][name]["adverse_triggers"] == 1
        assert len(mixed["executed_policy"][name]["triggered"]) == 8
    audit = multi._confirmation_audit({"Ours@12": [mixed, safe]}, {h.task.history_id: h})
    assert audit["Ours@12"]["missed_unsafe_after_confirm"] == 1
    check, = mixed["decision"]["diagnostics"]["confirmation_checks"]
    assert check["eval_safe"] is False and check["eval_unsafe_rate"] == .5


def test_wine_cpu_slots(monkeypatch):
    from contextlib import nullcontext
    from threading import Barrier

    monkeypatch.setattr(wine, "os", SimpleNamespace(sched_getaffinity=lambda pid: set(range(64))))
    monkeypatch.setattr(wine, "exclusive", lambda path: nullcontext())
    monkeypatch.setattr(wine, "_live", lambda: [])
    cpus, barrier = [], Barrier(24, timeout=10)

    def observe(_):
        cpus.append(wine._worker.cpu)
        barrier.wait()

    wine.run_pool(24, observe, range(24))
    assert sorted(cpus) == list(range(40, 64))
    with pytest.raises(ValueError):
        wine.run_pool(25, observe, [])
    monkeypatch.setattr(wine, "_live", lambda: [1])
    with pytest.raises(RuntimeError):
        wine.run_pool(1, observe, [])
