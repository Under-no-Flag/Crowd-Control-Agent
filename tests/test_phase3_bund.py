"""Bund R4 input contracts, native replay and offline formal pipeline."""

import json
import pickle
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from math import isfinite
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
from shapely import Point
from test_phase3_itaewon_lkf import Worker, _job, _native

from crowd_control_agent.cli import main
from crowd_control_agent.experiments.track_a import bund, common
from crowd_control_agent.experiments.track_a import phase3_core as core
from crowd_control_agent.methods.assessment.paper_b_v2.adapters import builtin_registry
from crowd_control_agent.provenance import digest, read, sha, write

ROOT = Path(__file__).resolve().parents[1]
PRESETS = ROOT / "config/experiments/presets"
NAMES = [
    "bund_ta_" + s
    for s in ("p1", "cal", "val", "val_truth", "cal_models", "val_search", "val_fill", "val_b5", "gate5")
] + ["bund_r4_ph2d", "bund_r4_ood"]


def preset(suffix):
    return read(PRESETS / f"bund_ta_{suffix}.json")


@pytest.mark.parametrize("platform", ["win32", "linux"])
@pytest.mark.parametrize("name", NAMES)
def test_plan(platform, name, monkeypatch, capsys):
    monkeypatch.setattr(sys, "platform", platform)
    main(
        [
            "plan",
            "--workspace",
            str(ROOT),
            "--preset",
            name,
            "--workers",
            "48" if platform == "linux" else "2",
        ]
    )
    result = json.loads(capsys.readouterr().out)
    assert result["longest_mmdb_path"] < 185
    if name.startswith("bund_ta_"):
        assert result["threads"] == (1 if platform == "linux" else 8)
        assert result["longest_mmdb_path"] > 0 or name.endswith(("gate5", "cal_models", "val_b5"))
    if name.endswith("val"):
        assert result["total_branches"] == 24 * 32 * 3 * 6
    if name.endswith("truth"):
        assert result["total_branches"] == 720
    if name.endswith("p1"):
        assert result["total_prefixes"] == 40


@pytest.fixture(scope="module")
def inputs():
    p = preset("val")
    pro = read(ROOT / p["protocol"])
    doc = read(ROOT / p["histories_file"])
    splits = common.validate_and_enroll(doc, pro)["splits"]
    return pro, splits, bund._load_r4_network(ROOT, p)


def test_all_rosters(inputs):
    pro, splits, (_, polys, targets, _) = inputs
    histories = splits["calibration"] + splits["validation"]
    assert len(histories) == 34
    for h in histories:
        state = bund.hidden_truth_state(h, pro)
        nominal = bund.hidden_truth_state(h, pro, mode="nominal")
        assert state == bund.hidden_truth_state(h, pro) and state != nominal
        fc = h["demand"]["future_forecast"]
        for k, (lo, hi) in common.forecast_domain_filtered(pro["feature_bounds"], fc).items():
            assert lo <= state[k] <= hi and nominal[k] == fc[k]["point"]
            if k.endswith("_people"):
                assert state[k].is_integer()
        rows = bund.population_track_a(polys, targets, h, state, h["history_seed"], pro)
        prefix = bund.population_track_a(
            polys,
            targets,
            h,
            dict(state, upper_residual_dwell_s=30),
            h["history_seed"],
            pro,
            prefix_only=True,
        )
        assert [dict(r, release=0) for r in rows if r["at"] < 900] == [dict(r, release=0) for r in prefix]
        residents = [r for r in rows if r["floor"] == "MainPlatform"]
        assert len(residents) == len({tuple(r["xyz"]) for r in residents}) == state[bund.FEATURES[0]]
        assert all(r["at"] == 0 and r["release"] > 900 for r in residents)
        assert all(r["release"] > 900 for r in prefix if r["floor"] == "MainPlatform")
        post = Counter(r["group"] for r in rows if r["at"] >= 900)
        assert post["east"] == state["eastbound_people"] and post["west"] == state["westbound_people"]
        assert post["north"] and post["south"]
        for r in rows:
            x, _, z = r["xyz"]
            assert polys[r["floor"]].covers(Point(x, z).buffer(0.4))
            assert r["goal"] in targets and 0 <= r["at"] < 2400


def test_packet(tmp_path, inputs):
    pro, _, _ = inputs
    write(tmp_path / "gate1_receipt.json", dict(success=True, issues=[]))
    (tmp_path / "events.csv").write_text("frame,event\n0,in\n900,failed\n")
    (tmp_path / "frames.csv").write_text(
        "frame,due,born,exits,outside,live,dwell\n" + "".join(f"{k},1,1,0,0,1,0\n" for k in range(905))
    )
    data = np.zeros(181, dtype=bund.measures.SAMPLES)
    data["frame"] = np.arange(4, 905, 5)
    data["z"] = -1
    data["y"] = -1
    data["x"] = -3
    data["x"][3:6] = -1
    data["x"][-1] = 0
    data.tofile(tmp_path / "samples.bin")
    packet = bund.extract_public_packet(tmp_path, dict(fps=5, prefix=180), pro)
    assert len(core.upc.summarize(packet, 180)) == 36
    rows = core.upc.public_samples(packet, 180)
    assert len(rows) == 72 and all(r["available_at"] <= 180 for r in rows)
    assert sum(r["forward_crossings_people"] for r in rows) == 1
    assert sum(r["reverse_crossings_people"] for r in rows) == 1
    assert read(tmp_path / "observations.json") == packet


def synthetic_packet(state):
    values = [
        state["eastbound_people"],
        state["westbound_people"],
        state["upper_blind_stock_people"],
        100 * state["promenade_lateral_multiplier"],
    ]
    return dict(
        issue_time=180,
        observations=[
            dict(
                camera=cam,
                observed_at=t,
                available_at=t,
                occupancy_people=round(value / 25),
                forward_crossings_people=0,
                reverse_crossings_people=0,
            )
            for t in range(10, 181, 10)
            for cam, value in zip(bund.PUBLIC_CAMERAS, values)
        ],
    )


def test_pipeline(tmp_path, inputs, monkeypatch):
    pro, splits, geo = inputs
    net, polys, targets, model = geo
    monkeypatch.setattr(sys, "platform", "linux")
    # This synthetic Linux fixture never starts a Windows process. Mock both parts of the worker API.
    monkeypatch.setattr(core.deep_ens, "_AlphaposeWorker", Worker)
    monkeypatch.setattr(core.deep_ens, "alphapose_python", lambda: Path(core.deep_ens.DEFAULT_ALPHAPOSE))
    args = SimpleNamespace(stage="run", workspace=ROOT, out=tmp_path, workers=48)
    calls, batches = Counter(), []
    adapter = bund.BundSceneAdapter(ROOT, scene_id=bund.TRACK_A)
    assert bund.BundSceneAdapter().scene_id == "bund_v2041_crossing_r3b"

    def observe(ctx, folder, job):
        assert job["duration"] == 0 and all(r["at"] < 900 for r in job["rows"])
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "people.mmdb").touch()
        state = bund.hidden_truth_state(ctx.histories[folder.parent.name], pro, mode="nominal")
        state["upper_blind_stock_people"] = sum(r["floor"] == "MainPlatform" for r in job["rows"])
        return synthetic_packet(state)

    monkeypatch.setattr(bund, "_observe", observe)

    def cell(ctx, folder, job):
        calls[folder] += 1
        score, receipt, rows, audit = _native(ctx, folder, job)
        receipt["receipt"].update(
            failed=0, outside=0, remaining=0, issues=[], anomalies={}, born=42, exits=42
        )
        score["effective"] = True
        return score, receipt, rows, audit

    def batch(ctx, jobs):
        batches.append(len(jobs))
        return [cell(ctx, *pair) for pair in jobs]

    driver = replace(
        bund.driver(),
        job=_job,
        batch=batch,
        run_cell=cell,
        run_native=None,
        replay_task=None,
        native_executor=ThreadPoolExecutor,
        prefix=lambda ctx, h: synthetic_packet(bund.hidden_truth_state(h, pro)),
    )
    monkeypatch.setattr(bund, "driver", lambda: driver)
    report = bund.command(args, preset("p1"))
    assert report["loo_cases"] == 80 and report["identifiability_passed"]
    assert not list(tmp_path.rglob("people.mmdb"))
    selected = {**splits, "validation": splits["validation"][:2]}

    def run(name):
        p = preset(name)
        if name in ("val_search", "val_b5", "gate5"):
            p.update(budgets=[32], include_ablations=False, allow_non_linux_for_test=True)
        split = p["active_splits"][0]
        enrollment = common.validate_and_enroll(read(ROOT / p["histories_file"]), pro, active_splits=(split,))
        ids = {h["id"] for h in selected[split]}
        enrollment.update(splits=selected, enrolled=[r for r in enrollment["enrolled"] if r["id"] in ids])
        return core.command(
            args,
            p,
            ROOT,
            tmp_path / p["id"],
            adapter.scene,
            pro,
            enrollment,
            dict(net=net, polys=polys, targets=targets, model=model),
            {},
            48,
            1,
            adapter=adapter,
            driver=driver,
        )

    cal = run("cal")
    assert len(cal["action_band_audit"]) == 5
    assert run("cal_models")["calibration_pairs"] == 320
    models = tmp_path / "bund_ta_cal_models"
    assert read(models / "b1_receipt.json")["records"] == 320
    training = read(models / "b5_training_receipt.json")
    assert training["training_runs"] == 1200
    assert training["training_runs_sha256"] == digest(
        [
            (h["id"], wi, a, h["search_seeds"][0])
            for wi in range(20)
            for h in selected["calibration"]
            for a in adapter.actions
        ]
    )
    report = run("val")
    assert all(r["pruning_ledger"]["pruned_branches"] == 64 for r in report["results"].values())
    bank = tmp_path / "bund_ta_val"
    h = selected["validation"][0]
    doc = read(bank / "pools" / (h["id"] + ".json"))
    assert "truth_state" not in doc and len(doc["pool"]["worlds"]) == len(doc["pool_clean"]["worlds"]) == 32
    task = driver.build_benchmark_task(doc, h, adapter.scene, pro, adapter, noise=0.15, budget=32)
    assert builtin_registry(ROOT).for_task(task).scene_id == bund.TRACK_A
    assert len(adapter.extract_feedback_signals(task)) == 12
    assert adapter.build_verification_rule(task, "u1", range(32))["coverage"] == 1
    for a in adapter.actions:
        result = adapter.predict_macro(task, task.centre, a)
        assert (
            isfinite(result.J)
            and isfinite(result.margin)
            and result.margin == max(result.facility_margins.values())
        )
    batches.clear()
    run("val_truth")
    assert batches == [48, 12]
    calls.clear()
    result = run("val_search")
    assert max(calls.values()) == 1 and len(calls) == result["unique_cached_branches"] < sum(
        result["queries"].values()
    )
    assert result["eval_order_leaks"] == result["cert_order_leaks"] == 0
    for _ in range(33):
        result = run("val_b5")
        if "missing_count" not in result:
            break
        run("val_fill")
    assert "missing_count" not in result
    assert run("gate5")["status"] == "released"
    doc = core.checked(read(tmp_path / "bund_ta_gate5/release.json"), "release_sha256")
    assert doc["summaries"]["n00"]["32"][core.PRIMARY]["summary"]["tasks"] == 2
    assert not doc["summaries"]["n15"]["32"]["Omniscient Oracle"]["ranked"]
    stats = doc["statistics"]["n15"]["B3"]
    assert stats["bootstrap"]["RDR_agg"]["valid_draws"] == 10000
    assert "p_holm" in stats["mcnemar"]["SVR"] and "p_holm" in stats["wilcoxon"]["Regret"]
    for name in ("Macro", "Pure-SK", "PhysRes-SK", "Pretrained-DeepEns"):
        assert doc["proxy_fidelity"]["metrics"][name]["24"]["n_total"] == 384
    seal = core.seal_path(tmp_path / "bund_ta_val_search", "n15", "B3")
    old, corrupt = read(seal), read(seal)
    corrupt["decisions"][0]["paid_keys"][0][-1] = h["final_evaluation_seeds"][0]
    del corrupt["seal_sha256"]
    write(seal, core.sealed(corrupt, "seal_sha256"))
    with pytest.raises(ValueError, match="leak"):
        run("gate5")
    write(seal, old)
    report["platform"] = "wrong"
    write(bank / "track_a_evaluation.json", report)
    write(bank / "track_a_evaluation.json.sha256", sha(bank / "track_a_evaluation.json"))
    with pytest.raises(ValueError, match="platform"):
        run("gate5")


@pytest.fixture
def u3b_branch(tmp_path, monkeypatch):
    threads = 1 if sys.platform == "linux" else 8
    rows = list(range(10))
    job = dict(action="u3b", rows=rows, seed=1, simulation_threads=threads, population_sha256=digest(rows))
    process = dict(threads=threads, exit_code=0, affinity={"cpu": 16, "last_mask": [16]})
    products = {"people.mmdb": "db"}
    write(tmp_path / "gate1_process.json", process)
    write(tmp_path / "gate1_files.json", products)
    stats = dict(surface={}, queues={}, control_counts={"S0": 1, "N1": 1, "41": 1})
    monkeypatch.setattr(bund, "_measure_branch", lambda *args: stats)
    monkeypatch.setattr(bund, "_facility_rows", lambda *args: [dict(exceedance=False) for _ in range(31)])
    monkeypatch.setattr(core, "signed_archive_outcome", lambda *args: None)
    cfg = dict(primary_terminal_s=60, persistence_s=10, resource_units={"u3b": 1}, resource_budget=1)

    def prepare(alive=0, outside=0, residual=0, **changes):
        born = len(rows) - outside
        result = dict(born=born, exits=born - alive, alive=alive, outside=outside, failed=0,
                      travel_s=123, anomalies=dict(reversals=2, partial=0, closed=0))
        result.update(changes)
        native = dict(success=True, issues=[], simulation_threads=threads, native_database_sha256="db",
                      born=result["born"], exits=result["exits"], remaining=alive, outside=outside,
                      failed=result["failed"], snapshots={}, states=[])
        write(tmp_path / "gate1_receipt.json", native)
        native.update(seed=1, action="u3b", population_sha256=digest(rows),
                      max_mass_residual=residual, anomalies=result["anomalies"])
        receipt = dict(receipt=native, process=process, products=products)
        (tmp_path / "frames.csv").write_text(
            "frame,due,born,exits,outside,live,dwell\n0,0,0,0,0,0,0\n"
            f"1,{10 + residual},{born},{born - alive},{outside},{alive},0\n"
        )
        monkeypatch.setattr(bund.audit, "verify", lambda *args: (result, [], None))
        return (
            lambda: bund.verify_receipt(receipt, 1, "u3b", threads, digest(rows), sys.platform),
            lambda: bund.replay_track_a_branch(tmp_path, job, cfg),
        )

    return prepare


@pytest.mark.parametrize("alive,outside,partial,reversals", [(0, 0, 0, 2), (4, 0, 2, 3), (1, 0, 0, 0), (0, 2, 0, 0)])
def test_u3b_terminal_accounting(u3b_branch, alive, outside, partial, reversals):
    anomalies = dict(reversals=reversals, partial=partial, closed=0)
    verify, replay = u3b_branch(alive, outside, anomalies=anomalies)
    verify()
    score, receipt, rows, summary = replay()
    assert score["J"] == 123 + 60 * (alive + outside)
    assert score["effective"] and len(rows) == 31
    assert not summary["clean"]
    assert (summary["alive"], summary["outside"]) == (alive, outside)
    assert summary["anomalies"] == receipt["receipt"]["anomalies"] == anomalies


@pytest.mark.parametrize("changes", [
    *[dict(anomalies={key: 1}) for key in ("closed", "missing_goal", "missing_visit", "unexpected", "partial")],
    dict(failed=1), dict(residual=1), dict(born=9), dict(exits=9), dict(alive=-1), dict(outside=-1),
])
def test_u3b_rejects_integrity_errors(u3b_branch, changes):
    verify, replay = u3b_branch(**changes)
    with pytest.raises(ValueError, match="Invalid Bund native receipt"):
        verify()
    with pytest.raises(ValueError, match="Invalid Bund branch"):
        replay()


@pytest.mark.parametrize("seconds", [9, 10])
def test_replay_native_format(inputs, tmp_path, seconds, monkeypatch):
    """One crowded 5 m F-K cell for exactly nine or ten seconds."""
    import sqlite3
    from contextlib import closing

    threads = 1 if sys.platform == "linux" else 8
    _, _, (net, _, targets, _) = inputs
    adapter = bund.BundSceneAdapter(ROOT, scene_id=bund.TRACK_A)
    cut, end, n = 900, 3900, 51
    exit_frame = cut + seconds * 5
    people = [dict(floor="MainPlatform", at=cut, goal="WT_park") for _ in range(n)]
    job = dict(
        rows=people,
        seed=1,
        action="u0",
        fps=5,
        prefix=180,
        duration=600,
        edges=net["edges"],
        channels=bund.demand.CHANNEL,
        targets=targets,
        simulation_threads=threads,
        population_sha256=digest(people),
    )
    write(tmp_path / "gate1_job.json", job)
    write(
        tmp_path / "gate1_process.json",
        dict(threads=threads, affinity={"cpu": 16, "last_mask": [16]}, exit_code=0, started_unix_ns=0, finished_unix_ns=10**9),
    )
    k = np.arange(end)
    born = (k >= cut) * n
    gone = (k >= exit_frame) * n
    zeros = np.zeros(end, int)
    np.savetxt(
        tmp_path / "frames.csv",
        np.column_stack([k, born, born, gone, zeros, born - gone, zeros]),
        fmt="%d",
        delimiter=",",
        header="frame,due,born,exits,outside,live,dwell",
    )
    (tmp_path / "events.csv").write_text(
        "frame,index,event,agent,detail\n"
        + "".join(f"{cut},{i},in,{i},MainPlatform\n{exit_frame},{i},out,{i},WT_park\n" for i in range(n))
    )
    samples = np.zeros(n * seconds, dtype=bund.measures.SAMPLES)
    samples["frame"] = np.repeat(np.arange(cut + 4, exit_frame, 5), n)
    samples["idx"] = np.tile(np.arange(n), seconds)
    samples["x"] = 62
    samples["z"] = 119
    samples.tofile(tmp_path / "samples.bin")
    gates = {}
    with closing(sqlite3.connect(tmp_path / "people.mmdb")) as db:
        db.executescript("""
        CREATE TABLE Population(FrameNumber,PopulationCount);
        CREATE TABLE ObjectDB(ObjectID,ObjectName);
        CREATE TABLE AgentInfo(AgentID,DistanceTraveled);
        CREATE TABLE CurrentFloorStatesRTree(AgentID,FirstFrame,LastFrame,CurrentFloor);
        CREATE TABLE TargetActorStatesRTree(AgentID,FirstFrame,LastFrame,TargetActorID);
        CREATE TABLE BallGateStatesRTree(ObjectID,FirstFrame,LastFrame,GateState);
        CREATE TABLE BoxGateStatesRTree(ObjectID,FirstFrame,LastFrame,GateState);
        INSERT INTO ObjectDB VALUES (1,'MainPlatform'),(2,'WT_park');
        """)
        db.executemany(
            "INSERT INTO Population VALUES (?,?)",
            [(i, n if cut <= i <= exit_frame else 0) for i in range(end)],
        )
        for i in range(n):
            db.execute("INSERT INTO AgentInfo VALUES (?,1)", (i,))
            db.execute("INSERT INTO CurrentFloorStatesRTree VALUES (?,?,?,1)", (i, cut, exit_frame))
            db.execute("INSERT INTO TargetActorStatesRTree VALUES (?,?,?,2)", (i, cut, exit_frame))
        for oid, (name, ch) in enumerate(job["channels"].items(), 3):
            db.execute("INSERT INTO ObjectDB VALUES (?,?)", (oid, name))
            for side, kind in enumerate(("Ball", "Box")):
                if bund.rules.controlled(ch, name, side):
                    gates[name + str(side)] = kind
                    for start in range(0, end, 5):
                        val = 2 * bund.rules.admission("u0", ch, side, (start - cut) // 5)
                        db.execute(
                            f"INSERT INTO {kind}GateStatesRTree VALUES (?,?,?,?)",
                            (oid, start, start + 4, val),
                        )
        db.commit()
    write(
        tmp_path / "gate1_receipt.json",
        dict(
            success=True,
            issues=[],
            simulation_threads=threads,
            native_database_sha256=sha(tmp_path / "people.mmdb"),
            born=n,
            exits=n,
            remaining=0,
            outside=0,
            failed=0,
            gate_ends=gates,
            gate_checks=end * 16,
            snapshots={},
            states=[],
            prefix_sha256="prefix",
        ),
    )
    write(
        tmp_path / "gate1_files.json",
        {key: sha(tmp_path / key) for key in (*bund.backend.PRODUCTS, "gate1_receipt.json")},
    )
    score, receipt, rows, stats = bund.replay_track_a_branch(tmp_path, job, adapter.capacity)
    driver = replace(bund.driver(), native_executor=ThreadPoolExecutor)
    ctx = SimpleNamespace(adapter=adapter, driver=driver, workers=2)
    assert callable(driver.run_native)
    pickle.dumps(driver.replay_task(ctx, tmp_path, job, None))
    monkeypatch.setattr(bund, "_run", lambda folder, spec: None)
    assert bund._batch(ctx, [(tmp_path, job)]) == [(score, receipt, rows, stats)]
    assert score == dict(margin=int(seconds == 10), J=n * seconds, effective=True)
    assert stats["surface"]["MainPlatform"]["by_zone"]["H"]["sustained"] == seconds
    assert stats["surface"]["MainPlatform"]["cell_m"] == 5
    assert stats["clean"] and receipt["receipt"]["max_mass_residual"] == 0
    expected = bund.expected_facilities(SimpleNamespace(adapter=adapter))
    assert sorted((r["facility"], r["metric"]) for r in rows) == expected
    signed = core.signed_archive_outcome(
        core.BranchOutcome(**score, facility_summaries=rows), adapter.duration_thresholds
    )
    assert (signed.margin > 0) == bool(score["margin"])
    seeds = range(5)
    core.metrics.paired_facts_v2(
        {
            "u0": [
                core.metrics.NativeOrderV2(seed, job["population_sha256"], tuple(rows), score["J"], False)
                for seed in seeds
            ]
        },
        seeds,
        expected_facilities=expected,
    )
    stats["queues"]["N0"].update(peak_tail=30, spill_s=seconds, first_s=1, cumulative_s=seconds)
    rows = bund._facility_rows(job, [[i, "N", 0, 10, 11] for i in range(330)], stats, adapter.capacity)
    by_name = {r["facility"]: r for r in rows}
    assert by_name["N"]["exceedance"] and by_name["N"]["threshold"] == 329
    assert by_name["N0"]["exceedance"] == (seconds == 10)
    counts = stats["control_counts"]
    assert not any(counts.values())
    events = [[0, "N", 1, 65 * 5, 400], [1, "S", 0, 65 * 5, 400]]
    for aid in adapter.actions[1:]:
        assert not bund._effective(aid, stats, events, {}, adapter.capacity)
    counts.update({"51": 1, "60": 1, "S0": 1, "N1": 1})
    for aid in adapter.actions[1:]:
        assert bund._effective(aid, stats, events, {}, adapter.capacity)
        assert not bund._effective(aid, stats, events, {"closed": 1}, adapter.capacity)
        assert not bund._effective(aid, stats, events, {}, dict(adapter.capacity, resource_budget=0))
    for aid in ("east40", "west40"):
        assert not bund._effective(aid, stats, [[0, "N", 1, 5, 45]], {}, adapter.capacity)
