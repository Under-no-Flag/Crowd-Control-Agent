"""Offline, paired Track A integration tests with real scene and protocol inputs."""

import json
import pickle
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from contextlib import nullcontext
from dataclasses import replace
from math import isfinite
from pathlib import Path
from threading import Barrier, Event, Lock
from time import sleep
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from crowd_control_agent.cli import main
from crowd_control_agent.experiments.track_a import common, itaewon, lkf
from crowd_control_agent.experiments.track_a import phase3_core as core
from crowd_control_agent.methods.assessment.paper_b_v2.adapters import builtin_registry
from crowd_control_agent.methods.assessment.paper_b_v2.contracts import SceneAdapter
from crowd_control_agent.provenance import digest, read, sha, write

ROOT = Path(__file__).resolve().parents[1]
PRESETS = ROOT / "config/experiments/presets"
NAMES = [
    tag + "_ta_" + suffix
    for tag in ("itw", "lkf")
    for suffix in ("cal", "val", "val_truth", "val_search", "val_fill", "val_b5", "cal_models", "gate5")
] + ["lkf_ta_p1"]


@pytest.mark.parametrize("name", NAMES)
@pytest.mark.parametrize("platform", ["linux", "win32"])
def test_plan(name, platform, monkeypatch, capsys, tmp_path):
    monkeypatch.setattr(sys, "platform", platform)
    main(
        [
            "plan",
            "--workspace",
            str(ROOT),
            "--preset",
            name,
            "--out",
            str(tmp_path),
            "--workers",
            "48" if platform == "linux" else "2",
        ]
    )
    summary = json.loads(capsys.readouterr().out)
    assert summary["longest_mmdb_path"] < (130 if name.startswith("itw") else 185)
    assert summary["threads"] == (1 if platform == "linux" else 8)
    if name.endswith("p1"):
        assert summary["total_prefixes"] == 40
    else:
        assert summary["pool_size"] == 32
        if name.endswith("val"):
            assert summary["total_branches"] == 24 * 32 * 3 * 6
        if name.endswith("truth"):
            assert summary["total_branches"] == 720
        if name.endswith("search"):
            assert summary["tasks"] == 48 and len(summary["methods"]) == 19


@pytest.fixture(params=["itw", "lkf"])
def scene(request, tmp_path):
    tag = request.param
    p = read(PRESETS / f"{tag}_ta_val_search.json")
    sc, pro, doc = [read(ROOT / p[k]) for k in ("scene_config", "protocol", "histories_file")]
    mod = itaewon if tag == "itw" else lkf
    enrolled = (itaewon.enroll if mod is itaewon else common.validate_and_enroll)(doc, pro)
    adapter = builtin_registry(ROOT).get(itaewon.V21 if mod is itaewon else lkf.TRACK_A)
    if mod is itaewon:
        adapter.capacity = read(ROOT / p["capacity_config"])
    ctx = core.Stage(
        ROOT,
        tmp_path / "search",
        p,
        sc,
        pro,
        {},
        {},
        {},
        48,
        1 if sys.platform == "linux" else 8,
        adapter,
        mod.driver(),
    )
    return ctx, mod, enrolled["splits"], doc


def pool(ctx, h):
    fc = h["demand"]["future_forecast"]
    domain = (
        itaewon.calibration.forecast_domain
        if ctx.driver.tag == "itaewon"
        else common.forecast_domain_filtered
    )(ctx.protocol["feature_bounds"], fc)
    n = ctx.pool_size
    worlds = [
        dict(
            state={k: lo + (hi - lo) * (i + 1) / (n + 1) for k, (lo, hi) in domain.items()},
            distance=abs(i - 1),
        )
        for i in range(n)
    ]
    sample = dict(
        camera=ctx.scene["observations"]["public_sensors"][0]["id"],
        observed_at=170,
        available_at=175,
        occupancy_people=7,
        forward_crossings_people=3,
        reverse_crossings_people=2,
    )
    return core.sealed(
        dict(
            history_id=h["id"],
            split=h["split"],
            source_stratum="low",
            registration="test",
            truth_state_sha256=digest(ctx.driver.hidden_truth_state(h, ctx.protocol)),
            calibration={"feature_bounds": domain},
            pool={"worlds": worlds},
            pool_clean={"worlds": worlds[::-1]},
            released_samples=[sample],
            released_samples_clean=[dict(sample, occupancy_people=5)],
        ),
        "pool_sha256",
    )


def test_history_support_and_tasks(scene):
    ctx, mod, splits, doc = scene
    histories = splits["calibration"] + splits["validation"]
    seeds = [s for h in histories for k in ctx.protocol["random_streams"] for s in h[k + "_seeds"]]
    assert len(histories) == 34 and len(set(seeds)) == len(seeds) == 34 * 18
    if mod is itaewon:
        assert ctx.protocol["pool_size"] == 96
        assert set(seeds).isdisjoint(
            s for h in doc["histories"] for k, v in h.items() if k.endswith("_seeds") for s in v
        )
    draws = set()
    for h in histories:
        state = mod.hidden_truth_state(h, ctx.protocol)
        assert state == mod.hidden_truth_state(h, ctx.protocol)
        assert type(state[ctx.adapter.feature_names[0]]) is int
        assert state != mod.hidden_truth_state(h, ctx.protocol, mode="nominal")
        draws.add(digest(state))
        if mod is itaewon:
            assert not itaewon.forecast_support(state, h)
            assert type(state["station_pulse_people"]) is int
        for k, (lo, hi) in pool(ctx, h)["calibration"]["feature_bounds"].items():
            assert lo <= state[k] <= hi
    assert len(draws) == 34
    h = histories[0]
    t = ctx.driver.build_benchmark_task(
        pool(ctx, h), h, ctx.scene, ctx.protocol, ctx.adapter, noise=0.15, budget=32
    )
    adapter = builtin_registry(ROOT).for_task(t)
    assert adapter.scene_id == ctx.adapter.scene_id
    assert t.centre.world_id == 1 and len(t.pool) == 32
    signals = adapter.extract_feedback_signals(t)
    assert signals and all(map(isfinite, signals.values()))
    assert adapter.build_verification_rule(t, t.actions[1], range(32))
    assert "truth_state" not in t.metadata and "final_evaluation_seeds" not in t.metadata
    if mod is itaewon:
        demand, pre = itaewon.issue_time_demands(h, allow_extra=True)
        assert (
            core.plain(t.metadata["macro_demand"]) == demand
            and core.plain(t.metadata["macro_preissue"]) == pre
        )
        altered = replace(
            t, metadata={**t.metadata, "macro_demand": dict(demand, south_rates_people_min=[300.0, 300.0])}
        )
    else:
        demand = core.plain(t.metadata["demand"])
        assert all(demand[k] == h["demand"][k] for k in ("preissue", "future"))
        altered = replace(t, metadata={"demand": dict(demand, future={})})
    pred = adapter.predict_macro(t, t.centre, "u0")
    assert isfinite(pred.J) and isfinite(pred.margin)
    assert pred.J != adapter.predict_macro(altered, t.centre, "u0").J


@pytest.fixture
def macro_task():
    observation = core.ObservationPacket(1, (), ("x",), {"x": (0, 10)})
    worlds = tuple(core.WorldState(i, {"x": i}, (i,), i) for i in range(2))
    return core.BenchmarkTask(
        "scene", "h", ("u0", "a"), {"u0": 0, "a": 1}, 0, 0.5,
        observation, worlds, (1,), (2,), metadata={"noise": 0},
    )


def test_macro_adapter_registration(macro_task):
    task = macro_task
    other = replace(task, metadata={"noise": 1})
    predict = Mock(side_effect=lambda *_: core.BranchOutcome(0, 1, False))
    adapter = SimpleNamespace(predict_macro=predict, capacity=object(), scene_id="scene")
    cached = core._CachedMacroAdapter(adapter, [task, other])
    assert isinstance(cached, SceneAdapter)
    assert cached.capacity is adapter.capacity and cached.scene_id == adapter.scene_id
    assert core._CachedMacroAdapter(cached, [])._adapter is adapter
    with pytest.raises(ValueError):
        core._CachedMacroAdapter(adapter, [], max_concurrent_misses=0)

    world = task.centre
    result = cached.predict_macro(task, world, "u0")
    for budget in (8, 32, 64):
        public = replace(task, budget=budget, certification_seeds=())
        assert cached.predict_macro(public, world, "u0") is result
    assert predict.call_count == 1
    assert cached.predict_macro(other, world, "u0") is not result
    for changed in (replace(world, distance=3), replace(world, features={"y": 0})):
        assert cached.predict_macro(task, changed, "u0") is not result
    for unregistered in (
        replace(public, pool=tuple(list(task.pool))),
        replace(public, observation=replace(task.observation)),
        replace(public, metadata={"noise": 2}),
    ):
        first = cached.predict_macro(unregistered, world, "u0")
        assert cached.predict_macro(unregistered, world, "u0") is not first
    assert predict.call_count == 10


@pytest.mark.parametrize("fail", [False, True])
def test_macro_single_flight(macro_task, monkeypatch, fail):
    # Release the owner only once all other callers have joined its future.
    joined = Barrier(16, timeout=10)
    outcome = core.BranchOutcome(0, 1, False)

    class JoinedFuture(core.Future):
        def result(self):
            joined.wait()
            return super().result(timeout=10)

    def compute(*args):
        joined.wait()
        if fail:
            raise ValueError("macro failed")
        return outcome

    monkeypatch.setattr(core, "Future", JoinedFuture)
    predict = Mock(side_effect=compute)
    cached = core._CachedMacroAdapter(SimpleNamespace(predict_macro=predict), [macro_task])
    args = macro_task, macro_task.centre, "u0"
    with ThreadPoolExecutor(16) as pool:
        futures = [pool.submit(cached.predict_macro, *args) for _ in range(16)]
        for future in futures:
            if fail:
                with pytest.raises(ValueError, match="macro failed"):
                    future.result(timeout=15)
            else:
                assert future.result(timeout=15) is outcome
    assert predict.call_count == 1
    predict.side_effect = None
    predict.return_value = outcome
    assert cached.predict_macro(*args) is outcome
    assert predict.call_count == 1 + fail


def test_macro_serializes_distinct_misses(macro_task):
    start, lock = Barrier(8, timeout=10), Lock()
    active = peak = calls = 0

    def compute(*args):
        nonlocal active, peak, calls
        with lock:
            active += 1
            calls += 1
            peak = max(peak, active)
        sleep(0.01)
        with lock:
            active -= 1
        return core.BranchOutcome(0, 1, False)

    cached = core._CachedMacroAdapter(SimpleNamespace(predict_macro=compute), [macro_task])

    def one(i):
        start.wait()
        return cached.predict_macro(macro_task, replace(macro_task.centre, distance=i), "u0")

    with ThreadPoolExecutor(8) as pool:
        list(pool.map(one, range(8)))
    assert (calls, peak) == (8, 1)


def test_online_macro_reuse_and_seal_order(macro_task, tmp_path, monkeypatch):
    calls, submitted = Counter(), []
    suite = [("B2", "b2_macro_rmpc", {}, False, (4, 8)), ("Q", "query", {}, False, (4, 8))]
    tasks = {("n00", "h"): macro_task, ("n15", "h"): replace(macro_task, metadata={"noise": 15})}

    def predict(task, world, action):
        calls[task.metadata["noise"], task.history_id, world.world_id, action] += 1
        return core.BranchOutcome(0, world.distance + task.metadata["noise"], False)

    def method(mid, task, adapter, query):
        costs = [adapter.predict_macro(task, w, a).J for w in task.pool for a in task.actions]
        paid = mid == "query"
        if paid:
            query(task.history_id, 0, "u0", 1)
        return core.MethodDecision(mid, "u0", None, False, False, queries_used=int(paid),
                                   diagnostics={"costs": costs})

    class RecordingPool(ThreadPoolExecutor):
        def submit(self, fn, item):
            submitted.append(item[2][0])
            return super().submit(fn, item)

    backend = SimpleNamespace(
        pools_hash="pools", binding="registration", missing=set(), hits=0, created=0,
        get=lambda key: dict(score={"J": 1}, action="u0", signed_margin=0, facility_margins={},
                             facility_summaries=None, sim_wall_s=1, cell_sha256=digest(key)),
    )
    ctx = SimpleNamespace(
        out=tmp_path, workers=48, tracks=("n00", "n15"), histories=["h"],
        adapter=SimpleNamespace(predict_macro=predict), driver=SimpleNamespace(paired_cost=False),
        preset={"stage_mode": "search", "cache_only": True}, suite=lambda: suite,
        path=lambda name: Path(__file__), empty_pool_by_track=lambda *_: {"n00": [], "n15": []},
    )
    monkeypatch.setattr(core, "ThreadPoolExecutor", RecordingPool)
    monkeypatch.setattr(core, "CacheOnlyBackend", lambda *_: backend)
    monkeypatch.setattr(core.methods, "run_method", method)
    summary = core.online(ctx, tasks)
    assert submitted == ["Q", "Q", "B2", "B2"]
    assert len(calls) == 8 and set(calls.values()) == {1}
    assert list(summary["seals"]) == ["n00/B2", "n00/Q", "n15/B2", "n15/Q"]
    doc = core.checked(read(core.seal_path(tmp_path, "n00", "Q")), "seal_sha256")
    assert set(doc) == {
        "noise_tag", "label", "method_id", "settings", "freeze_sha256",
        "pools_sha256", "registration", "decisions", "seal_sha256",
    }
    assert [r["budget"] for r in doc["decisions"]] == [4, 8]
    # Replay checks every field except solver_wall_s and decision.wall_s.
    calls.clear()
    monkeypatch.setattr(core, "_CachedMacroAdapter", lambda adapter, tasks: adapter)
    assert core.online(ctx, tasks) == summary
    assert len(calls) == 8 and set(calls.values()) == {4}


class Worker:
    """Exercise the real encoder and model bindings without launching torch."""

    runtime = {}

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def request(self, op, **kw):
        if op == "train":
            assert len(kw["records"]) == 1200
            assert len(kw["metadata"]["calibration_histories"]) == 10
            Path(kw["path"]).write_bytes(b"synthetic")
            return {}
        if op == "load":
            return dict(
                metadata=dict(
                    split="calibration",
                    calibration_histories=[],
                    training_runs=1200,
                    training_runs_sha256="mock",
                ),
                training_runtime={},
            )
        if op == "predict":
            n = len(kw["features"]) // 6
            return dict(
                mean=[[[-0.2, 90.0, 1.0]] * 6] * n,
                std=[[[0.0, 0.0, 0.0]] * 6] * n,
                delta_mean=[[-20.0] * 6] * n,
                delta_std=[[0.0] * 6] * n,
            )
        assert op == "update"


def _job(ctx, hid, state, seed, aid):
    return dict(action=dict(id=aid), seed=seed, population_sha256=digest([hid, state, seed]))


def _native(ctx, folder, job, *, unsafe_u0=False):
    aid = job["action"]["id"]
    i = ctx.adapter.actions.index(aid)
    roster = job["population_sha256"]
    unsafe = i == 5 or (unsafe_u0 and i == 0)
    rows = []
    for name, metric in ctx.driver.expected_facilities(ctx):
        bad = unsafe and metric.startswith("rolling")
        rows.append(
            dict(
                facility=name,
                metric=metric,
                threshold=10.0,
                value=11.0 if bad else 5.0 + i,
                exceedance=bad,
                first_exceed_s=2.0 if bad else None,
                max_continuous_s=float(bad),
                cumulative_s=float(bad),
                phase="pre_control" if bad else "none",
                grid_complete=True,
            )
        )
    native = dict(
        seed=job["seed"], success=True, simulation_threads=ctx.threads, exit_errors=0, max_mass_residual=0
    )
    receipt = dict(
        receipt=native,
        process=dict(
            started_unix_ns=0,
            finished_unix_ns=10**9,
            threads=ctx.threads,
            exit_code=0,
            affinity=dict(cpu=20, last_mask=[20]),
        ),
    )
    if ctx.driver.tag == "itaewon":
        native.update(roster_sha256=roster, sqlite_quick_check="ok")
        receipt.update(action=aid, resident_start=dict(quality_passed=True, roster_sha256=roster))
        if aid == "u0":
            receipt["paired_reference"] = roster
        elif "reference" in job:
            assert job["reference"] == roster
    else:
        native.update(
            action=aid,
            population_sha256=roster,
            pending_at_initial_frame=0,
            native_database_sha256="db",
            public_observation_sha256="obs",
        )
        receipt["products"] = {"people.mmdb": "db", "observations.json": "obs"}
    return dict(margin=int(unsafe), J=110.0 - 5 * i, effective=i != 0), receipt, rows, {}


def test_truth_facts_requires_complete_menu_and_known_verdict(scene):
    ctx, _, splits, _ = scene
    h = splits["validation"][0]
    hid = h["id"]
    ctx.histories = {hid: h}
    ctx.preset["truth_state_mode"] = "drawn_in_forecast"
    ctx.driver = replace(ctx.driver, job=_job, batch=lambda ctx, jobs: [_native(ctx, *pair) for pair in jobs])
    core.ground_truth(ctx)
    path = ctx.out / "truth_scores" / hid / "o0.json"
    doc = read(path)
    del doc["order_sha256"]

    def facts():
        write(path, core.sealed(doc, "order_sha256"))
        return core.truth_facts(ctx, ctx.out, hid, doc["truth_state_sha256"], sys.platform, ctx.threads)[0]

    action = ctx.adapter.actions[5]
    rows = doc["facility_summaries"][action]
    next(r for r in rows if not r["exceedance"])["grid_complete"] = False
    evidence = facts()
    safety = evidence[action].safety
    assert safety.violated is True and safety.wes_pct is None
    assert safety.worst.pct == 10.0
    hurdles = {a: 0 if a == "u0" else 20 for a in evidence}
    row = core.metrics.score_task_v2(
        evidence, action, "I", True, False, False, 10, hurdles, 12, None, 0.3, track="A"
    )
    assert row["wes_pct"] is None and row["wes_lower_bound_pct"] == 10.0
    assert core.metrics.summarize_v2([row])["WES"]["known_lower_bounds"] == 1
    stats = core.paired_statistics({core.PRIMARY: {hid: row}, "B1": {hid: row}}, 10, 1)
    assert stats["B1"]["bootstrap"]["WES_mean"]["valid_draws"] == 0

    doc["facility_summaries"]["u0"][0]["grid_complete"] = False
    with pytest.raises(ValueError, match="Indeterminate truth branch safety"):
        facts()
    doc["facility_summaries"]["u0"][0]["grid_complete"] = True
    rows.remove(next(r for r in rows if not r["exceedance"]))
    with pytest.raises(ValueError, match="Incomplete facility menu"):
        facts()


def test_picklable_cell_replay(scene, tmp_path, monkeypatch):
    ctx, mod, _, _ = scene
    ctx.histories = {"h": {"id": "h"}}
    ctx.geometry = {"scene": {"scoring": {}}, "sources": {}}
    job = dict(history_id="h", action={"id": "u0"}, state={}, seed=3, population_sha256="hash")
    fields = ("plan_sha256", "first_frame_positions_sha256", "cutoff_ids_sha256", "preissue_state_sha256")
    receipt = {"resident_start": dict.fromkeys(fields, "start"), "receipt": {"public_observation_sha256": "obs"}}
    assert callable(ctx.driver.run_native)
    fn, args = ctx.driver.replay_task(ctx, tmp_path, job, receipt)
    fn, args = pickle.loads(pickle.dumps((fn, args)))
    if mod is itaewon:
        measured = dict(completed_roster_ids=[1], distance_m_by_roster=[2.5])
        write(tmp_path / "measurement.json", {"measurement": measured})
        monkeypatch.setattr(mod, "_replay", lambda item: {"u0": ({}, item[5]["u0"], [], {})})
        assert fn(*args)[1]["paired_reference"] == dict(
            history_id="h", seed=3, roster_sha256="hash", public_prefix_sha256="obs",
            resident=receipt["resident_start"], **measured,
        )
    else:
        assert fn is lkf._replay


def test_streamed_bank_and_truth_match_batch(scene, tmp_path, monkeypatch, capsys):
    ctx, mod, splits, _ = scene
    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.setattr(core, "replay_executor", ThreadPoolExecutor)
    monkeypatch.setattr(core, "executor", lambda wine, n: ThreadPoolExecutor(n))
    monkeypatch.setattr(mod, "ProcessPoolExecutor", ThreadPoolExecutor)
    overridden = replace(ctx.driver, batch=lambda *_: pytest.fail("unexpected batch"))
    with core._group_stream(replace(ctx, driver=overridden)) as submit:
        assert submit is None
    histories = splits["validation"][:2]
    fast, slow = [h["id"] for h in histories]
    enrolled = dict(
        splits={"validation": histories}, stratum_counts={"validation": {"low": 2}},
        enrolled=[dict(id=h["id"], source_stratum="low") for h in histories],
    )
    ctx.histories = {h["id"]: h for h in histories}
    ctx.threads = 1
    ctx.preset = read(PRESETS / ("itw_ta_val.json" if mod is itaewon else "lkf_ta_val.json"))
    ctx.preset["pool_size_override"] = 2 * len(ctx.adapter.feature_names) + 1
    slow_started, advanced = Event(), Event()

    def make_pool(stage, h, packet, registration, stratum):
        doc = pool(stage, h)
        del doc["pool_sha256"]
        doc = core.sealed(dict(doc, registration=registration), "pool_sha256")
        write(stage.out / "pools" / (h["id"] + ".json"), doc)
        return doc

    def run(stage, folder, job):
        folder.mkdir(parents=True)
        if stage.workers > 3 and folder.parent.name == "w0":
            if folder.parent.parent.name == "o0" and folder.name == "u0":
                if job["history_id"] == slow:
                    slow_started.set()
                    assert advanced.wait(15), "fast history blocked by slow order"
                else:
                    assert slow_started.wait(15), "histories did not overlap"
            if folder.parent.parent.name == "o1" and job["history_id"] == fast:
                assert (stage.out / "scores" / fast / "o0/w0.json").exists()
                assert not (stage.scratch / "b" / fast / "o0/w0/u0").exists()
                advanced.set()
        job.update(_job(stage, job["history_id"], job["state"], job["seed"], folder.name))
        return {"launch": "launch-" + folder.name}

    def score(folder, job):
        return _native(ctx, folder, job, unsafe_u0=folder.parent.name.startswith("w"))

    def task(stage, folder, job, receipt):
        assert receipt["launch"] == "launch-" + folder.name and "population_sha256" in job
        if stage.driver.paired_cost and folder.name != "u0":
            assert job["reference"] == job["population_sha256"]
        return score, (folder, job)

    # Exercise the real batch grouping, extra u0 and launch audit with deterministic native data.
    if mod is itaewon:
        monkeypatch.setattr(mod, "_run", run)
        monkeypatch.setattr(mod, "_inputs", lambda stage, folder, specs, receipts: (folder, specs))

        def replay(item):
            folder, specs = item
            results = {j["action"]["id"]: score(folder / j["action"]["id"], j) for j in specs}
            del results["u0"][1]["paired_reference"]
            return results

        monkeypatch.setattr(mod, "_replay", replay)
    else:
        monkeypatch.setattr(mod, "_run_jobs", lambda jobs, **kw: [run(ctx, *pair) for pair in jobs])
        monkeypatch.setattr(mod, "_replay", lambda item: score(*item[1:3]))
    monkeypatch.setattr(core, "_pool", make_pool)
    ctx.driver = replace(
        ctx.driver, prepare=lambda stage: {}, prefix=lambda stage, h: None, job=itaewon._job,
        run_native=run, replay_task=task, scratch_root=Path,
    )

    def archives(name, workers):
        ctx.workers = workers
        out = tmp_path / name
        report = core.track_a_bank(
            SimpleNamespace(stage="run"), ctx.preset, ROOT, out / "bank", ctx.scene, ctx.protocol,
            enrolled, {}, {}, workers, 1, ctx.adapter, ctx.driver,
        )
        assert list(report["results"]) == [fast, slow]
        if mod is itaewon:
            assert report["additional_u0_replays"] == 4 * ctx.pool_size
        order = read(out / "bank" / "scores" / fast / "o1/w0.json")
        assert list(order["scores"]) == list(ctx.adapter.actions[1:-1])
        core.ground_truth(replace(ctx, out=out / "truth"))
        assert not list(out.rglob("u0"))
        return {p.relative_to(out): p.read_bytes() for p in out.rglob("*.json*")}

    expected = archives("seq", 3)
    capsys.readouterr()
    assert archives("par", 12) == expected
    assert advanced.is_set()
    assert capsys.readouterr().err.splitlines() == [
        f"=== TRACK_A_TRUTH_BATCH done={n}/10 ===" for n in range(2, 11, 2)
    ]


def _validation_with_rejection(ctx, bank, histories, monkeypatch):
    _, clean_only, bad = histories
    hid = bad["id"]
    docs = {h["history_seed"]: pool(ctx, h) for h in histories}
    calls = Counter()

    def compatible(rows, issue, operator, *, seed, size):
        calls[seed] += 1
        if seed == bad["history_seed"]:
            return dict(status="severe_mismatch", worlds=[], lambda_star=2.0,
                        minimum_squared=100.0, threshold=5.0, sample_shortfall=32)
        if seed == clean_only["history_seed"] and calls[seed] == 2:
            return dict(status="no_released_observation", worlds=[], lambda_star=None, sample_shortfall=32)
        return dict(docs[seed]["pool"], status="nominal", minimum_squared=0, lambda_star=1.0)

    certify = core._certify

    def guarded(stage, h, *args):
        assert h["id"] != hid
        return certify(stage, h, *args)

    monkeypatch.setattr(core, "_certify", guarded)
    monkeypatch.setattr(core, "compatible_pool", compatible)
    monkeypatch.setattr(core.upc, "contains_state", lambda *args: True)
    driver = replace(
        ctx.driver, prepare=lambda _: {"prefix_calibration_sha256": "shared"},
        operator=lambda _, h: docs[h["history_seed"]]["calibration"],
        prefix=lambda _, h: dict(issue_time=180, observations=docs[h["history_seed"]]["released_samples"]),
    )
    enrolled = dict(
        splits={"validation": histories}, stratum_counts={"validation": {"low": 3}},
        enrolled=[dict(id=h["id"], source_stratum="low") for h in histories],
    )

    def run():
        return core.track_a_bank(
            SimpleNamespace(stage="run"), read(PRESETS / "itw_ta_val.json"), ROOT, bank,
            ctx.scene, ctx.protocol, enrolled, {}, {}, 2, ctx.threads, ctx.adapter, driver,
        )

    report = run()
    assert report["histories_evaluated"] == report["denominator"] == 3
    assert report["admitted_count"] == 2 and report["quality_rejected"] == 1
    assert report["empty_pool_histories"] == [hid]
    assert ctx.rejected_histories(bank) == [hid]
    label = report["results"][hid]
    assert label == read(bank / "history_summary" / f"{hid}.json")
    assert label["status"] == "quality_rejected" and label["failed_quality"] == ["prefix_compatible"]
    assert label["regime"] is label["classification"] is label["pruning_ledger"] is None
    assert not (bank / "scores" / hid).exists()
    coverage = read(bank / "truth_coverage" / f"{hid}.json")
    for tag in ("noisy", "clean"):
        assert coverage["contains_truth_" + tag] is False
        assert coverage["min_mahalanobis_" + tag] == 10
    assert read(bank / "truth_coverage" / (clean_only["id"] + ".json"))["min_mahalanobis_clean"] is None
    before = sha(bank / "track_a_evaluation.json")
    # Exercise the outer streaming scheduler on resume. All admitted scores already exist.
    with monkeypatch.context() as patch:
        patch.setattr(core, "_group_stream", lambda _: nullcontext(lambda spec: pytest.fail("new job")))
        assert run()["results"][hid] == label
    assert sha(bank / "track_a_evaluation.json") == before
    assert calls == Counter({seed: 2 for seed in docs})
    return report


def test_pipeline(scene, tmp_path, monkeypatch):
    _pipeline(scene, tmp_path, monkeypatch, False)


@pytest.mark.parametrize("scene", ["itw"], indirect=True)
def test_empty_pool_pipeline(scene, tmp_path, monkeypatch):
    _pipeline(scene, tmp_path, monkeypatch, True)


def _pipeline(scene, tmp_path, monkeypatch, rejection):
    ctx, _, splits, _ = scene
    calls, batches = Counter(), []

    def cell(ctx, folder, job):
        calls[folder] += 1
        return _native(ctx, folder, job)

    def batch(ctx, jobs):
        batches.append(len(jobs))
        return [_native(ctx, *pair) for pair in jobs]

    ctx.driver = replace(
        ctx.driver, job=_job, batch=batch, run_cell=cell, native_executor=ThreadPoolExecutor,
        run_native=None, replay_task=None,
    )
    monkeypatch.setattr(core.deep_ens, "_AlphaposeWorker", Worker)
    models = tmp_path / "models"
    cal = tmp_path / "cal"
    bank = tmp_path / "val"
    vault = tmp_path / "truth"
    for folder in (ctx.out, vault, cal, bank):
        write(folder / "model_binding.json", {"model_sha256": "shared", "worker_sha256": "sdk"})
    ctx.preset.update(
        budgets=[32],
        val_bank_archive=str(bank),
        search_archive=str(ctx.out),
        truth_archive=str(vault),
        calibration_archive=str(cal),
        cal_models_archive=str(models),
        b1_calibration=str(models / "b1_calibration.json"),
        cal_archive=str(cal),
        b5_checkpoint=str(models / f"b5_{ctx.driver.tag}_track_a.pt"),
        truth_state_mode="drawn_in_forecast",
        fit_b1=True,
        train_b5=True,
        max_training_runs=1200,
        b5_seed=2026,
        primary_budget=32,
        allow_non_linux_for_test=True,
        bootstrap_seed=20261215,
        bootstrap_resamples=10000,
        include_b5_proxy=True,
        include_ablations=False,
    )
    for calibration, folder in ((True, cal), (False, bank)):
        histories = splits["calibration"] if calibration else splits["validation"][:3 if rejection else 2]
        ctx.histories = {h["id"]: h for h in histories}
        if rejection and not calibration:
            report = _validation_with_rejection(ctx, bank, histories, monkeypatch)
            bad = histories[-1]["id"]
            skipped = {"n00": sorted([histories[1]["id"], bad]), "n15": [bad]}
            continue
        stage = replace(ctx, out=folder)
        report = dict(
            **ctx.prov,
            truth_state_mode="drawn_in_forecast",
            orders=1 if calibration else 3,
            pool_size=ctx.pool_size,
            prefix_calibration_sha256="shared",
            lossless_monotone_pruning=not calibration,
            seed_stream="search" if calibration else "label_certification",
            results={},
        )
        for h in histories:
            doc = pool(ctx, h)
            write(folder / "pools" / (h["id"] + ".json"), doc)
            report["results"][h["id"]], _ = core._certify(stage, h, doc, report)
            if not calibration:
                count = len(batches)
                core._certify(stage, h, doc, report)
                assert len(batches) == count
        core.seal_archive(folder, "track_a_evaluation.json", report, ("pools", "scores", "truth_coverage"))
        if calibration:
            assert core.calibrate(replace(ctx, out=models))["calibration_pairs"] == 320
            assert read(models / "b1_receipt.json")["records"] == 320
            trained = read(models / "b5_training_receipt.json")
            assert trained["training_runs"] == 1200
            keys = [
                (hid, wi, a, ctx.histories[hid]["search_seeds"][0])
                for wi in range(20)
                for hid in sorted(ctx.histories)
                for a in ctx.adapter.actions
            ]
            assert trained["training_runs_sha256"] == digest(keys)
    batches.clear()
    core.ground_truth(replace(ctx, out=vault))
    assert batches == ([48, 42] if rejection else [48, 12])
    tasks = ctx.tasks(bank)
    result = core.online(ctx, tasks)
    assert "missing_count" not in result
    if rejection:
        assert result["empty_pool_histories"] == skipped["n00"]
        for tag, ids in skipped.items():
            seal = read(core.seal_path(ctx.out, tag, "B3"))
            assert seal["empty_pool_histories"] == ids
            assert {r["history_id"] for r in seal["decisions"]} == set(ctx.histories) - set(ids)
    else:
        assert "empty_pool_histories" not in result
    assert max(calls.values()) == 1 and len(calls) == result["unique_cached_branches"] < sum(
        result["queries"].values()
    )
    assert result["eval_order_leaks"] == result["cert_order_leaks"] == 0
    b5 = replace(ctx, preset=dict(ctx.preset, stage_mode="track_a_b5_eval"))
    for _ in range(33):
        result = core.online(b5, tasks)
        if "missing_count" not in result:
            break
        ctx.preset["missing_cells_file"] = result["missing_cells_file"]
        core.fill(ctx, tasks)
    assert "missing_count" not in result
    gate = replace(ctx, out=tmp_path / "gate", preset=dict(ctx.preset, stage_mode="track_a_gate5_release"))
    assert core.release(gate, tasks)["status"] == "released"
    doc = core.checked(read(gate.out / "release.json"), "release_sha256")
    if rejection:
        assert doc["empty_pool_audit"] == dict(
            denominator=3, admitted_count=2, quality_rejected=1, empty_pool_rate=1 / 3,
            rejected_histories={bad: dict(status="quality_rejected", pool_status="severe_mismatch",
                                         pool_clean_status="severe_mismatch", lambda_star=2.0,
                                         lambda_star_clean=2.0)}, by_track=skipped,
        )
        assert doc["labels"][bad] == report["results"][bad]
        assert bad not in doc["proxy_fidelity"]["sample_indices"]
    else:
        assert "empty_pool_audit" not in doc
    for tag in ctx.tracks:
        n = len(ctx.histories) - len(skipped[tag]) if rejection else 2
        assert doc["summaries"][tag]["32"][core.PRIMARY]["summary"]["tasks"] == n
        assert doc["statistics"][tag]["B3"]["n"] == n
    assert doc["summaries"]["n15"]["32"]["Omniscient Oracle"]["ranked"] is False
    stats = doc["statistics"]["n15"]["B3"]
    assert stats["bootstrap"]["RDR_agg"]["valid_draws"] == 10000
    assert "p_holm" in stats["mcnemar"]["SVR"] and "p_holm" in stats["wilcoxon"]["Regret"]
    for model in ("Macro", "Pure-SK", "PhysRes-SK", "Pretrained-DeepEns"):
        assert doc["proxy_fidelity"]["metrics"][model]["24"]["n_total"] == 384
    seal = core.seal_path(ctx.out, "n15", "B3")
    old = read(seal)
    if rejection:
        corrupt = read(seal)
        del corrupt["seal_sha256"], corrupt["empty_pool_histories"]
        write(seal, core.sealed(corrupt, "seal_sha256"))
        with pytest.raises(ValueError, match="empty pool ledger"):
            core.release(gate, tasks)
        write(seal, old)
    corrupt = read(seal)
    row = corrupt["decisions"][0]
    row["paid_keys"][0][-1] = ctx.histories[row["history_id"]]["final_evaluation_seeds"][0]
    del corrupt["seal_sha256"]
    write(seal, core.sealed(corrupt, "seal_sha256"))
    with pytest.raises(ValueError, match="leak"):
        core.release(gate, tasks)
    write(seal, old)
    report["platform"] = "wrong"
    write(bank / "track_a_evaluation.json", report)
    write(bank / "track_a_evaluation.json.sha256", sha(bank / "track_a_evaluation.json"))
    with pytest.raises(ValueError, match="platform"):
        core.release(gate, tasks)


@pytest.mark.parametrize("split,status", [
    ("validation", "nominal"), ("validation", "relaxed"), ("calibration", "severe_mismatch"),
])
def test_incomplete_pool_fails(scene, monkeypatch, split, status):
    ctx, _, splits, _ = scene
    ctx.driver = replace(ctx.driver, operator=lambda *_: {})
    ctx.preset["truth_state_mode"] = "drawn_in_forecast"
    worlds = [] if split == "calibration" else [{}] * (ctx.pool_size - 1)
    monkeypatch.setattr(core, "compatible_pool", lambda *a, **kw: dict(status=status, worlds=worlds))
    with pytest.raises(ValueError, match="Incomplete compatible pool"):
        core._pool(ctx, splits[split][0], dict(issue_time=180, observations=[]), "r", "low")


def test_pool_and_prefix_cutoff(scene):
    ctx, _, splits, _ = scene
    h = splits["validation"][0]
    doc = pool(ctx, h)
    sample = doc["released_samples"][0]
    packet = dict(issue_time=180, observations=[sample, dict(sample, observed_at=180, available_at=181)])
    operator = dict(
        feature_bounds=doc["calibration"]["feature_bounds"],
        observables=[dict(channel=sample["camera"] + "/2/occupancy_people", observed_at=180)],
        offset=[7.0],
        response=[[0.01] * 5],
        covariance={k: [[100.0]] for k in ("observation", "simulation", "discrepancy")},
    )
    ctx.driver = replace(ctx.driver, operator=lambda *_: operator)
    ctx.preset["truth_state_mode"] = "drawn_in_forecast"
    result = core._pool(ctx, h, packet, "r", "low")
    assert "truth_state" not in result
    for suffix in ("", "_clean"):
        assert len(result["pool" + suffix]["worlds"]) == 32
        assert len(result["released_samples" + suffix]) == 1
    coverage = read(ctx.out / "truth_coverage" / (h["id"] + ".json"))
    assert coverage["truth_state_sha256"] == result["truth_state_sha256"]


def test_wine_slots(monkeypatch, tmp_path):
    wine = itaewon.urban_wine
    monkeypatch.setattr(wine.os, "sched_getaffinity", lambda _: set(range(64)), raising=False)
    monkeypatch.setattr(wine.Path, "home", lambda: tmp_path)
    monkeypatch.setattr(wine, "_live", list)
    with wine.wine_executor(1, slot_limit=48) as pool:
        assert pool.submit(lambda: (wine._worker.cpu, wine._worker.slot_limit)).result() == (16, 48)
    monkeypatch.setattr(wine, "_live", lambda: [1])
    with pytest.raises(RuntimeError):
        wine.run_pool(1, lambda x: x, [0])


def test_lkf_model_reuse_and_job(monkeypatch, tmp_path):
    preset = read(PRESETS / "lkf_ta_val_truth.json")
    model_archive = tmp_path / "lkf_ta_p1"
    preset["prefix_archive"] = str(model_archive)
    adapter = lkf.LKFSceneAdapter(ROOT, scene_id=lkf.TRACK_A)
    h = read(ROOT / preset["histories_file"])["histories"][0]
    state = lkf.hidden_truth_state(h, adapter.protocol)
    calls = []

    def model(root, out, design, run):
        assert out == model_archive and design["layout"] == adapter.layout
        calls.append(run)
        write(out / "m/build_files.json", {"controls.mm": "hash"})
        return out / "m/controls.mm", "hash"

    monkeypatch.setattr(lkf.lkf_b, "_model", model)
    for name in ("truth", "search"):
        ctx = core.Stage(
            ROOT,
            tmp_path / name,
            preset,
            adapter.scene,
            adapter.protocol,
            {h["id"]: h},
            {},
            adapter.layout,
            2,
            8,
            adapter,
            lkf.driver(),
        )
        with core.exclusive(ctx.out):
            ctx.driver.prepare(ctx)
        job = ctx.job(h["id"], state, 41, "u0")
        assert job["model_sha256"] == "hash" and job["lines"] == adapter.lines
        assert all(s["line"] for s in job["sensors"] if s["ref"].startswith("route_"))
        assert ctx.prov["model_binding_sha256"] == sha(ctx.out / "model_binding.json")
    assert calls == [True, False]


def test_lkf_stock_endpoints(monkeypatch):
    preset = read(PRESETS / "lkf_ta_val.json")
    protocol = read(ROOT / preset["protocol"])
    h = read(ROOT / preset["histories_file"])["histories"][0]
    domain = common.forecast_domain_filtered(protocol["feature_bounds"], h["demand"]["future_forecast"])
    for index in (0, 1):
        monkeypatch.setattr(lkf.Random, "randint", lambda self, lo, hi: (lo, hi)[index])
        monkeypatch.setattr(lkf.Random, "uniform", lambda self, lo, hi: (lo, hi)[index])
        state = lkf.hidden_truth_state(h, protocol)
        assert all(state[k] == bounds[index] for k, bounds in domain.items())
