"""Offline Phase 3 integration checks. No MassMotion or torch process required."""

import gzip
import json
import pickle
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path
from threading import Barrier, Event, get_ident
from types import SimpleNamespace

import pytest

from crowd_control_agent.cli import main
from crowd_control_agent.experiments.track_a import common
from crowd_control_agent.experiments.track_a import fuzimiao as f
from crowd_control_agent.experiments.track_a import fuzimiao_phase3 as p
from crowd_control_agent.experiments.track_a import phase3_core as core
from crowd_control_agent.methods.assessment.paper_b_v2.query_ledger import (
    PricedQueryLedger,
)
from crowd_control_agent.provenance import digest, read, sha, write

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config/experiments/fuzimiao"
SCENE = read(CONFIG / "scene_track_a_v1.json")
PROTOCOL = read(CONFIG / "protocol_track_a_v1.json")
HISTORIES = read(CONFIG / "histories_track_a_v1.json")["histories"]
VALIDATION = [h for h in HISTORIES if h["split"] == "validation"]


@pytest.mark.parametrize("effective", [True, False])
def test_baseline_is_never_effective_in_archive_or_cache(effective):
    archive = {
        "scores": {"u0": dict(J=100.0, effective=True), "u1": dict(J=90.0, effective=effective)},
        "signed_margin": {"u0": 0.0, "u1": 0.0},
        "facility_margins": {"u0": {}, "u1": {}},
        "facility_summaries": {"u0": {}, "u1": {}},
    }
    assert core.outcome(archive, "u0").effective is False
    assert archive["scores"]["u0"]["effective"] is True
    assert core.outcome(archive, "u1").effective is effective

    cell = dict(action="u0", score=dict(J=100.0, effective=True), signed_margin=0.0,
                facility_margins={}, facility_summaries={})
    assert core.cache_result(cell).effective is False
    assert cell["score"]["effective"] is True
    intervention = dict(cell, action="u2", score=dict(J=90.0, effective=effective))
    assert core.cache_result(intervention).effective is effective


def _branch(folder, *, live=1, outside=0, edge="wende_n_mouth", terminal_object=None, activity="travel", fault=None):
    frames, fps = 130, 2
    n = max(1, live + outside)
    roster = [dict(initial=False, origin="a", destination="b", arrival_frame=2) for _ in range(n)]
    shared = dict(seed=1, simulation_threads=8, population_sha256=digest(roster),
                  formal_benchmark_allowed=False, included_in_main_denominator=False)
    job = dict(**shared, frames=frames, fps=fps, issue_frame=5, stop_frame=90,
               action=dict(id="u0", mechanisms=[]), endpoints={edge: dict(nodes=["a", "b"])},
               population=dict(roster=roster, resident_release_frames={}))
    born = n - outside
    events = ["frame,roster_index,event,from,to"]
    events.extend(f"3,{i},enter,a,floor_a" for i in range(born))
    events.extend(f"4,{i},transition,floor_a,route_{edge}" for i in range(born))
    events.extend(f"100,{i},exit,floor_b,b" for i in range(live, born))
    (folder / "events.csv").write_text("\n".join(events))
    with (folder / "ledger.csv").open("w") as ledger, gzip.open(folder / "trajectories.csv.gz", "wt") as tracks:
        ledger.write("frame,wanted,born,exited,errors,outside,live,dwelling,waiting,residual\n")
        tracks.write("frame,roster_index,x_m,y_m,z_m,speed_m_s,object,activity,approach\n")
        for t in range(1, frames + 1):
            wanted = n if t >= 3 else 0
            admitted = born if t >= 3 else 0
            exited = born - live if t >= 100 else 0
            ledger.write(f"{t},{wanted},{admitted},{exited},0,{wanted-admitted},{admitted-exited},0,0,0\n")
            for i in range(admitted - exited):
                if fault == "missing" and t == frames:
                    continue
                obj = "floor_wende_top" if t == 3 else "route_" + edge
                if terminal_object is not None and t >= 11:
                    obj = terminal_object
                if fault == "switch" and t == 50:
                    obj = "route_wende_deck_n"
                state = "controlled_queue" if fault == "mixed_activity" and t == 50 else activity
                x = -142.1 if t <= 10 or (fault == "moving" and t == 11) else -142.1183
                tracks.write(f"{t},{i},{x},-93.6725,0,0,{obj},{state},r\n")
    for name in ("people.mmdb", "observations.json", "verification.json"):
        (folder / name).touch()
    files = {name: sha(folder / name) for name in f.PRODUCTS}
    native = dict(**shared, success=True, action="u0", desired_arrivals=n, born=born, departed=born-live,
                  pending_outside=outside, native_database_sha256=files["people.mmdb"],
                  public_observation_sha256=files["observations.json"], active_diverted_entries={},
                  max_mass_residual=0, exit_errors=0, route_audit_errors=0, pending_at_initial_frame=0,
                  actuation=dict(state_errors=0, forbidden_entries=0, unauthorized_wave_entries=0,
                                 wave_red_phase_entries=0, route_entries={edge + ":a_to_b": born}))
    write(folder / "gate1_job.json", job)
    write(folder / "gate1_process.json", {"threads": 8})
    write(folder / "gate1_receipt.json", native)
    files["gate1_receipt.json"] = sha(folder / "gate1_receipt.json")
    write(folder / "gate1_files.json", files)
    return job, read(CONFIG / "cap_b3.json")


def test_completed_replay_skips_pin_audit(tmp_path, monkeypatch):
    job, cap = _branch(tmp_path, live=0)
    monkeypatch.setattr(f, "_audit_static_navmesh_pins", lambda *args: pytest.fail("unexpected pin scan"))
    score, receipt, rows, audit = f.replay_track_a_branch(tmp_path, job, cap)
    assert score == dict(margin=0, J=49.0, effective=True)
    assert receipt["job_sha256"] == digest(job)
    assert rows and all(not row["exceedance"] for row in rows)
    assert audit["trip_person_s"] == 49 and audit["terminal_unserved"] == 0
    assert "static_navmesh_pins" not in audit


@pytest.mark.parametrize("edge,expected_object", [
    ("wende_n_mouth", "route_wende_n_mouth"),
    ("wende_deck_n", "route_wende_deck_n"),
    ("gongyuan_weststreet_mid", "floor_square_inner"),
])
def test_static_navmesh_pin_charged_to_horizon(tmp_path, edge, expected_object):
    job, cap = _branch(tmp_path, edge=edge, terminal_object=expected_object)
    score, _, _, audit = f.replay_track_a_branch(tmp_path, job, cap)
    assert audit["trip_person_s"] == (job["frames"] - 2) / job["fps"]
    assert score["J"] == audit["total_cost_person_s"] == audit["trip_person_s"] + cap["terminal_weight_s"]
    assert audit["terminal_unserved"] == 1
    assert audit["static_navmesh_pins"] == [
        dict(roster_index=0, object=expected_object, xy=[-142.1183, -93.6725], stationary_tail_frames=120)
    ]


@pytest.mark.parametrize("kwargs", [
    {"fault": "moving"}, {"fault": "missing"}, {"fault": "switch"}, {"fault": "mixed_activity"},
    {"activity": "controlled_queue"}, {"activity": "voluntary_dwell", "terminal_object": "floor_square_inner"},
    {"terminal_object": "portal_x"}, {"terminal_object": ""},
    {"live": 0, "outside": 1}, {"live": 2}, {"live": 4},
])
def test_reject_unverified_unfinished_trips(tmp_path, kwargs):
    job, cap = _branch(tmp_path, **kwargs)
    with pytest.raises(ValueError, match="Unfinished trips at"):
        f.replay_track_a_branch(tmp_path, job, cap)


@pytest.mark.parametrize(
    "name", ("cal", "val_truth", "val", "cal_models", "val_search", "val_b5", "val_fill", "gate5")
)
def test_plan(name, capsys, tmp_path):
    main(["plan", "--workspace", str(ROOT), "--preset", "fzm_ta_" + name, "--out", str(tmp_path)])
    result = json.loads(capsys.readouterr().out)
    assert result["longest_mmdb_path"] < 185
    if name == "val_truth":
        assert result["total_branches"] == 720
    if name == "val_search":
        assert result["tasks"] == 48 and len(result["methods"]) == 19


def test_wine_path(tmp_path, monkeypatch):
    path = tmp_path / ("x" * (183 - len(str(tmp_path.resolve())) - 1))
    monkeypatch.setattr(sys, "platform", "linux")
    with pytest.raises(ValueError, match="185"):
        common.check_mmdb_paths([path])


def test_draw_and_freeze():
    for h in VALIDATION:
        state = f.hidden_truth_state(h, PROTOCOL)
        assert state == f.hidden_truth_state(h, PROTOCOL)
        assert state != f.hidden_truth_state(h, PROTOCOL, mode="nominal")
        domain = common.forecast_domain_filtered(PROTOCOL["feature_bounds"], h["demand"]["future_forecast"])
        assert all(lo <= state[k] <= hi for k, (lo, hi) in domain.items())
        assert state[f.FEATURES[0]].is_integer()
    assert sha(ROOT / p.FREEZE) == "21bb7728e2b52ed0a44e2e5d9e376a2a3247dae15aa9739a7b38a4e3a9d9d1a4"
    suite = p.load_frozen_method_suite(ROOT, p.FREEZE)
    assert next(s[2] for s in suite if s[0] == p.PRIMARY) == read(ROOT / p.FREEZE)["primary_method"]["settings"]
    with pytest.raises(ValueError, match="SHA-256"):
        p.load_frozen_method_suite(ROOT, p.FREEZE, expected_freeze_sha256="bad")


def pool_doc(h, size):
    domain = common.forecast_domain_filtered(PROTOCOL["feature_bounds"], h["demand"]["future_forecast"])

    def worlds(reverse):
        return [
            {
                "state": {k: lo + (hi - lo) * (i + 1) / (size + 1) for k, (lo, hi) in domain.items()},
                "distance": abs(i - 1),
            }
            for i in (reversed(range(size)) if reverse else range(size))
        ]

    sample = {"camera": "west", "observed_at": 280, "available_at": 290, "occupancy_people": 7}
    return {
        "history_id": h["id"],
        "split": h["split"],
        "source_stratum": "low",
        "truth_state_sha256": digest(f.hidden_truth_state(h, PROTOCOL)),
        "calibration": {"feature_bounds": domain},
        "pool": {"worlds": worlds(False)},
        "pool_clean": {"worlds": worlds(True)},
        "released_samples": [sample],
        "released_samples_clean": [dict(sample, occupancy_people=5)],
    }


@pytest.fixture
def ctx(tmp_path):
    adapter = p.FuzimiaoSceneAdapter(ROOT, scene_id=SCENE["id"])
    preset = read(ROOT / "config/experiments/presets/fzm_ta_val_search.json")
    bank = tmp_path / "val"
    preset.update(
        val_bank_archive=str(bank),
        budgets=[32, 12],
        b1_calibration=str(tmp_path / "b1.json"),
        b5_checkpoint=str(tmp_path / "b5.pt"),
        truth_archive=str(tmp_path / "vault"),
        search_archive=str(tmp_path / "search"),
        primary_budget=32,
        bootstrap_seed=20261215,
        bootstrap_resamples=100,
        allow_non_linux_for_test=True,
        include_b5_proxy=True,
    )
    write(
        tmp_path / "b1.json",
        {
            "scene_id": adapter.scene_id,
            "actions": adapter.actions,
            "scales": {},
            "bands": {},
            "history_ids": ["fzm1-c01"],
        },
    )
    (tmp_path / "b5.pt").write_bytes(b"stub")
    for h in VALIDATION[:2]:
        write(bank / "pools" / (h["id"] + ".json"), pool_doc(h, 4))
    return p.Stage(
        ROOT,
        tmp_path / "search",
        preset,
        SCENE,
        dict(PROTOCOL, pool_size=4),
        {h["id"]: h for h in VALIDATION[:2]},
        {},
        {},
        2,
        1 if sys.platform == "linux" else f.THREADS,
        adapter,
    )


class Worker:
    def __init__(self):
        self.runtime = {}

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def request(self, op, **kw):
        if op == "load":
            return {
                "metadata": {
                    "split": "calibration",
                    "calibration_histories": [],
                    "training_runs": 1200,
                    "training_runs_sha256": "stub",
                },
                "training_runtime": {},
            }
        if op == "predict":
            n = len(kw["features"]) // 6
            return {
                "mean": [[[-0.2, 90.0, 1.0]] * 6] * n,
                "std": [[[0.0, 0.0, 0.0]] * 6] * n,
                "delta_mean": [[-20.0] * 6] * n,
                "delta_std": [[0.0] * 6] * n,
            }
        assert op == "update"


@pytest.mark.parametrize("enabled", (True, False))
def test_confirmation(ctx, enabled, monkeypatch):
    monkeypatch.setattr(p.deep_ens, "_AlphaposeWorker", Worker)
    task = replace(next(iter(ctx.tasks(ctx.path("val_bank_archive")).values())), budget=16)
    ledger = PricedQueryLedger(task, lambda h, w, a, s: p.BranchOutcome(-0.2, 110.0 if a == "u0" else 90.0, True))
    model = p.methods.B5PretrainedDeepEns(ctx.path("b5_checkpoint"), enable_confirmation=enabled)
    d = model(task, ctx.adapter, ledger)
    assert d.diagnostics["independent_confirmation"] is enabled
    if enabled:
        split = p.methods.split_online(task, baseline_fallback=True)
        assert set(split.search).isdisjoint(split.confirmation)
        assert all(r["seed"] in split.search for r in d.diagnostics["search_trace"])
        assert 0 < d.diagnostics["confirmation_queries"] <= split.confirmation_budget
        assert sum(r.charged for r in ledger.call_log if r.key[2] in split.search) <= split.search_budget
        assert any(r.key[2] in split.confirmation for r in ledger.call_log)
    else:
        assert "enable_confirmation" not in d.diagnostics and d.queries_used == 16
    for changes in (
        {"k_cert": 1},
        {"confirmation_reps": True},
        {"reserve_fraction": 1},
        {"enable_confirmation": 1},
    ):
        with pytest.raises(ValueError):
            replace(model, **changes)(task, ctx.adapter, ledger)


def fake_job(self, hid, state, seed, aid):
    return {"action": {"id": aid}, "seed": seed, "population_sha256": digest([hid, state, seed])}


def replay(folder, job, cap):
    ai = int(job["action"]["id"][1])
    bad = ai == 5
    rows = [
        {
            "facility": k,
            "metric": m,
            "threshold": 10.0,
            "value": 11.0 if bad else 5.0 + ai,
            "exceedance": bad,
            "first_exceed_s": 2.0 if bad else None,
            "max_continuous_s": float(bad),
            "cumulative_s": float(bad),
            "phase": "pre_control" if bad else "none",
            "grid_complete": True,
        }
        for k, m in p.facility_menu(cap)
    ]
    threads = 1 if sys.platform == "linux" else f.THREADS
    receipt = {
        "process": {
            "started_unix_ns": 0,
            "finished_unix_ns": 10**9,
            "threads": threads,
            "exit_code": 0,
            "affinity": {},
        },
        "receipt": {
            "seed": job["seed"],
            "action": job["action"]["id"],
            "success": True,
            "simulation_threads": threads,
            "formal_benchmark_allowed": True,
            "population_sha256": job["population_sha256"],
        },
    }
    return {"margin": int(bad), "J": 110.0 - 5 * ai, "effective": True}, receipt, rows, {}


@pytest.fixture
def native(monkeypatch):
    calls = Counter()
    monkeypatch.setattr(p.Stage, "job", fake_job)
    monkeypatch.setattr(p.Stage, "batch", lambda self, jobs: [replay(d, j, self.adapter.capacity) for d, j in jobs])
    monkeypatch.setattr(p, "native_executor", lambda n: ThreadPoolExecutor(max_workers=n))
    monkeypatch.setattr(f, "replay_track_a_branch", replay)
    monkeypatch.setattr(p.deep_ens, "_AlphaposeWorker", Worker)

    def run(folder, *args):
        calls[folder] += 1

    monkeypatch.setattr(f.massmotion, "run_native_job", run)
    monkeypatch.setattr(p.fuzimiao_wine, "run_native", run)
    return calls


def test_ground_truth_batch_resume(ctx, native, monkeypatch, capsys):
    ctx = replace(ctx, workers=12, preset=dict(ctx.preset, truth_state_mode="drawn_in_forecast"))
    calls = []
    batch = p.Stage.batch

    def record(self, jobs):
        calls.append(Counter((folder.parent.parent.name, folder.parent.name) for folder, _ in jobs))
        return batch(self, jobs)

    monkeypatch.setattr(p.Stage, "batch", record)
    report = p.ground_truth(ctx)
    assert all(len(call) == 2 and sum(call.values()) == 12 for call in calls)
    calls.clear()
    capsys.readouterr()
    missing = [(hid, f"o{i}") for i, hid in enumerate(ctx.histories)]
    for hid, order in missing:
        (ctx.out / "truth_scores" / hid / f"{order}.json").unlink()
    assert p.ground_truth(ctx) == report
    assert calls == [Counter({key: 6 for key in missing})]
    assert "=== TRACK_A_TRUTH_BATCH done=2/2 ===" in capsys.readouterr().err


@pytest.mark.parametrize("fail", [False, True])
def test_split_cache_releases_slot_and_shares_future(ctx, native, monkeypatch, fail):
    tasks = ctx.tasks(ctx.path("val_bank_archive"))
    task = next(iter(tasks.values()))
    key = ("n00", task.history_id, 1, "u1", task.search_seeds[0])
    other = (*key[:3], "u2", key[4])
    blocked, release, waiting, second = Event(), Event(), Event(), Event()
    calls = Counter()

    def run(ctx, folder, job):
        calls["native", folder] += 1
        if folder == ctx.temp(other):
            second.set()
        return get_ident()

    def delayed(folder, job, capacity):
        if folder == ctx.temp(key):
            blocked.set()
            assert release.wait(10)
        return replay(folder, job, capacity)

    def make_task(ctx, folder, job, native_thread):
        assert get_ident() != native_thread
        calls["task", folder] += 1
        if fail and folder == ctx.temp(key):
            blocked.set()
            assert release.wait(10)
            raise RuntimeError("replay preparation failed")
        return delayed, (folder, job, ctx.adapter.capacity)

    ctx.driver = replace(ctx.driver, run_native=run, replay_task=make_task)
    with ThreadPoolExecutor(1) as pool, ThreadPoolExecutor(1) as replays, ThreadPoolExecutor(3) as callers:
        backend = p.DiskCachedNativeBackend(ctx, tasks, pool, replay_executor=replays)
        first = callers.submit(backend.get, key)
        try:
            assert blocked.wait(10)
            shared = backend.inflight[key]
            result = shared.result

            def wait_for_owner():
                waiting.set()
                return result()

            monkeypatch.setattr(shared, "result", wait_for_owner)
            duplicate = callers.submit(backend.get, key)
            assert waiting.wait(10)
            independent = callers.submit(backend.get, other)
            assert second.wait(10)
        finally:
            release.set()
        independent.result()
        if fail:
            for request in (first, duplicate):
                with pytest.raises(RuntimeError, match="replay preparation failed"):
                    request.result()
            assert key not in backend.memory
        else:
            assert first.result() is duplicate.result() is backend.memory[key]
        assert not backend.inflight
        assert calls["native", ctx.temp(key)] == calls["task", ctx.temp(key)] == 1


def test_linux_replay_affinity(ctx, monkeypatch):
    pinned = []
    monkeypatch.setattr(p.core, "sys", SimpleNamespace(platform="linux"))
    monkeypatch.setattr(p.core, "os", SimpleNamespace(
        sched_getaffinity=lambda pid: set(range(64)),
        sched_setaffinity=lambda pid, cpus: pinned.append((pid, cpus)),
    ))
    monkeypatch.setattr(p.core, "ProcessPoolExecutor", lambda **kwargs: p.core.nullcontext(kwargs))
    with p.core._replay_pool(ctx) as disabled:
        assert disabled is None
    with p.core._replay_pool(replace(ctx, workers=48)) as config:
        assert config["max_workers"] == 16
        assert config["mp_context"].get_start_method() == "spawn"
        config["initializer"](*config["initargs"])
        assert pinned == [(0, tuple(range(16)))]


def test_online_runs_methods_concurrently_for_one_history(ctx, native, monkeypatch):
    ctx.histories = dict(list(ctx.histories.items())[:1])
    ctx.preset["noise_tracks"] = [0.0]
    tasks = ctx.tasks(ctx.path("val_bank_archive"))
    suite = [spec for spec in ctx.suite() if spec[0] in ("B3", "B4")]
    assert len(tasks) == 1 and len(suite) == 2
    ctx.suite = lambda: suite
    barrier = Barrier(2, timeout=10)
    run_decision = p.core.run_decision

    def synchronized(ctx, backend, tag, task, spec, budget, worker):
        if budget == spec[-1][0]:
            barrier.wait()
        return run_decision(ctx, backend, tag, task, spec, budget, worker)

    monkeypatch.setattr(p.core, "run_decision", synchronized)
    assert len(p.online(ctx, tasks)["seals"]) == 2


def test_online_split_reuses_cells_and_seals(ctx, native, monkeypatch):
    tasks = ctx.tasks(ctx.path("val_bank_archive"))
    suite = [spec for spec in ctx.suite() if spec[0] == "B3"]
    assert suite
    ctx.suite = lambda: suite
    first = p.online(ctx, tasks)
    assert first["new_branches"] > 0
    for tag in ctx.tracks:
        decisions = read(p.core.seal_path(ctx.out, tag, "B3"))["decisions"]
        assert [(r["history_id"], r["budget"]) for r in decisions] == [
            (hid, budget) for hid in ctx.histories for budget in suite[0][-1]
        ]
    monkeypatch.setattr(p.core, "_replay_pool", lambda ctx: p.replay_executor(1))
    second = p.online(ctx, dict(reversed(tasks.items())))
    assert second["new_branches"] == 0
    assert second["seals"] == first["seals"]


def test_spawned_cache_matches_inline_bytes(ctx, native):
    tasks = ctx.tasks(ctx.path("val_bank_archive"))
    task = next(iter(tasks.values()))
    key = ("n00", task.history_id, 1, "u1", task.search_seeds[0])
    inline = replace(ctx, out=ctx.out.parent / "inline")
    fn, args = ctx.driver.replay_task(ctx, ctx.temp(key), {}, None)
    assert callable(ctx.driver.run_native)
    pickle.dumps((fn, args))
    with p.replay_executor(1) as replays, ThreadPoolExecutor(1) as pool:
        expected = p.DiskCachedNativeBackend(inline, tasks, pool).get(key)
        backend = p.DiskCachedNativeBackend(ctx, tasks, pool, replay_executor=replays)
        assert backend.get(key) == expected
        assert p.cell_path(ctx.out, key).read_bytes() == p.cell_path(inline.out, key).read_bytes()
        cached = p.DiskCachedNativeBackend(inline, tasks, pool, replay_executor=replays)
        assert cached.get(key) == expected and cached.created == 0


def test_cache_concurrency_and_misses(ctx, native):
    tasks = ctx.tasks(ctx.path("val_bank_archive"))
    task = next(iter(tasks.values()))
    key = ("n00", task.history_id, 1, "u1", task.search_seeds[0])
    with ThreadPoolExecutor(2) as pool, ThreadPoolExecutor(12) as callers:
        backend = p.DiskCachedNativeBackend(ctx, tasks, pool)
        rows = list(callers.map(backend.get, [key] * 30))
        assert all(r == rows[0] for r in rows) and sum(native.values()) == 1
        with pytest.raises(ValueError):
            backend.get((*key[:-1], task.certification_seeds[0]))
    b5 = replace(ctx, preset=dict(ctx.preset, stage_mode="track_a_b5_eval"))
    result = p.online(b5, tasks)
    assert result["status"] == "cache_misses" and result["missing_count"] >= 4
    assert sum(native.values()) == 1 and not (ctx.out / "seals").exists()
    ctx.preset["missing_cells_file"] = result["missing_cells_file"]
    assert p.fill(ctx, tasks)["filled"] == result["missing_count"]
    assert p.fill(ctx, tasks)["filled"] == 0


def test_online_and_gate5(ctx, native):
    bank = ctx.path("val_bank_archive")
    tasks = ctx.tasks(bank)
    result = p.online(ctx, tasks)
    assert all(v == 1 for v in native.values())
    assert result["unique_cached_branches"] == len(native) < sum(result["queries"].values())
    for path in (ctx.out / "seals").rglob("*.seal.json"):
        doc = p.checked(read(path), "seal_sha256")
        for row in doc["decisions"]:
            assert row["eval_order_leaks"] == row["cert_order_leaks"] == 0
            assert all(s in ctx.histories[row["history_id"]]["search_seeds"] for w, a, s in row["paid_keys"])
    backend = p.DiskCachedNativeBackend(ctx, tasks, None)
    for (tag, hid), task in tasks.items():
        for w in task.pool:
            for a in task.actions:
                key = tag, hid, w.world_id, a, task.search_seeds[0]
                if not backend.load(key):
                    backend.run_cell(key)
    b5 = replace(ctx, preset=dict(ctx.preset, stage_mode="track_a_b5_eval"))
    for _ in range(32):
        result = p.online(b5, tasks)
        if "missing_count" not in result:
            break
        ctx.preset["missing_cells_file"] = result["missing_cells_file"]
        p.fill(ctx, tasks)
    assert "missing_count" not in result
    ctx.preset.update(truth_state_mode="drawn_in_forecast")
    truth = replace(ctx, out=ctx.path("truth_archive"))
    p.ground_truth(truth)
    report = dict(
        **ctx.prov,
        truth_state_mode="drawn_in_forecast",
        seed_stream="label_certification",
        orders=3,
        lossless_monotone_pruning=True,
        results={},
    )
    for hid, h in ctx.histories.items():
        task = tasks["n15", hid]
        observed = {}
        for oi, seed in enumerate(h["label_certification_seeds"][:3]):
            for w in task.pool:
                doc = {
                    "platform": sys.platform,
                    "simulation_threads": ctx.threads,
                    "seed": seed,
                    "history_id": hid,
                    "world_index": w.world_id,
                    "state": dict(w.features),
                    "order_index": oi,
                    "scores": {},
                    "signed_margin": {},
                    "receipts": {},
                    "facility_summaries": {},
                }
                for a in task.actions:
                    if oi and a == "u5":
                        continue
                    score, receipt, records, _ = replay(
                        None, fake_job(ctx, hid, w.world_id, seed, a), ctx.adapter.capacity
                    )
                    doc["receipts"][a] = receipt
                    doc["facility_summaries"][a] = records
                    observed.setdefault((w.world_id, a), {})[seed] = score
                    doc["scores"][a] = score
                    p.add_signed(doc, a, score, records, ctx.adapter)
                write(bank / "scores" / hid / f"o{oi}" / f"w{w.world_id}.json", doc)
        panel, ledger = f.mcert.aggregate_pruned_panel(
            range(len(task.pool)), task.actions, h["label_certification_seeds"][:3], observed
        )
        cls = f.classify_bank_panel(panel, task, ctx.adapter)
        report["results"][hid] = {"regime": cls["regime"], "classification": cls, "pruning_ledger": ledger}
    p.seal_archive(bank, "track_a_evaluation.json", report, ("pools", "scores", "truth_coverage"))
    gate = replace(
        ctx,
        out=ctx.out.parent / "gate",
        preset=dict(ctx.preset, stage_mode="track_a_gate5_release", cal_models_archive=str(ctx.out.parent)),
    )
    write(ctx.out.parent / "b1_calibration.json", read(ctx.path("b1_calibration")))
    assert p.release(gate, tasks)["status"] == "released"
    doc = p.checked(read(gate.out / "release.json"), "release_sha256")
    assert doc["summaries"]["n00"]["32"]["Omniscient Oracle"]["ranked"] is False
    assert doc["summaries"]["n15"]["12"][p.PRIMARY]["summary"]["tasks"] == 2
    stats = doc["statistics"]["n15"]["B3"]
    assert len(stats["bootstrap"]["RDR_agg"]["ci95"]) == 2
    assert "p_holm" in stats["mcnemar"]["SVR"] and "p_holm" in stats["wilcoxon"]["Regret"]
    for model in ("Macro", "Pure-SK", "PhysRes-SK", "Pretrained-DeepEns"):
        proxy = doc["proxy_fidelity"]["metrics"][model]["24"]
        assert proxy["n_total"] == 48 and proxy["n_critical"] == 16 and "rmse_all" in proxy
    path = p.seal_path(ctx.out, "n00", "B3")
    original = read(path)
    changed = read(path)
    row = changed["decisions"][0]
    row["paid_keys"][0][-1] = ctx.histories[row["history_id"]]["final_evaluation_seeds"][0]
    del changed["seal_sha256"]
    write(path, p.sealed(changed, "seal_sha256"))
    with pytest.raises(ValueError, match="leak"):
        p.release(gate, tasks)
    write(path, original)
    report["platform"] = "different"
    write(bank / "track_a_evaluation.json", report)
    write(bank / "track_a_evaluation.json.sha256", sha(bank / "track_a_evaluation.json"))
    with pytest.raises(ValueError, match="platform"):
        p.release(gate, tasks)


def test_bank_draw_pruning_and_resume(tmp_path, monkeypatch):
    h = VALIDATION[0]
    preset = read(ROOT / "config/experiments/presets/fzm_ta_val.json")
    preset.update(active_histories=[h["id"]], prefix_archive=str(tmp_path / "prefix"))
    cal = {
        "feature_bounds": PROTOCOL["feature_bounds"],
        "observables": [{"channel": "west/4/occupancy_people", "observed_at": 300}],
        "offset": [10],
        "response": [[0.0] * 5],
        "covariance": {"observation": [[100.0]], "simulation": [[1.0]], "discrepancy": [[1.0]]},
    }
    write(
        tmp_path / "prefix/prefix_calibration.json",
        {
            "identifiability_passed": True,
            "calibration": cal,
            "threads": 1 if sys.platform == "linux" else f.THREADS,
        },
    )
    packet = {
        "issue_time": 300,
        "observations": [{"camera": "west", "observed_at": 280, "available_at": 285, "occupancy_people": 10}],
    }
    jobs = []

    def build(root, scene, geometry, layout, history, state, seed, action, **kwargs):
        jobs.append((state, seed, action["id"]))
        return fake_job(None, history["id"], state, seed, action["id"])

    monkeypatch.setattr(f, "build_job", build)
    monkeypatch.setattr(f, "verify_prefix_branch", lambda *args: packet)
    monkeypatch.setattr(f, "_run_jobs", lambda *args, **kwargs: None)
    monkeypatch.setattr(f, "ProcessPoolExecutor", ThreadPoolExecutor)
    monkeypatch.setattr(f, "replay_track_a_branch", replay)
    args = SimpleNamespace(workspace=ROOT, out=tmp_path, stage="run", workers=2)
    report = f.command(args, preset)
    out = tmp_path / preset["id"]
    doc = read(out / "pools" / (h["id"] + ".json"))
    assert "truth_state" not in doc and digest(jobs[0][0]) == doc["truth_state_sha256"]
    assert jobs[0] == (f.hidden_truth_state(h, PROTOCOL), h["history_seed"], "u0")
    assert len(doc["pool_clean"]["worlds"]) == len(doc["pool"]["worlds"]) == 32
    assert read(out / "truth_coverage" / (h["id"] + ".json"))["contains_truth_clean"]
    assert len(jobs) == 1 + 32 * (6 + 5 + 5)
    score = read(out / "scores" / h["id"] / "o0" / "w0.json")
    assert score["signed_margin"]["u0"] == -0.5 and score["scores"]["u0"]["margin"] == 0
    assert report["results"][h["id"]]["pruning_ledger"]["pruned_branches"] == 64
    jobs.clear()
    assert f.command(args, preset) == report and not jobs


def test_calibration_balance(ctx, monkeypatch):
    bank = ctx.out.parent / "cal"
    histories = {h["id"]: h for h in HISTORIES if h["split"] == "calibration"}
    preset = dict(
        ctx.preset, calibration_archive=str(bank), fit_b1=True, train_b5=True, b5_seed=2026, max_training_runs=1200
    )
    ctx = replace(ctx, preset=preset, protocol=PROTOCOL, histories=histories, out=ctx.out.parent / "models")
    for hid, h in histories.items():
        doc = pool_doc(h, 32)
        write(bank / "pools" / (hid + ".json"), doc)
        for wi, w in enumerate(doc["pool"]["worlds"]):
            row = {
                "history_id": hid,
                "split": "calibration",
                "world_index": wi,
                "seed": h["search_seeds"][0],
                "state": w["state"],
                "scores": {},
                "facility_margins": {},
                "signed_margin": {},
                "facility_summaries": {},
            }
            for a in ctx.adapter.actions:
                row["scores"][a] = {"margin": 0, "J": 100.0, "effective": True}
                row["signed_margin"][a] = -0.3
                row["facility_margins"][a] = {"west": -0.3}
                row["facility_summaries"][a] = []
            write(bank / "scores" / hid / "o0" / f"w{wi}.json", row)
    report = {"results": {hid: {} for hid in histories}, "seed_stream": "search", "orders": 1}
    p.seal_archive(bank, "track_a_evaluation.json", report, ("pools", "scores", "truth_coverage"))

    def train(records, checkpoint, **kwargs):
        assert kwargs["max_training_runs"] == 1200 and kwargs["epochs"] == 100
        assert [(r.world_id, r.task.history_id, r.action) for r in records[:1200]] == [
            (wi, hid, a) for wi in range(20) for hid in sorted(histories) for a in ctx.adapter.actions
        ]
        assert all(r.outcome.margin == -0.3 for r in records)
        checkpoint.write_bytes(b"fixture")
        return {"checkpoint_sha256": sha(checkpoint), "max_training_runs": 1200, "seed": 2026}

    monkeypatch.setattr(p.methods, "train_b5_deep_ensemble", train)
    assert p.calibrate(ctx)["calibration_pairs"] == 320
    model = read(ctx.out / "b1_calibration.json")
    assert set(model["history_ids"]) == set(histories)
    assert sha(ctx.out / "b1_calibration.json") == read(ctx.out / "b1_receipt.json")["sha256"]
    assert (
        sha(ctx.out / "b5_fuzimiao_track_a.pt") == read(ctx.out / "b5_training_receipt.json")["checkpoint_sha256"]
    )


def test_wine_executor_uses_reserved_slots(monkeypatch, tmp_path):
    wine = p.fuzimiao_wine
    monkeypatch.setattr(wine.os, "sched_getaffinity", lambda _: set(range(64)), raising=False)
    monkeypatch.setattr(wine, "_live", list)
    monkeypatch.setattr(wine.Path, "home", lambda: tmp_path)
    with wine.wine_executor(2, slot_limit=48) as pool:
        assert pool.submit(lambda: (wine._worker.cpu, wine._worker.slot_limit)).result() == (16, 48)
    with pytest.raises(ValueError), wine.wine_executor(49, slot_limit=49):
        pytest.fail("accepted 49 slots")
    monkeypatch.setattr(wine, "_live", lambda: [1234])
    with pytest.raises(RuntimeError):
        wine.run_pool(1, str, [1])
