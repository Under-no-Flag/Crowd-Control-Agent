"""Offline contracts for the prospective Bund v4 library. No holdout archives."""
from collections import Counter
import csv
from copy import deepcopy
import json
from math import exp
from pathlib import Path, PurePosixPath
from types import SimpleNamespace

import pytest
from shapely.geometry import LineString, Point, shape

from crowd_control_agent.cli import main
from crowd_control_agent.experiments import track_a_v4_blind_bund_v4 as blind
from crowd_control_agent.experiments.track_a import bund_v4 as v, common, phase3_core as core
from crowd_control_agent.provenance import digest, read, sha, write
from crowd_control_agent.simulation.waterfront.geometry_v4 import OUTER_EXITS_V4, peace_hotel_building_footprint

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config/experiments"
W = CONFIG / "waterfront"
P = CONFIG / "presets"
HIST = read(W / "histories_track_a_v4.json")
ROWS = HIST["histories"]
PROTOCOL = read(W / "protocol_track_a_v4.json")
ADAPTER = v.BundV4SceneAdapter(ROOT)
SEARCH = read(P / "bund_v4_ta_val_v4_search.json")


def test_csv_registration():
    table = next((ROOT / "doc/plans").glob("2026-12-25_*R4_v4*.csv"))
    with table.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    registration = common.validate_and_enroll(HIST, PROTOCOL, active_splits=common.SPLITS)
    assert len(rows) == len(registration["enrolled"]) == 46
    assert Counter(h["split"] for h in ROWS) == dict(calibration=10, validation=24, ood=12)
    assert len({digest(h["demand"]["preissue"]) for h in ROWS}) == 46
    assert len({h["family"] for h in ROWS}) == 46
    assert len(registration["stratum_counts"]["validation"]) == 4
    for row, h, entry in zip(rows, ROWS, registration["enrolled"], strict=True):
        assert h["id"] == row["history_id"] and h["split"] == row["split"]
        assert h["family"] == f'bnd4v4-{h["split"]}-{h["id"][-2:]}'
        assert entry["source_stratum"] == row["stratum"]
        assert h["history_seed"] == int(row["history_seed"])
        for name, offset, n in (("search", 10, 8), ("label_certification", 20, 5), ("final_evaluation", 30, 5)):
            assert h[name + "_seeds"] == [h["history_seed"] + offset + i for i in range(n)]
        d = h["demand"]
        assert d["network_variant"] == "bund_v2041_v4"
        assert d["visible_upper_stock"] == dict(zip(("V1", "V2", "V3"), map(int, row["visible_V1_V2_V3"].split("/"))))
        assert d.get("closed_stair", "") == row["ood_closed_stair"]
        assert ("closed_stair" in d) == (h["split"] == "ood")
        for name in ("crossing_window_s", "westbound_extra_people", "lower_to_upper_people",
                     "promenade_lateral_people", "eastbound_upper_share"):
            assert d[name] == json.loads(row[name])
        pre = d["preissue"]
        assert [pre[k + "_rate_people_min"] for k in ("east_crossing", "west_crossing", "promenade")] == list(
            map(float, row["preissue_E_W_P_per_min"].split("/")))
        for k in ("stock_b1_slope", "stock_b23_slope"):
            assert pre[k] == float(row[k])
        forecast = d["future_forecast"]
        for key, col in zip(v.FEATURES_V4, ("blind_b1", "blind_b23", "dwell_s", "west_exit_scale", "eastbound")):
            assert forecast[key] == {k: json.loads(row[col + "_" + k]) for k in ("point", "range")}
        assert forecast["core_surge_load_people"] == {"point": int(row["core_surge_load_point"])}

    def seeds(histories):
        return {seed for h in histories for seed in
                [h["history_seed"], *h["search_seeds"], *h["label_certification_seeds"], *h["final_evaluation_seeds"]]}
    assert seeds(ROWS).isdisjoint(seeds(read(W / "histories_track_a_v1.json")["histories"]))


def test_roster_and_routes():
    cfg = read(P / "bund_v4_ta_cal.json")
    geo = v._geometry(ROOT, cfg, ADAPTER)
    h = ROWS[9]
    state = {k: hi for k, (_, hi) in PROTOCOL["feature_bounds"].items()}
    seed = h["history_seed"]
    ctx = SimpleNamespace(geometry=geo, histories={h["id"]: h}, protocol=PROTOCOL, adapter=ADAPTER,
                          threads=8, preset=cfg)
    prefix = v._job(ctx, h["id"], state, seed, "u0", prefix_only=True)["rows"]
    assert all(r["at"] < 900 for r in prefix)
    sample = v.population_track_a_v4(geo["polys"], geo["targets"], h, state, seed, PROTOCOL)
    _, geo["orders"], lag = v.real_v4._screen_v4(geo["net"], geo["polys"], geo["targets"], sample)
    assert 300 + max(lag.values()) / 1.25 + 30 < 600
    for a in v.ACTIONS_V4:
        job = v._job(ctx, h["id"], state, seed, a)
        assert digest(prefix) == job["prefix_roster_digest"]
        assert [r for r in job["rows"] if r["at"] < 900] == prefix
    counts = Counter(r["group"] for r in sample)
    assert [counts[f"up_B{i}"] for i in (1, 2, 3)] == [930, 843, 397]
    assert all(r["release"] > 900 for r in sample if r["kind"] == "upper")
    assert all(r["goal"] in OUTER_EXITS_V4 and geo["polys"][r["floor"]].contains(
        Point(r["xyz"][::2])) for r in sample)
    assert {r["group"] for r in sample if r["at"] >= 900} >= {
        "east_up_n", "east_up_s4", "east_up_s7", "east_lo", "lo_up_n", "lo_up_s4", "lo_up_s7", "lo_up_s"}
    for group, _, _, goal, key in v.LEADS:
        row = next(r for r in prefix if r["group"] == group)
        assert row["floor"] == "LowerPromenade" and row["goal"] == goal
        camera = geo["cameras"][key]
        k = camera["axis"]
        line = LineString([([camera["line"], camera["center"] + sign * camera["half_width"]])[::1-2*k]
                           for sign in (-1, 1)])
        leg = LineString([row["xyz"][::2], geo["targets"][goal]["xyz"][::2]])
        assert leg.crosses(line) and geo["polys"]["LowerPromenade"].contains(leg.intersection(line))
    changed = v.population_track_a_v4(geo["polys"], geo["targets"], h, dict(state, upper_residual_dwell_s=38),
                                      seed, PROTOCOL, prefix_only=True)
    assert [dict(r, release=0) for r in changed] == [dict(r, release=0) for r in prefix]


def test_macro_feedback_and_rectangles():
    pool = []
    for i, h in enumerate(ROWS[:10]):
        state = v.hidden_truth_state(h, PROTOCOL, mode="nominal")
        world = core.WorldState(i, state, tuple(state.values()), 0.)
        pool.append(world)
        task = SimpleNamespace(metadata=h["demand"])
        y = [ADAPTER.predict_macro(task, world, a) for a in v.ACTIONS_V4]
        if i < 2:
            assert y[0].margin < 0 and all(y[0].J < r.J for r in y[1:])
        elif i < 5:
            assert y[3].J < y[2].J
        elif i < 8:
            assert y[2].margin < y[3].margin
        else:
            assert all(r.margin > 0 for r in y)
    readings = [dict(camera=c, observed_at=t, available_at=t, occupancy_people=t,
                     forward_crossings_people=2, reverse_crossings_people=3)
                for t in (10, 20) for c in v.PUBLIC_CAMERAS_V4]
    task = SimpleNamespace(pool=pool, tau_cond=.2, observation=SimpleNamespace(readings=readings))
    signals = ADAPTER.extract_feedback_signals(task)
    assert len(signals) == 15
    for c in v.PUBLIC_CAMERAS_V4:
        assert signals[c + "/occupancy_people"] == pytest.approx(20 - 10 * exp(-10/15))
    rule = ADAPTER.build_verification_rule(task, "u3", [0, 1])
    assert set(rule["covered_world_ids"]) == {0, 1} and rule["pool_purity"] == 1.
    assert "upper_residual_dwell_s" not in rule["thresholds"]
    assert ADAPTER.build_verification_rule(task, "u2", [1]) is None


def test_cli_plans(capsys):
    files = sorted(P.glob("bund_v4_*.json"))
    assert len(files) == 14
    for file in files:
        cfg = read(file)
        assert cfg["model_sha256"] == sha(ROOT / cfg["model"]) == v.MODEL_SHA
        main(["plan", "--workspace", str(ROOT), "--preset", file.stem])
        plan = json.loads(capsys.readouterr().out)
        if file.stem.endswith("_p1"):
            assert plan["total_prefixes"] == 40
        if file.stem.endswith(("_v4_search", "_v5_search")):
            expected = sha(CONFIG / "protocols/paper_b_v4_bund_v4_addendum.json")
            assert plan["preset"]["expected_addendum_sha256"] == plan["addendum_sha256"] == expected
            if file.stem.endswith("_v4_search"):
                assert plan["preset"]["addendum_pending"] is False
            else:
                assert plan["variants"] == ["V5", "V5a"]
                assert plan["longest_mmdb_path"] == 0
            assert plan["calibrated_radius"] == pytest.approx(0.3984301633908934)
            assert plan["cache_only"] and plan["native_runs"] == 0
        else:
            assert plan["longest_mmdb_path"] < 185
        if file.stem.endswith("_ood"):
            assert plan["all_detours_connected"] and plan["ood_histories"] == 12
        base = PurePosixPath("/media/administrator/本地磁盘/cca_nb") / file.stem
        for suffix in ("t/n15/bnd4v4-v24/s7/w31/u5", "b/bnd4v4-v24/o4/w31/u5", "p/bnd4v4-c10/s1_o1"):
            assert len("Z:" + str(base / suffix / "people.mmdb")) < 185


def test_blind_fails_closed(sandbox):
    args = SimpleNamespace(stage="collect", out=sandbox, workspace=ROOT)
    with pytest.raises(ValueError, match="Changed Bund addendum"):
        blind.command(args, dict(SEARCH, expected_addendum_sha256="0" * 64))
    args.stage = "evaluate"
    with pytest.raises(ValueError, match="Gate 5"):
        blind.command(args, SEARCH)
    args.stage, args.workers = "run", None
    with pytest.raises(ValueError, match="Gate C"):
        v.command(args, read(P / "bund_v4_ta_val.json"))



@pytest.fixture
def sandbox():
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as directory:
        yield Path(directory)


def synthetic_score(wi):
    # 10 status quo, 6 infeasible, 8 north-only, 8 climb-only in each history.
    winner = "u3" if 16 <= wi < 24 else "u2" if wi >= 24 else None
    doc = dict(scores={}, facility_summaries={}, zone_metrics={})
    channels = v.real_v4.channel_diagnostics([])
    for a in v.ACTIONS_V4:
        unsafe = wi >= 10 and a != winner
        rows = []
        for facility, metric in v.bund.expected_facilities(SimpleNamespace(adapter=ADAPTER)):
            fail = unsafe and facility == "NJ_Ground"
            seconds = 12 if fail else 0
            threshold = (ADAPTER.capacity["service_reference_60s"][facility] if metric == "rolling_flow"
                         else 25 if metric == "spillback_people" else 10)
            rows.append(dict(facility=facility, metric=metric, value=seconds, threshold=threshold,
                             exceedance=fail, max_continuous_s=seconds, cumulative_s=seconds,
                             first_exceed_s=0 if fail else None, phase="during_control" if fail else "none",
                             grid_complete=True))
        score = dict(J=10000 + int(a[1:]), margin=int(unsafe), effective=True)
        core.add_signed(doc, a, score, rows, ADAPTER)
        doc["scores"][a] = score
        doc["facility_summaries"][a] = rows
        doc["zone_metrics"][a] = dict(peace_hotel_hits=0, outer_exits_only=True, channel_diagnostics=channels,
                                      prefix_sha256="a"*64, packet_sha256="b"*64, prefix_roster_digest="c"*64)
    return doc


def test_gate_archive_and_failures(sandbox):
    histories = {h["id"]: h for h in ROWS[:10]}
    bank = sandbox / "bund_v4_ta_cal"
    records, audits, scores = [], [], []
    frozen = v._freeze_v4(ROOT)
    rule = v.metrics.Rule(**frozen["evaluation_system"]["modes"]["M-Mitig"])
    for wi in range(32):
        template = synthetic_score(wi)
        for hid, h in histories.items():
            row = dict(template, history_id=hid, world_index=wi, order_index=0,
                       split="calibration", seed=h["search_seeds"][0])
            write(bank / "scores" / hid / "o0" / f"w{wi}.json", core.sealed(row, "score_sha256"))
            records.append(v._state_record(row, ADAPTER, rule))
            audits.append(deepcopy(row["zone_metrics"]))
            scores.append(row["scores"])
    band = core.action_band(scores, v.ACTIONS_V4)
    report = dict(core.provenance(ROOT, read(P / "bund_v4_ta_cal.json"), 1),
                  id=bank.name, seed_stream="search", orders=1, pool_size=32, actions=6,
                  results=dict.fromkeys(histories), model_sha256=v.MODEL_SHA, action_band_audit=band)
    core.seal_archive(bank, "track_a_evaluation.json", report, ("scores",))
    args = SimpleNamespace(stage="evaluate", workspace=ROOT, out=sandbox, workers=None)
    gate = v.command(args, read(P / "bund_v4_ta_gate_cal.json"))
    assert gate["passed"] and gate == v.require_gate_c(sandbox)
    assert gate["metrics"]["opp_rate"] == .5 and gate["channel_diagnostics_branches"] == 1920
    dominated = [dict(r, feasible_actions=["u2"] if r["feasible_actions"] else []) for r in records]
    assert not v.evaluate_gate_c(dominated, audits, band)["passed"]
    for field, value, check in (("peace_hotel_hits", 1, "peace_hotel"),
                                ("packet_sha256", "x", "identical_prefix"),
                                ("outer_exits_only", False, "outer_exits"),
                                ("channel_diagnostics", {}, "channel_diagnostics")):
        altered = deepcopy(audits[0])
        altered["u1"][field] = value
        failed = v.evaluate_gate_c(records, [altered, *audits[1:]], band)
        assert not failed["passed"] and check in failed["failed_gates"]
    assert not v.evaluate_gate_c(records, audits, {**band, "u1": {"safe_rate": .1}})["passed"]


def test_verified_addendum_and_seal(sandbox):
    frozen = v._freeze_v4(ROOT)
    path = sandbox / "addendum.json"
    doc = dict(schema="paper_b_v4_bund_v4_addendum_v1", scene="bund_v4", scene_id=v.TRACK_A_V4,
               calibrated_radius=.8, source_freeze_v2_sha256=SEARCH["expected_freeze_sha256"],
               source_freeze_v1_sha256=core.EXPECTED, monitors_and_actions=dict(soft=["rolling_flow"]),
               holdout_blind_attestation=dict(bund_validation_or_truth_viewed=False, gate5_released_for_holdout=False))
    write(path, doc)
    cfg = dict(SEARCH, addendum_config=str(path), expected_addendum_sha256=sha(path), addendum_pending=False)
    assert blind._addendum(ROOT, cfg, frozen) == doc
    methods = blind._methods(cfg, frozen, doc)
    assert len(methods) == 4
    blind._seal(sandbox, cfg, SimpleNamespace(binding="binding"), 32, "n15", methods[0][0], [])
    assert (sandbox / "seals_v4/bund_v4/B32/n15/B3-Mitig.seal.json").is_file()
    write(path, dict(doc, calibrated_radius=1.2))
    with pytest.raises(ValueError, match="Changed Bund addendum"):
        blind._addendum(ROOT, cfg, frozen)



def test_public_replay_queries_only_search_stream():
    from dataclasses import replace
    h = ROWS[4]
    worlds = [dict(state=v.hidden_truth_state(dict(h, history_seed=h["history_seed"] + i), PROTOCOL),
                   distance=float(i)) for i in range(32)]
    pool = dict(history_id=h["id"], split="calibration", source_stratum="mid_north_evac",
                pool=dict(worlds=worlds), calibration=dict(feature_bounds=PROTOCOL["feature_bounds"]),
                released_samples=[dict(camera=c, observed_at=10, available_at=10, occupancy_people=8)
                                  for c in v.PUBLIC_CAMERAS_V4])
    task = v.build_bund_benchmark_task(pool, h, ADAPTER.scene, PROTOCOL, ADAPTER, noise=.15, budget=32)
    public = replace(task, certification_seeds=())
    macro = blind._HistoryMacro(ADAPTER, public)
    ctx = SimpleNamespace(driver=v.driver(), adapter=ADAPTER)
    registry = blind.builtin_method_registry(include_v4=True)
    methods = blind._methods(SEARCH, v._freeze_v4(ROOT), dict(calibrated_radius=1.))

    def miss(key):
        assert key[4] in task.search_seeds
        raise core._CacheMissError(key)

    for method in methods:
        result, missing = blind._replay(ctx, SimpleNamespace(get=miss), registry, "n15", macro, method, 32)
        assert result is None and len(missing) == 1


@pytest.fixture(scope="module")
def synthetic_p1_report():
    from concurrent.futures import ThreadPoolExecutor
    from tempfile import TemporaryDirectory

    def observe(ctx, folder, job):
        groups = Counter(r["group"] for r in job["rows"])
        assert job["duration"] == 0
        # Deliberately synthetic counting lines. Only tests operator design.
        counts = [groups[g] for g in ("east_pre", "west_pre", "pre_b1_apron", "pre_b23_foot",
                                      "up_V1", "up_V2", "up_V3")]
        return dict(issue_time=180, observations=[
            dict(camera=c, observed_at=180, available_at=180, occupancy_people=n)
            for c, n in zip(v.PUBLIC_CAMERAS_V4, counts)])

    with pytest.MonkeyPatch.context() as monkeypatch, TemporaryDirectory() as directory:
        monkeypatch.setattr(v, "_observe", observe)
        monkeypatch.setattr(v, "_pilot_crossings", lambda folder, job: dict(C3=1, C4=1))
        monkeypatch.setattr(v, "_prepare", lambda ctx: {})
        monkeypatch.setattr(core, "executor", lambda wine, n: ThreadPoolExecutor(n))
        args = SimpleNamespace(stage="run", out=Path(directory), workspace=ROOT, workers=1)
        preset = read(P / "bund_v4_ta_p1.json")
        assert preset["remaining_dwell_s"] == 90
        return v.command(args, preset)


def test_prefix_operator_with_synthetic_counts(synthetic_p1_report):
    report = synthetic_p1_report
    assert report["identifiability"]["effective_rank"] >= 3


def test_prefix_loo_coverage_with_fixed_dwell(synthetic_p1_report):
    report = synthetic_p1_report
    assert report["total_prefixes"] == 40
    assert report["loo_cases"] == 80  # Clean and noisy readings for each prefix.
    assert report["identifiability_passed"]
    assert report["identifiability"]["zero_sensitivity_dims"] == ["upper_residual_dwell_s"]
    assert report["loo_coverage_rate"] > 0.70



def test_peace_hotel_overlap_excludes_sidewalk(sandbox):
    import numpy as np
    from shapely import union_all

    overlay = read(ROOT / "config/geometry/bund_v2041_v4_overlay.json")
    cut = overlay["peace_hotel_cutouts"]
    north = shape(cut["peace_hotel_north"])
    south = shape(cut["peace_hotel_south"])
    raw = union_all([north, south, *(shape(a) for a in cut["peace_hotel_annexes"].values())])
    footprint = shape(peace_hotel_building_footprint(overlay))
    buffered = shape(cut["cutout_union_buffered_015m"])
    assert raw.area == pytest.approx(6214.22, abs=0.01)
    assert footprint.area == pytest.approx(5904.7, abs=0.2)
    assert raw.contains_properly(footprint)
    assert buffered.contains_properly(footprint)
    hotel = v._geometry(ROOT, read(P / "bund_v4_ta_cal.json"), ADAPTER)["hotel"]
    assert shape(hotel).equals(footprint)

    sidewalk = Point(-51.182, -21.737)
    assert buffered.contains(sidewalk)
    assert raw.disjoint(sidewalk)
    corner = Point(-24.51, 17.78)
    assert raw.contains(corner)
    assert raw.boundary.distance(corner) < 0.50
    interiors = [north.representative_point(), south.representative_point()]
    assert all(footprint.contains(point) for point in interiors)
    for point, hits in [(sidewalk, 0), (corner, 0), (interiors[0], 1), (interiors[1], 1)]:
        sample = np.array([(0, 0, point.x, -1., point.y, 1., 0)], dtype=v.bund.measures.SAMPLES)
        sample.tofile(sandbox / "samples.bin")
        assert v.real_v4._peace_hotel_hits(sandbox, hotel) == hits


def test_pilot_crossings_use_roster_ids_and_camera_windows(sandbox):
    import numpy as np
    geo = v._geometry(ROOT, read(P / "bund_v4_ta_cal.json"), ADAPTER)
    rows = [dict(group=g) for g in ("pre_b1_apron", "pre_b23_foot", "other")]
    data = np.array([(4, 0, 24, .13, -6, 1., 0), (9, 0, 26, .13, -7, 1., 0),
                     (4, 1, 45, .13, 23, 1., 0), (9, 1, 45, .13, 25, 1., 0),
                     (4, 2, 24, .13, -6, 1., 0), (9, 2, 26, .13, -7, 1., 0)],
                    dtype=v.bund.measures.SAMPLES)
    job = dict(rows=rows, cameras=geo["cameras"])
    data.tofile(sandbox / "samples.bin")
    assert v._pilot_crossings(sandbox, job) == dict(C3=1, C4=1)
    data["x"][3] = 60
    data["z"][1] = -30
    data.tofile(sandbox / "samples.bin")
    assert v._pilot_crossings(sandbox, job) == dict(C3=0, C4=0)



def test_prefix_packet_from_sealed_native_format(monkeypatch, sandbox):
    import numpy as np
    cfg = read(P / "bund_v4_ta_p1.json")
    geo = v._geometry(ROOT, cfg, ADAPTER)
    h = ROWS[0]
    ctx = SimpleNamespace(geometry=geo, histories={h["id"]: h}, protocol=PROTOCOL,
                          adapter=ADAPTER, threads=8, preset=cfg)
    job = v._job(ctx, h["id"], v.hidden_truth_state(h, PROTOCOL, mode="nominal"),
                 h["history_seed"], "u0", prefix_only=True)
    # Synthetic files exercise the native handoff and the real seven-camera decoder.
    monkeypatch.setattr(v, "_run", lambda *args: None)
    monkeypatch.setattr(v.sys, "platform", "win32")
    write(sandbox / "gate1_job.json", v.bund._native_job(job))
    write(sandbox / "gate1_process.json", dict(exit_code=0, threads=8))
    (sandbox / "people.mmdb").write_bytes(b"fixture")
    write(sandbox / "gate1_receipt.json", dict(success=True, issues=[], simulation_threads=8, failed=0,
          native_database_sha256=sha(sandbox / "people.mmdb"), gate_ends=list(range(16)), gate_checks=14400))
    (sandbox / "frames.csv").write_text("frame,due,born,exits,outside,live,dwell\n" +
                                       "".join(f"{i},1,1,0,0,1,0\n" for i in range(900)))
    (sandbox / "events.csv").write_text("frame,index,event,agent,detail\n0,0,in,1,LowerPromenade\n")
    np.array([(i, 0, 24 if i < 9 else 26, .13, -6, 1., 0) for i in range(4, 900, 5)],
             dtype=v.bund.measures.SAMPLES).tofile(sandbox / "samples.bin")
    write(sandbox / "gate1_files.json", {k: sha(sandbox / k) for k in (*v.backend.PRODUCTS, "gate1_receipt.json")})
    packet = v._observe(ctx, sandbox, job)
    assert Counter(r["camera"] for r in packet["observations"]) == dict.fromkeys(v.PUBLIC_CAMERAS_V4, 18)
    assert all(r["available_at"] <= 180 for r in packet["observations"])
    assert sum(r["forward_crossings_people"] for r in packet["observations"] if r["camera"] == "ChenYi_Apron") == 1

