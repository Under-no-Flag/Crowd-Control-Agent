"""Exercise the isolated Track B probe runner, validation shell, and evaluation logic."""

from argparse import Namespace
from copy import deepcopy
import json
from pathlib import Path

import pytest

from crowd_control_agent.cli import main
from crowd_control_agent.experiments import track_b_regime_probe as probe
from crowd_control_agent.provenance import digest, freeze, write


REPO_ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def preset():
    return {
        "id": "synthetic-probe",
        "benchmark": probe.BENCHMARK,
        "scene_config": "unused-scene.json",
        "capacity_config": "unused-capacity.json",
        "protocol": "unused-protocol.json",
        "acceptance_preset": "unused-acceptance.json",
        "native_archive": "unused-archive",
        "candidates": [
            {
                "id": "candidate-a",
                "seed": 1,
                "demand": {},
                "corner_states": [
                    {"id": "first", "state": {"x": 1}},
                    {"id": "second", "state": {"x": 2}},
                ],
            },
            {
                "id": "candidate-b",
                "seed": 2,
                "demand": {},
                "corner_states": [{"id": "first", "state": {"x": 3}}],
            },
        ],
    }


def test_preset_and_track_isolation(preset):
    validated = probe.validate_preset(preset)
    assert validated["dispatch_resources"] == probe.DEFAULT_DISPATCH_RESOURCES
    assert validated["engine_sha256"] is None
    assert validated["formal_benchmark_allowed"] is False
    assert "formal_benchmark_allowed" not in preset
    plan = probe.build_plan_summary(validated)
    assert plan["preset_id"] == preset["id"]
    assert plan["benchmark"] == probe.BENCHMARK
    assert plan["track"] == "macro_prescreened_stress"
    assert plan["included_in_main_denominator"] is False
    assert plan["formal_benchmark_allowed"] is False
    assert (plan["total_candidates"], plan["total_worlds"], plan["total_branches"]) == (2, 3, 18)
    assert (plan["threads_per_branch"], plan["max_workers"]) == (8, 2)


@pytest.mark.parametrize(
    "field, value",
    [
        ("formal_benchmark_allowed", True),
        ("formal_benchmark_allowed", 0),
        ("candidates", []),
        ("engine_sha256", "bad"),
        ("benchmark", "other"),
        ("extra", 1),
    ],
)
def test_invalid_preset(preset, field, value):
    preset[field] = value
    with pytest.raises(ValueError):
        probe.validate_preset(preset)


@pytest.mark.parametrize(
    "field, value",
    [
        ("id", "../bad"),
        ("target_regime", "II"),
        ("seed", True),
        ("seed", 0),
        ("seed", 2**31),
        ("demand", []),
        ("corner_states", []),
    ],
)
def test_invalid_candidate(preset, field, value):
    preset["candidates"][0][field] = value
    with pytest.raises(ValueError):
        probe.validate_preset(preset)


def test_duplicate_ids_and_missing_fields(preset):
    duplicate = deepcopy(preset)
    duplicate["candidates"].append(duplicate["candidates"][0])
    with pytest.raises(ValueError):
        probe.validate_preset(duplicate)
    duplicate = deepcopy(preset)
    corners = duplicate["candidates"][0]["corner_states"]
    corners.append(corners[0])
    with pytest.raises(ValueError):
        probe.validate_preset(duplicate)
    del preset["protocol"]
    with pytest.raises(ValueError):
        probe.validate_preset(preset)


def test_cli_routes_plan_and_protects_run(preset, tmp_path, capsys):
    folder = tmp_path / "config/experiments/presets"
    write(folder / "synthetic-probe.json", preset)
    write(folder / "other.json", {"benchmark": "other"})
    common = ["--workspace", str(tmp_path), "--preset", "synthetic-probe"]
    main(["plan", *common])
    assert json.loads(capsys.readouterr().out) == probe.build_plan_summary(preset)
    output = ["--out", str(tmp_path / "run")]
    dispatch = ["--dispatch-config", str(tmp_path / "unused-dispatch.json")]
    with pytest.raises(SystemExit):
        main(["run", *common, *output, *dispatch])
    with pytest.raises(SystemExit):
        main(["evaluate", *common, *output])
    with pytest.raises(SystemExit):
        main(["run", "--workspace", str(tmp_path), "--preset", "other", *output, *dispatch])
    assert "supported only by" in capsys.readouterr().err
    with pytest.raises(SystemExit):
        main(["plan", *common, *dispatch])
    assert "only to the run stage" in capsys.readouterr().err
    with pytest.raises(SystemExit):
        main(["run", *common, "--out", str(tmp_path / "artifacts/forbidden")])
    assert "outside artifacts/" in capsys.readouterr().err
    with pytest.raises(SystemExit):
        main(["plan", *common, "--workers", "3"])
    assert "at most two workers" in capsys.readouterr().err
    assert not (tmp_path / "run").exists()


def test_command_requires_out_for_run_and_evaluate(preset, tmp_path):
    for stage in ("run", "evaluate"):
        args = Namespace(stage=stage, workspace=tmp_path, out=None, workers=2)
        with pytest.raises(ValueError, match="Supply --out"):
            probe.command(args, preset)


@pytest.mark.parametrize(
    "state",
    [
        {"x": 4, "y": 2},
        {"x": 1},
        {"x": True, "y": 2},
        {"x": float("nan"), "y": 2},
        {"x": 1, "y": 2, "z": 0},
    ],
)
def test_invalid_state(state):
    with pytest.raises(ValueError):
        probe.check_state_bounds(state, {"x": [0, 3], "y": [0, 3]})


def test_state_bounds():
    probe.check_state_bounds({"x": 1, "y": 3 + 5e-10}, {"x": [0, 3], "y": [0, 3]})


@pytest.fixture
def sealed_data():
    actions = ["a", "b"]
    facility = {
        "facility": "synthetic-zone",
        "metric": "density",
        "value": 1,
        "threshold": 3,
        "exceedance": False,
        "first_exceed_s": None,
        "max_continuous_s": 0,
        "cumulative_s": 0,
        "phase": "none",
        "grid_complete": True,
    }
    data = {
        "binding": {"candidate_id": "synthetic", "seed": 1},
        "quality": {"complete": True},
        "scores": {a: {} for a in actions},
        "receipts": {
            a: {
                "receipt": {
                    "success": True,
                    "sqlite_quick_check": "ok",
                    "simulation_threads": 8,
                    "max_mass_residual": 0,
                    "exit_errors": 0,
                },
                "process": {"threads": 8, "exit_code": 0, "other_console_pids_at_start": []},
            }
            for a in actions
        },
        "facility_summaries": {a: [dict(facility)] for a in actions},
    }
    return data, actions


def test_verify_sealed_record(sealed_data, tmp_path):
    data, actions = sealed_data
    path = tmp_path / "record.json"
    write(path, {**data, "content_sha256": digest(data)})
    assert probe.verify_sealed_record(path, data["binding"], actions) == data
    write(path, {**data, "content_sha256": "0" * 64})
    with pytest.raises(ValueError, match="Changed or misbound"):
        probe.verify_sealed_record(path, data["binding"], actions)


@pytest.mark.parametrize(
    "field, value",
    [("threads", 7), ("exit_code", 1), ("other_console_pids_at_start", [1, 2])],
)
def test_resealed_invalid_receipt(sealed_data, tmp_path, field, value):
    data, actions = sealed_data
    data["receipts"]["a"]["process"][field] = value
    path = tmp_path / "record.json"
    write(path, {**data, "content_sha256": digest(data)})
    with pytest.raises(ValueError, match="Invalid compact branch receipt"):
        probe.verify_sealed_record(path, data["binding"], actions)


def test_real_itaewon_track_b_probe_preset_plan(capsys):
    main(["plan", "--workspace", str(REPO_ROOT), "--preset", "paper_b_itaewon_track_b_regime_probe"])
    plan = json.loads(capsys.readouterr().out)
    assert plan["preset_id"] == "paper_b_itaewon_track_b_regime_probe"
    assert plan["track"] == "macro_prescreened_stress"
    assert plan["included_in_main_denominator"] is False
    assert plan["formal_benchmark_allowed"] is False
    assert (plan["total_candidates"], plan["total_worlds"], plan["total_branches"]) == (3, 12, 72)
    assert (plan["threads_per_branch"], plan["max_workers"]) == (8, 2)


def test_evaluate_classifies_regimes_i_iii_iva_and_exceedances(tmp_path):
    actions = [
        {"id": "u0", "activation_hurdle": 0},
        {"id": "u1a", "activation_hurdle": 240},
        {"id": "u1b", "activation_hurdle": 360},
        {"id": "u2", "activation_hurdle": 180},
        {"id": "u3", "activation_hurdle": 720},
        {"id": "u4", "activation_hurdle": 540},
    ]
    action_ids = [a["id"] for a in actions]

    def make_cand(cid, target_regime, seed):
        return {
            "id": cid,
            "target_regime": target_regime,
            "seed": seed,
            "history": {"id": cid, "history_seed": seed, "demand": {}},
            "corner_states": [
                {"id": "c0", "state": {"x": 1.0}},
                {"id": "c1", "state": {"x": 2.0}},
            ],
        }

    design = {
        "preset": {"id": "synthetic-eval"},
        "candidates": [
            make_cand("cand-i", "I", 101),
            make_cand("cand-iii", "III", 102),
            make_cand("cand-iva", "IV-a", 103),
        ],
        "scene": {"actions": actions},
        "protocol": {"tau_cond": 0.20},
    }
    probe_digest = digest({"synthetic": True})
    out = tmp_path / "out"

    # Synthetic score scenarios for (cand, corner):
    # cand-i: u0 unsafe, u1a safely rescues all corners without reversal -> Regime I
    # cand-iii: u0 unsafe, both u1a & u1b rescue all corners with J(u1a)<J(u1b) in c0 and J(u1b)<J(u1a) in c1 -> Regime III
    # cand-iva: all 6 actions unsafe in all corners -> Regime IV-a
    matrix = {
        ("cand-i", 0): {"u0": (1, 1000, False), "u1a": (0, 1200, True), "u1b": (1, 1300, True), "u2": (1, 1400, True), "u3": (1, 1500, True), "u4": (1, 1600, True)},
        ("cand-i", 1): {"u0": (1, 1000, False), "u1a": (0, 1250, True), "u1b": (1, 1300, True), "u2": (1, 1400, True), "u3": (1, 1500, True), "u4": (1, 1600, True)},
        ("cand-iii", 0): {"u0": (1, 1000, False), "u1a": (0, 1100, True), "u1b": (0, 1300, True), "u2": (1, 1400, True), "u3": (1, 1500, True), "u4": (1, 1600, True)},
        ("cand-iii", 1): {"u0": (1, 1000, False), "u1a": (0, 1400, True), "u1b": (0, 1150, True), "u2": (1, 1400, True), "u3": (1, 1500, True), "u4": (1, 1600, True)},
        ("cand-iva", 0): {a: (1, 2000 + i * 100, a != "u0") for i, a in enumerate(action_ids)},
        ("cand-iva", 1): {a: (1, 2100 + i * 100, a != "u0") for i, a in enumerate(action_ids)},
    }

    for cand in design["candidates"]:
        for m, corner in enumerate(cand["corner_states"]):
            binding = probe._binding(probe_digest, cand, m, corner)
            scores = {
                a: {"margin": matrix[(cand["id"], m)][a][0], "J": matrix[(cand["id"], m)][a][1], "effective": matrix[(cand["id"], m)][a][2]}
                for a in action_ids
            }
            facilities = {}
            for a in action_ids:
                exc = scores[a]["margin"] > 0
                facilities[a] = [
                    {
                        "facility": "corridor_a",
                        "metric": "rolling_flow_people_min",
                        "value": 110.0 if exc else 80.0,
                        "threshold": 100.0,
                        "exceedance": exc,
                        "first_exceed_s": 50.0 if exc else None,
                        "max_continuous_s": 10.0 if exc else 0.0,
                        "cumulative_s": 20.0 if exc else 0.0,
                        "phase": "during_control" if exc else "none",
                        "grid_complete": True,
                    }
                ]
            receipts = {
                a: {
                    "receipt": {
                        "success": True,
                        "sqlite_quick_check": "ok",
                        "simulation_threads": 8,
                        "max_mass_residual": 0,
                        "exit_errors": 0,
                    },
                    "process": {"threads": 8, "exit_code": 0, "other_console_pids_at_start": []},
                }
                for a in action_ids
            }
            payload = {
                "binding": binding,
                "quality": {"complete": True},
                "scores": scores,
                "facility_summaries": facilities,
                "receipts": receipts,
            }
            freeze(probe._score_path(out, cand["id"], m), {**payload, "content_sha256": digest(payload)})

    report = probe._evaluate(out, design, probe_digest)
    by_id = {c["id"]: c for c in report["candidates"]}
    assert by_id["cand-i"]["observed_regime"] == "I"
    assert by_id["cand-iii"]["observed_regime"] == "III"
    assert len(by_id["cand-iii"]["pairwise_cost_reversals"]) == 1
    assert by_id["cand-iii"]["pairwise_cost_reversals"][0]["pair"] == ["u1a", "u1b"]
    assert by_id["cand-iva"]["observed_regime"] == "IV-a"
    assert by_id["cand-i"]["max_metric_ratios"]["corridor_a::rolling_flow_people_min"]["by_arm"]["u0"] == pytest.approx(1.10)
    assert by_id["cand-iva"]["facility_exceedances_by_arm"]["corridor_a::rolling_flow_people_min"]["u1a"] == 2


def test_extra_od_flows_backwards_compatibility_and_validation(preset):
    from crowd_control_agent.provenance import read
    from crowd_control_agent.simulation import urban_gate1

    scene = read(REPO_ROOT / "config/experiments/scenes/itaewon_mode_b_v2.json")
    protocol = read(REPO_ROOT / "config/experiments/protocols/paper_b_itaewon_dual_track_v2.json")
    r4 = read(REPO_ROOT / "config/experiments/presets/paper_b_itaewon_track_b_regime_probe_r4.json")
    cand0 = r4["candidates"][0]
    history = {"id": cand0["id"], "history_seed": cand0["seed"], "demand": cand0["demand"]}
    base_state = dict(cand0["corner_states"][0]["state"])

    roster_plain = urban_gate1.build_roster(scene, protocol, history, base_state, issue_anchored_resident_dwell=True)
    roster_empty = urban_gate1.build_roster(
        scene,
        protocol,
        history,
        {**base_state, "extra_od_flows": []},
        issue_anchored_resident_dwell=True,
    )
    assert roster_plain == roster_empty

    flows = [
        {
            "route": "Q3a",
            "origin": "S_STATION",
            "destination": "N_WEST",
            "activity": "north_west_food_street",
            "rate_people_min": 60.0,
        },
        {
            "route": "Q4a",
            "origin": "N_WEST",
            "destination": "S_STATION",
            "activity": "north_west_food_street",
            "rate_people_min": 50.0,
        },
    ]
    roster_ext = urban_gate1.build_roster(
        scene,
        protocol,
        history,
        {**base_state, "extra_od_flows": flows},
        issue_anchored_resident_dwell=True,
    )
    assert len(roster_ext) == len(roster_plain) + 360 + 300
    added_down = [r for r in roster_ext if r["origin"] == "N_WEST" and r["destination"] == "S_STATION"]
    assert len(added_down) == 300
    assert all(r["initial"] is False and r["dwell_frames"] == 0 and r["activity"] == "north_west_food_street" for r in added_down)
    assert all(r["arrival_frame"] >= protocol["issue_s"] * urban_gate1.FPS for r in added_down)

    bad_state = {
        **base_state,
        "extra_od_flows": [{"route": "Q4a", "origin": "north_west_food_street", "destination": "S_STATION", "rate_people_min": 30}],
    }
    with pytest.raises(ValueError, match="external origin"):
        urban_gate1.build_roster(scene, protocol, history, bad_state, issue_anchored_resident_dwell=True)

    # Probe preset validation & binding digest remain backwards-compatible when absent and distinct when present
    validated_plain = probe.validate_preset(preset)
    corner_plain = validated_plain["candidates"][0]["corner_states"][0]
    corner_ext = {**corner_plain, "extra_od_flows": flows}
    assert probe._binding("d" * 64, validated_plain["candidates"][0], 0, corner_plain)["world_sha256"] == digest(corner_plain["state"])
    assert probe._binding("d" * 64, validated_plain["candidates"][0], 0, corner_ext)["world_sha256"] == digest(
        {"state": corner_plain["state"], "extra_od_flows": flows}
    )

    bad_preset = deepcopy(preset)
    bad_preset["candidates"][0]["corner_states"][0]["extra_od_flows"] = [
        {"route": "Q4a", "origin": "north_west_food_street", "destination": "S_STATION", "rate_people_min": 20}
    ]
    with pytest.raises(ValueError, match="extra_od_flows"):
        probe.validate_preset(bad_preset)
