"""Itaewon v2.1 protocol and B1–B7 integration, with no native execution."""

from argparse import Namespace
from collections import Counter
from dataclasses import replace
from hashlib import sha256
from heapq import heappop, heappush
from math import dist, isclose
from pathlib import Path
from random import Random
from statistics import correlation

import numpy as np
import pytest

from crowd_control_agent.analysis.facility_exceedance import facility_record, signed_facility_margins
from crowd_control_agent.evaluation.urban_gate2_replay import persistent
from crowd_control_agent.experiments import (
    calibration_v2_probe, itaewon_macro_precheck as macro, native_dual_track_bank as bank,
    track_b_regime_probe as stress, urban_prefix_calibration, versioned_native_inputs,
)
from crowd_control_agent.methods.assessment.paper_b_v2 import (
    B1Calibration, DeepEnsCalibrationRecord, FeedbackBand, builtin_method_registry, run_method, train_b5_deep_ensemble,
)
from crowd_control_agent.methods.assessment.paper_b_v2.adapters import builtin_registry, load_itaewon_task_from_bank
from crowd_control_agent.methods.assessment.paper_b_v2.adapters.itaewon import (
    FEATURES, NATIVE_STATION_PULSES, V2, V21, ItaewonSceneAdapter, _station_outside_margin,
)
from crowd_control_agent.methods.assessment.paper_b_v2.contracts import BranchOutcome, ObservationPacket, WorldState
from crowd_control_agent.methods.assessment.paper_b_v2.deep_ens import DEFAULT_ALPHAPOSE, _binding, _context
from crowd_control_agent.provenance import digest, read, sha, write
from crowd_control_agent.simulation import resident_placement, urban_gate1


ROOT = Path(__file__).resolve().parents[1]
CFG = ROOT / "config/experiments"


def preset(suffix):
    return read(CFG / f"presets/paper_b_itaewon_v2_1_{suffix}.json")


def args(stage="plan", out=None):
    return Namespace(stage=stage, workspace=ROOT, out=out, workers=None, config=None, bank_dir=None,
                     initializer=None, assessment=None, policy=None, frozen_workspace=None, reference=None)


@pytest.fixture(autouse=True)
def prohibit_native(monkeypatch):
    def forbidden(*_a, **_kw):
        pytest.fail("Offline v2.1 tests cannot launch a native branch")

    monkeypatch.setattr(urban_gate1, "run_trial", forbidden)
    monkeypatch.setattr(urban_gate1, "run_native_job", forbidden)
    monkeypatch.setattr(resident_placement, "run_prepared", forbidden)


@pytest.fixture(scope="module")
def design():
    return versioned_native_inputs.read_design(ROOT, preset("cal32"))


@pytest.fixture(scope="module")
def tasks(design):
    _, protocol, histories = design
    adapter = ItaewonSceneAdapter(V21)
    enrolled = bank.enroll_native_dual_track(histories, protocol)["track_a"]
    rows = {h["id"]: h for split in ("calibration", "validation") for h in histories[split]}
    return {row["id"]: macro.screening_task(adapter, protocol, row, rows[row["id"]]) for row in enrolled}


def test_station_conservation_is_not_a_peak_or_nominal_storage_test():
    assert _station_outside_margin({0: 100}, control_frames=150, birth_ceiling=3,
                                   people=10, duration_s=30.) is None
    # A short, high peak separated by a gap must not inflate the qualified peak.
    assert _station_outside_margin({0: 100, **dict.fromkeys(range(40, 190), 3), 40: 13},
                                   control_frames=190, birth_ceiling=3, people=10, duration_s=30.) == 1e-4


@pytest.mark.parametrize("version", [V2, V21])
def test_analytical_station_bound_prunes_only_proven_overflow(version, tasks):
    scene = ItaewonSceneAdapter(version)
    seed_task = tasks["itw21-c07"]
    pulse = 9000  # synthetic hard stress; not a calibration-bank M/M-derived capacity
    vector = (65, 120, pulse, .5, 1.)
    world = WorldState(0, dict(zip(FEATURES, vector, strict=True)), vector, 0.)
    bounds = {**scene.feature_bounds, FEATURES[2]: (0, pulse)}
    demand = dict(seed_task.metadata["macro_demand"])
    demand.pop("extra_od_flows")
    demand.update(horizon_s=360, station_phase_s=10, station_width_s=1, station_interval_s=180)
    task = replace(seed_task, scene_id=version, pool=(world,), budget=12,
                   observation=ObservationPacket(180, (), FEATURES, bounds),
                   metadata={"macro_demand": demand,
                             "station_arrival_contract": NATIVE_STATION_PULSES})
    panel = {a: scene.predict_macro(task, world, a) for a in task.actions}
    certified = {a for a in task.actions if panel[a].conservation_margin_lower_bound is not None}
    assert certified == {"u3", "u4"}

    # Build an independent discrete ledger using the actual roster writer
    # and native scorer. Give it the most generous proven birth rate.
    s = read(CFG / "scenes" / f"itaewon_mode_b_{'v2' if version == V2 else 'v2_1'}.json")
    h = read(CFG / "heldout/paper_b_itaewon_mode_b_v2_1.json")["histories"][0]
    h["demand"]["preissue"].update(station_pulse_phase_s=10, station_pulse_width_s=1)
    forecast = h["demand"]["future_forecast"]
    forecast.update(station_interarrival_s=180, horizon_s=360)
    forecast.pop("extra_od_flows")
    roster = urban_gate1.build_roster(s, {"issue_s": 180}, h, dict(world.features))
    fps = urban_gate1.FPS
    start = 180*fps
    due = Counter(r["arrival_frame"] - start for r in roster
                  if r["origin"] == "S_STATION" and start <= r["arrival_frame"] < start + 360*fps)
    for birth_capacity in (scene._station_birth_ceiling, scene._station_birth_ceiling - 1):
        pending = 0
        outside = []
        for i in range(360*fps):
            pending = max(0, pending + due[i] - birth_capacity)
            outside.append(pending)
        qualifies = persistent(np.array([outside]) >= 10, 30*fps)[0]
        r = facility_record("station_upstream_outside_domain", "spillback_people", outside, 10, qualifies,
                            fps=fps, first_sample_s=180+1/fps, control_start_s=180, control_duration_s=360)
        native_margin, _ = signed_facility_margins([r], duration_thresholds=scene.duration_thresholds)
        for a in certified:
            assert .1 < panel[a].conservation_margin_lower_bound <= native_margin

    calls = []

    def native(hist, w, a, seed):
        calls.append(a)
        return BranchOutcome(native_margin if a in certified else -.8, 100., a != "u0")

    decision = run_method("ours_physres_active", task, scene, native)
    assert set(decision.diagnostics["pruned_actions"]) == certified
    assert not certified.intersection(calls)
    assert scene.predict_macro(replace(task, metadata={"macro_demand": task.metadata["macro_demand"]}),
                               world, "u3").conservation_margin_lower_bound is None


def test_frozen_v2_files_and_golden_rosters():
    frozen = {
        "scenes/itaewon_mode_b_v2.json": "23c7d6c3409045ae97c3e07cdbbeaaaf938c522fe9fa85a4133e916f70adc9c0",
        "scenes/itaewon_gate3_capacity_v2.json": "306115f18e8bbaa7c725c54e96252267b7bdcb8754e2dff289025aa930261678",
        "protocols/paper_b_itaewon_dual_track_v2.json": "3b734c668699a3819e479f25cb483cdc530643dac83bd92ee7d47dbd17263302",
        "heldout/paper_b_itaewon_mode_b.json": "a309bb388aa8e36fc4e9118af56cc8881bcab1d1ee6d2e055ef437b21eaf7a42",
    }
    for name, expected in frozen.items():
        assert sha256((CFG / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest() == expected
    s, q, d = (read(CFG / name) for name in (tuple(frozen)[0], tuple(frozen)[2], tuple(frozen)[3]))
    opts = {"issue_anchored_resident_dwell": True}
    rosters = [urban_gate1.build_roster(s, q, h, **opts) for h in d["histories"]]
    assert digest(rosters) == "4518806450d452afbefda70e05fcc9fe9cb7656e9e56f6e99171a46675997f8e"

    golden = {
        "regime_probe": ("5c21372b95c29b4d3816a4e6c44f2b811f2c736707fc45a337d35d3268dbec19",
                         "e72e7f6834fc2001b9d7f618d228f99944582a45bce2916374e4c4019b965f24"),
        "regime_probe_r2": ("99f8c422bc93ca1971041729354372e8b2a7be26905f7a22857a66e75838db40",
                            "119b51ad0e9302cf5ac4eb7af9477d326ade7226d452b67c4ece3014c9e55e01"),
        "regime_probe_r3": ("4f430bb9ddf8d0eb83f1838524d31812641481c48cce9ab5dfd03929dd4da7ad",
                            "fa5545c608d8b603f314aa10d3a07d19d65114e119a03de3bd7b218f6922a1f6"),
        "regime_probe_r4": ("ef77da88530dd5bc68f1f4596f631063f548e042dedcec7522aa7259d260774b",
                            "02a8135a3b3939e07257d2bfa28ecac5a4d37f41ebdfa5e64b1d41e024933261"),
        "regime_probe_r5": ("9b5fee20184464b1d156b9215771310861c79aa6e83ca239c5ab9afb84e7fcff",
                            "2e66d44b1a7c7904c7f73cbf74c7934940d6d69ca0e2ffb29e72eab4d8dd1cc0"),
        "r5b": ("70f2321b93db75bdfb4011e72c8ffc490517d2107e9051998829d68768156a50",
                "fc9ad48e41ef1f6226aed2c9fa5c83910d27618c171dc59ab686d2cd90e34341"),
        "r5c": ("c25487d5ff761c68e6c824cee44d33625ea9b3f393fd2994d0b66654c7bce312",
                "d08b64d316e6c81f95562bd2f7654da41c3a84b5abbbd8ef13169d68cae1f16e"),
    }
    for version, expected in golden.items():
        rosters, bindings = [], []
        for c in read(CFG / f"presets/paper_b_itaewon_track_b_{version}.json")["candidates"]:
            h = {"id": c["id"], "history_seed": c["seed"], "demand": c["demand"]}
            for i, k in enumerate(c["corner_states"]):
                rosters.append(urban_gate1.build_roster(s, q, h, stress._corner_world_payload(k), **opts))
                bindings.append(stress._binding("frozen", c, i, k))
        assert (digest(rosters), digest(bindings)) == expected
    v2 = ItaewonSceneAdapter(V2)
    assert not v2.context_bounds and "context_bounds" not in _binding(v2, v2.feature_bounds)
    legacy = read(CFG / "presets/paper_b_itaewon_dual_track_v2_cal32.json")
    assert bank.validate_preset(legacy) == bank.validate_preset({**legacy, "histories_file": None, "active_histories": None})


def test_presets_geometry_histories_and_isolation(design):
    scene, q, splits = design
    old_s = read(CFG / "scenes/itaewon_mode_b_v2.json")
    old_c = read(CFG / "scenes/itaewon_gate3_capacity_v2.json")
    new_c = read(CFG / "scenes/itaewon_gate3_capacity_v2_1.json")
    for field in ("model", "geometry", "actions", "zones"):
        assert scene[field] == old_s[field]
    for field in ("model", "geometry"):
        assert sha(ROOT / scene[field]) == scene[f"{field}_sha256"] == old_s[f"{field}_sha256"]
    assert {**new_c, "id": old_c["id"], "scene_id": old_c["scene_id"]} == old_c
    assert q["draw_namespace"] == "paper_b_itaewon_dual_track_v2_1"
    assert q["track_b"]["included_in_main_denominator"] is q["track_b"]["formal_benchmark_allowed"] is False
    assert q["track_a"]["admission_rule"] == "zero_rejection_on_quality_pass"
    assert {k: len(v) for k, v in splits.items()} == {"calibration": 10, "validation": 24, "ood": 12}
    families = [set(h["family"] for h in split) for split in splits.values()]
    assert len(set.union(*families)) == sum(map(len, families))
    fingerprints = {digest(h["demand"]["preissue"]) for rows in splits.values() for h in rows}
    assert len(fingerprints) == sum(map(len, splits.values()))
    all_seeds = []
    for (split, rows), letter in zip(splits.items(), "cvo", strict=True):
        assert {x["id"] for x in rows} == {f"itw21-{letter}{i:02}" for i in range(1, len(rows)+1)}
        for h in rows:
            assert h["split"] == split
            all_seeds.extend([h["history_seed"], *h["search_seeds"], *h["certification_seeds"], *h["evaluation_seeds"]])
            a, b = h["demand"]["future_forecast"]["extra_od_flows"]
            assert (a["origin"], b["origin"], a["destination"], b["destination"]) == ("S_STATION", "N_WEST", "N_WEST", "S_STATION")
            for row in (a, b):
                assert row["start_s"] == 180 and row["stop_s"] == 460 <= 540 - 50 - 30
                assert row["activity"] == "north_west_food_street" and row["dwell_frames"] == 0
                assert row["origin"] not in urban_gate1.ACTIVITY_NODES
    full = bank.enroll_native_dual_track(splits, q)
    all_seeds += [seed for row in full["track_a"] for group in row["streams"].values() for seed in group]
    assert len(all_seeds) == len(set(all_seeds))
    assert len(full["track_a"]) == 34 and not full["track_b"]["active"]
    assert Counter(r["source_stratum"] for r in full["track_a"] if r["split"] == "validation") == dict.fromkeys(
        ("low", "mid", "high", "extreme"), 6)
    prefix_plan = urban_prefix_calibration.command(args(), preset("prefix_cal"))
    assert preset("prefix_cal")["id"] == "i21p3"
    assert prefix_plan["native_prefix_jobs"] == 40
    assert prefix_plan["planned_people_mmdb_max_chars"] < 185
    for name, branches, n in (("pilot", 288, 4), ("cal32", 1920, 10), ("multi_pilot", 864, 4)):
        p = preset(name)
        assert p["prefix_archive"] == "v21/i21p3"
        plan = bank.command(args(), p)
        assert plan["planned_native_branches"] == branches and plan["track_a_histories"] == n
        assert plan["planned_people_mmdb_max_chars"] < 185
        assert plan["prefix_binding"] == prefix_plan["prefix_binding"]
        assert ROOT / p["prefix_archive"] / "release.json" == Path(prefix_plan["release"])
        assert plan["identifiability_pass"] is None
        with pytest.raises(ValueError, match="Longest planned people.mmdb"):
            bank.command(args(out=ROOT / ("x" * 100)), p)
    with pytest.raises(ValueError, match="inactive Track A"):
        bank.command(args(), {**preset("pilot"), "active_histories": ["itw21-o01"]})
    with pytest.raises(ValueError, match="Track B"):
        bank.command(args(), {**preset("pilot"), "active_tracks": [bank.TRACK_A, bank.TRACK_B]})

    geometry = read(ROOT / scene["geometry"])

    def shortest(start, end, omit=None):
        visited, queue = set(), [(0., start, ())]
        while queue:
            length, node, path = heappop(queue)
            if node in visited:
                continue
            visited.add(node)
            if node == end:
                return length, path
            for link in geometry["links"]:
                if link["id"] == omit or node not in (link["a"], link["b"]):
                    continue
                other = link["b"] if node == link["a"] else link["a"]
                edge_length = dist(geometry["nodes"][node], geometry["nodes"][other])
                heappush(queue, (length+edge_length, other, path+(link["id"],)))
        raise AssertionError("Unreachable registered OD")

    activity = urban_gate1.ACTIVITY_NODES["north_west_food_street"]
    direct = shortest("N_WEST", "S_STATION")[1]
    assert "western_bypass" in direct and "main_slope" not in direct
    approach, _ = shortest("N_WEST", activity)
    assert 64 < approach < 66
    for start, end in (("S_STATION", activity), (activity, "S_STATION")):
        normal_length, normal = shortest(start, end)
        detour_length, detour = shortest(start, end, "main_slope")
        assert "main_slope" in normal and "western_bypass" in detour
        assert 69 < detour_length - normal_length < 70


def test_multi_pilot_plans_three_independent_orders():
    p = preset("multi_pilot")
    assert p["id"] == "i21m" and p["active_splits"] == ["calibration"]
    assert p["active_histories"] == ["itw21-c02", "itw21-c05", "itw21-c07", "itw21-c09"]
    assert p["pool_size_override"] == 12 and p["certification_orders"] == 3
    assert p["dispatch_resources"]["disk_mb"] == 1536
    assert p["dispatch_resources"]["timeout_s"] == 1800
    design = bank._design(ROOT, bank.validate_preset(p), out=ROOT / "v21/i21m", planning=True)
    rows = design["track_a"]
    assert [r["id"] for r in rows] == p["active_histories"]
    assert [r["source_stratum"] for r in rows] == ["low", "mid", "high", "extreme"]
    assert len({s for r in rows for s in r["streams"]["label_certification"][:3]}) == 12
    assert bank.command(args(), p)["planned_native_branches"] == 4 * 12 * 3 * 6


def test_same_seeded_load_band_rule_in_all_splits(design):
    _, protocol, splits = design
    bands = {
        "low": ((16, 24), (14, 22), (18, 24), (6, 8), (36, 48)),
        "mid_up": ((48, 52), (44, 48), (20, 25), (6, 8), (48, 58)),
        "mid_down": ((40, 44), (52, 56), (20, 25), (6, 8), (48, 58)),
        "high": ((58, 66), (54, 62), (28, 38), (8, 10), (62, 74)),
        "extreme": ((80, 92), (78, 90), (48, 58), (12, 14), (90, 110)),
    }
    assert [(s["name"], s["min_inclusive"], s["max_exclusive"]) for s in protocol["load_strata"]] == [
        ("low", 30, 47), ("mid", 92, 101), ("high", 112, 129), ("extreme", 158, 183)]
    counts = {}
    for split, histories in splits.items():
        counts[split] = Counter()
        for h in histories:
            pre, fut = (h["demand"][k] for k in ("preissue", "future_forecast"))
            q = pre["route_rates_people_min"]
            a, b = (r["rate_people_min"] for r in fut["extra_od_flows"])
            total = a + b
            strata = [s["name"] for s in protocol["load_strata"] if s["min_inclusive"] <= total < s["max_exclusive"]]
            assert len(strata) == 1
            stratum = strata[0]
            key = stratum
            if stratum == "mid":
                key = "mid_down" if (counts[split]["mid"] + (split == "ood")) % 2 else "mid_up"
            counts[split][stratum] += 1
            rng = Random(f"itaewon-v2.1-load-bands:{h['history_seed']}")
            assert (a, b, fut["station_pulse_people"]["point"], q["Q5"]+q["Q6"], q["Q1"]+q["Q2"]) == tuple(
                rng.randint(lo, hi) for lo, hi in bands[key])
    assert counts == {"calibration": dict(zip(("low", "mid", "high", "extreme"), (3, 3, 2, 2))),
                      "validation": dict.fromkeys(("low", "mid", "high", "extreme"), 6),
                      "ood": dict.fromkeys(("low", "mid", "high", "extreme"), 3)}


def test_replay_keeps_sealed_protocol_bounds_separate_from_prospective_design(design):
    _, current, _ = design
    sealed = {**current, "feature_bounds": {**current["feature_bounds"], "station_pulse_people": [20, 160]}}
    archived = {**sealed, "pool_size": 12}
    adapter = ItaewonSceneAdapter(ROOT, scene_id=V21, sealed_protocol=(archived, digest(sealed)))
    assert adapter.feature_bounds["station_pulse_people"] == (20, 160)
    assert adapter.benchmark_identity()["protocol"] == digest(sealed)
    assert ItaewonSceneAdapter(ROOT, scene_id=V21).feature_bounds["station_pulse_people"] == (18, 160)
    with pytest.raises(ValueError, match="Changed sealed Itaewon protocol"):
        ItaewonSceneAdapter(ROOT, scene_id=V21, sealed_protocol=(archived, digest(current)))


@pytest.mark.parametrize("split", ("calibration", "validation", "ood"))
def test_station_prefix_tracks_forecast_in_every_split(design, split):
    _, _, histories = design
    totals, pulses, pre_shares, forecast_shares = [], [], [], []
    for h in histories[split]:
        pre, forecast = (h["demand"][k] for k in ("preissue", "future_forecast"))
        rates = pre["route_rates_people_min"]
        total = rates["Q3a"] + rates["Q3b"]
        pulse = forecast["station_pulse_people"]["point"]
        share = forecast["station_share_to_north_west"]["point"]
        nominal_rate = 60 * pulse / pre["station_interval_s"]
        assert 0.92 * nominal_rate - 5e-5 <= total <= 1.08 * nominal_rate + 5e-5, h["id"]
        assert isclose(rates["Q3a"], total * share, abs_tol=5.01e-5), h["id"]
        phase = pre["station_pulse_phase_s"]
        assert 8 <= phase <= 12 and phase + pre["station_pulse_width_s"] <= 60, h["id"]
        draw = Random(f"itaewon-v2.1-station-prefix:{h['history_seed']}")
        aligned = nominal_rate * (1 + draw.uniform(-.08, .08))
        assert rates["Q3a"] == round(aligned * share, 4) and rates["Q3b"] == round(aligned * (1-share), 4)
        assert phase == draw.randint(8, 12)
        totals.append(total)
        pulses.append(pulse)
        pre_shares.append(rates["Q3a"] / total)
        forecast_shares.append(share)
    assert correlation(totals, pulses) > 0.9
    assert correlation(pre_shares, forecast_shares) > 0.999


def test_prefix_release_cannot_be_reused_from_legacy(tmp_path, design):
    _, _, splits = design
    histories = {h["id"]: h for h in splits["calibration"]}
    binding = urban_prefix_calibration.command(args(), preset("prefix_cal"))["prefix_binding"]
    path = tmp_path / "release.json"
    write(path, {"split": "calibration", "formal_benchmark_allowed": False, "candidate_identity": {}})
    p = {**preset("cal32"), "prefix_archive": str(path)}
    with pytest.raises(ValueError, match="legacy operators cannot be reused"):
        calibration_v2_probe._archive_prefix(ROOT, p, histories, expected_binding=binding)
    write(path, {"split": "calibration", "formal_benchmark_allowed": False,
                 "candidate_identity": {"versioned_design": binding}})
    with pytest.raises(ValueError, match="Evaluate the dedicated"):
        calibration_v2_probe._archive_prefix(ROOT, p, histories, expected_binding=binding)
    changed = dict(binding, calibration_histories_sha256=digest([]))
    with pytest.raises(ValueError, match="Incompatible"):
        calibration_v2_probe._archive_prefix(ROOT, p, histories, expected_binding=changed)


def test_rate_modulation_changes_only_postissue_external_arrivals(design, tasks):
    s, q, splits = design
    h = splits["calibration"][4]
    state = dict(tasks[h["id"]].centre.features)
    flows = h["demand"]["future_forecast"]["extra_od_flows"]
    down = flows[1]
    assert urban_gate1.extra_od_rate(down) == down["rate_people_min"]
    assert urban_gate1.extra_od_rate(down, state) == down["rate_people_min"]
    high = dict(state, north_blind_stock_people=150)
    assert urban_gate1.extra_od_rate(down, high) > urban_gate1.extra_od_rate(down, state)
    assert urban_gate1.extra_od_rate(dict(down, rate_scale_strength=5), dict(state, north_blind_stock_people=0)) == 0
    for bad in ({"rate_scale_reference": 0}, {"rate_scale_reference": float("nan")},
                {"rate_scale_strength": -1}, {"rate_scale_strength": float("inf")},
                {"rate_scale_feature": "unknown"}, {"rate_people_min": -10}):
        with pytest.raises(ValueError):
            urban_gate1.extra_od_rate({**down, **bad}, state)
    with pytest.raises(ValueError):
        urban_gate1.extra_od_rate({k: v for k, v in down.items() if k != "rate_scale_reference"}, state)
    roster_lo = urban_gate1.build_roster(s, q, h, state)
    roster_hi = urban_gate1.build_roster(s, q, h, high)
    issue, stop = 180*urban_gate1.FPS, 460*urban_gate1.FPS
    def external_prefix(roster):
        return [{k: v for k, v in r.items() if k != "roster_index"}
                for r in roster if not r["initial"] and r["arrival_frame"] < issue]

    assert external_prefix(roster_lo) == external_prefix(roster_hi)
    for roster, world in ((roster_lo, state), (roster_hi, high)):
        rows = [r for r in roster if r["route"] == "Q4a" and not r["initial"]]
        assert all(r["origin"] == "N_WEST" and r["activity"] == "north_west_food_street"
                   and not r["dwell_frames"] and issue <= r["arrival_frame"] < stop for r in rows)
        assert abs(len(rows) - urban_gate1.extra_od_rate(down, world)*(460-180)/60) < 1


def test_macro_regimes_and_conservation(tasks):
    adapter = ItaewonSceneAdapter(V21)
    report = macro.diagnose(ROOT, preset("cal32"))
    assert report["native_runs"] == 0 and report["admission_uses_macro_results"] is False
    assert report["stratum_counts"] == {"low": 3, "mid": 3, "high": 2, "extreme": 2}
    assert [r["history_id"] for r in report["histories"]] == [f"itw21-c{i:02}" for i in range(1, 11)]
    for row in report["histories"]:
        assert row["max_abs_mass_residual_people"] < 1e-7
        main = row["centre_main_slope_margins"]
        profile = row["coverage_profile"]
        if row["stratum"] == "low":
            assert max(row["centre_worst_margins"].values()) <= 0
            assert 0 < profile["p_u0_safe"] <= 1
        elif row["stratum"] == "mid":
            rescue = ("u1a", "u1b", "u3", "u4")
            assert main["u0"] > 0 > max(main[a] for a in rescue)
            assert all(profile["per_action_safe_rate"][a] >= .3 and
                       profile["per_action_eligible_rate"][a] > 0 for a in rescue)
            assert row["macro_map_trap"]["is_trap"]
        else:
            assert main["u0"] > 0 and profile["p_u0_safe"] == 0
            if row["stratum"] == "extreme":
                assert profile["p_all_unsafe"] > 0
    task = tasks["itw21-c05"]
    demand = task.metadata["macro_demand"]
    x = adapter.predict_macro(task, task.centre, "u0")
    m = x.facility_summaries[0]
    for f in demand["extra_od_flows"]:
        assert isclose(m["extra_od_people"][f["route"]],
                       urban_gate1.extra_od_rate(f, task.centre.features) * 280 / 60, abs_tol=1e-9)
    off = replace(task, metadata={**task.metadata, "macro_demand": {**demand, "extra_od_flows": [
        dict(f, rate_people_min=0) for f in demand["extra_od_flows"]]}})
    y = adapter.predict_macro(off, off.centre, "u0")
    assert isclose(m["demand_people"] - y.facility_summaries[0]["demand_people"],
                   sum(m["extra_od_people"].values()), abs_tol=1e-8)
    assert y.facility_margins["main_slope"] < 0 < x.facility_margins["main_slope"]
    late_flow = {**demand["extra_od_flows"][1], "start_s": 530, "stop_s": 540}
    late = replace(task, metadata={**task.metadata, "macro_demand": {**demand, "extra_od_flows": [late_flow]}})
    adapter._steps = demand["horizon_s"]  # truncate the test at t=540 to audit pending approach travel
    audit = adapter.predict_macro(late, late.centre, "u0").facility_summaries[0]
    assert isclose(audit["north_approach_in_transit_people"], audit["extra_od_people"]["Q4a"])


def test_bank_loader_and_all_methods_use_the_same_v21_input(design, tasks, tmp_path, monkeypatch):
    adapter = ItaewonSceneAdapter(V21)
    scenes = builtin_registry(ROOT)
    assert scenes.get(V2).scene_id == V2 and scenes.for_task(tasks["itw21-c05"]).scene_id == V21
    scene, protocol, splits = design
    history = splits["calibration"][4]
    planned = tasks[history["id"]]
    worlds = [{"state": dict(w.features), "distance": w.distance} for w in planned.pool]
    packet = {"issue_time": protocol["issue_s"], "observations": [
        {"camera": "south_street", "observed_at": 178, "available_at": 180, "occupancy_people": 30},
        {"camera": "south_street", "observed_at": 179, "available_at": 181, "occupancy_people": 999},
    ]}
    spec = {"operator": {"feature_bounds": protocol["feature_bounds"]}, "size": len(worlds),
            "packet": packet, "noise": 0}
    entry = bank.enroll_native_dual_track(splits, protocol)["track_a"][4]
    capacity = read(ROOT / preset("cal32")["capacity_config"])
    write(tmp_path / "registration.json", {"schema": 2, "scene": scene, "capacity": capacity,
          "protocol": {**protocol, "pool_size": len(worlds)}, "track_a": [{**entry, "history": history, "pool_spec": spec}]})
    data = {"spec_sha256": digest(spec), "packet_sha256": digest(packet), "prefix_receipt": None,
            "pool": {"worlds": worlds}}
    write(tmp_path / "pools" / f"{planned.history_id}.json", {"data": data, "sha256": digest(data)})
    task = load_itaewon_task_from_bank(tmp_path, planned.history_id, adapter=adapter, budget=18)
    assert task.metadata["macro_demand"] == planned.metadata["macro_demand"]
    assert task.metadata["macro_preissue"] == planned.metadata["macro_preissue"]
    assert len(task.observation.readings) == 1
    assert set(adapter.task_context_features(task)) == {"Q1", "Q2", "Q5", "Q6", "Q3a", "Q4a"}
    assert adapter.task_context_features(task)["Q4a"] == history["demand"]["future_forecast"]["extra_od_flows"][1]["rate_people_min"]
    training_tasks = (tasks["itw21-c02"], tasks["itw21-c07"])
    records = [DeepEnsCalibrationRecord(t, t.centre.world_id, a, t.search_seeds[0],
               adapter.predict_macro(t, t.centre, a)) for t in training_tasks for a in t.actions]
    checkpoint = tmp_path / "v21.pt"
    monkeypatch.setenv("CROWD_ALPHAPOSE_PYTHON", DEFAULT_ALPHAPOSE)
    model = train_b5_deep_ensemble(records, checkpoint, adapter=adapter, epochs=2, width=12)
    assert Path(model["interpreter"]).samefile(DEFAULT_ALPHAPOSE) and model["torch_version"]
    assert model["calibration_histories"] == [t.history_id for t in training_tasks]
    assert model["binding"]["context_bounds"] == [[k, list(v)] for k, v in adapter.context_bounds.items()]
    assert _context(adapter, training_tasks[0]) != _context(adapter, training_tasks[1])
    methods = builtin_method_registry()
    channel = "south_street/occupancy_people"
    feedback = B1Calibration(V21, task.actions, {channel: 100}, {"u1b": FeedbackBand(channel, .1, .2)},
                             tuple(t.history_id for t in training_tasks))
    decisions = {}
    for i, name in enumerate(methods.method_ids[1:], 1):
        calls = []

        def archive(hid, w, a, seed):
            assert hid == task.history_id and seed in task.search_seeds
            calls.append((w, a, seed))
            return adapter.predict_macro(task, task.pool[w], a)

        settings = {1: {"calibration": feedback}, 5: {"checkpoint": checkpoint, "online_epochs": 1}}.get(i, {})
        d = methods.run_method(name, task, scenes, archive, **settings)
        assert d.action in task.actions and d.queries_used == len(set(calls)) <= task.budget
        assert (d.queries_used == 0) == (i <= 2)
        decisions[i] = d
    assert decisions[1].action == "u1b"
    assert decisions[2].diagnostics["macro_evaluations"] == len(task.pool)*len(task.actions)
    assert decisions[5].diagnostics["input_dimension"] == len(task.centre.features)+len(adapter.context_bounds)+len(task.actions)
    # Change only the continuous rates (not world features nor the other
    # forecasts): the actual PyTorch posterior must change before online buys.
    demand = task.metadata["macro_demand"]
    different = {**demand, "extra_od_flows": [
        {**base, "rate_people_min": shifted["rate_people_min"]} for base, shifted in zip(
            demand["extra_od_flows"], training_tasks[0].metadata["macro_demand"]["extra_od_flows"], strict=True)]}
    other = replace(task, budget=0, metadata={**task.metadata, "macro_demand": different})
    d = methods.run_method(methods.method_ids[5], other, scenes, lambda *_: pytest.fail("unexpected query"),
                           checkpoint=checkpoint)
    assert d.diagnostics["initial_posterior_sha256"] != decisions[5].diagnostics["initial_posterior_sha256"]
