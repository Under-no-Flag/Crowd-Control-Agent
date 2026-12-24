"""Static and synthetic checks only. No native bank access."""

import json
from collections import Counter
from itertools import product
from pathlib import Path

import pytest

from crowd_control_agent.analysis.waterfront_v2_diagnostics import (
    RAMP_AREA_M2, audit_v2_draft_bundle, build_causal_preissue_signature,
    compute_channel_retention_diagnostics, evaluate_discrimination_gates,
    summarize_crossings_csv_rows,
)
from crowd_control_agent.evaluation.urban_oracle_v2 import classify_panel_v2

ROOT = Path(__file__).resolve().parents[1] / "config/experiments"


@pytest.fixture
def bundle():
    return [json.loads((ROOT / name).read_text(encoding="utf8")) for name in (
        "waterfront/protocol_track_a_v2_draft.json",
        "waterfront/histories_track_a_v2_draft.json",
        "presets/bund_r4_v2_pilot_draft.json",
        "waterfront/histories_track_a_v1.json",
    )]


def test_bundle(bundle):
    p, doc, pilot, old = bundle
    report = audit_v2_draft_bundle(*bundle)
    assert report["errors"] == [] and report["passed"]
    summary = report["summary"]
    assert summary["split_counts"] == dict(calibration=10, validation=24, ood=12)
    assert summary["history_count"] == 46 and summary["longest_mmdb_path"] < 185
    assert not summary["seed_overlap"]
    assert {h["replaces_v1_id"] for h in doc["histories"]} == {h["id"] for h in old["histories"]}
    validation = [h for h in doc["histories"] if h["split"] == "validation"]
    assert Counter(h["load_stratum"] for h in validation) == dict(
        offpeak_promenade=3, critical_west=5, critical_balanced=6, critical_east=5, surge_compress=5)
    for h in doc["histories"]:
        f = h["demand"]["future_forecast"]
        for k, (low, high) in p["feature_bounds"].items():
            a, b = f[k]["range"]
            x = f[k]["point"]
            assert low <= a < x < b <= high
            if k in ("eastbound_people", "westbound_people"):
                limit = .4 if h["load_stratum"] == "offpeak_promenade" else .25
                assert max(x - a, b - x) <= x * limit
    for k in ("included_in_main_denominator", "formal_benchmark_allowed"):
        assert pilot[k] is p["track_b"][k] is False
    for key in ("protocol_draft", "histories_draft"):
        assert (ROOT.parents[1] / pilot[key]).is_file()


@pytest.mark.parametrize("problem", ["seed", "range", "mapping", "quarantine", "path", "freeze", "band"])
def test_audit_rejects_drift(bundle, problem):
    p, doc, pilot, _ = bundle
    h = doc["histories"][1]
    root = "D:/bund_v2"
    if problem == "seed":
        h["search_seeds"][0] = 94122401
    elif problem == "range":
        h["demand"]["future_forecast"]["westbound_people"]["range"][0] = 400
    elif problem == "mapping":
        h["replaces_v1_id"] = "bnd4-c01"
    elif problem == "quarantine":
        pilot["formal_benchmark_allowed"] = True
    elif problem == "path":
        length = audit_v2_draft_bundle(*bundle)["summary"]["longest_mmdb_path"]
        root += "x" * (185 - length)
    elif problem == "freeze":
        p["causal_isolation"]["freeze_preissue_cameras"] = False
    else:
        pilot["phase_v2_band_and_sensitivity"]["common_band_reversal_cells"][0]["eastbound_people"] = 20
    report = audit_v2_draft_bundle(*bundle, work_root=root)
    assert report["errors"] and not report["passed"]


def test_preissue_all_corners(bundle):
    p, doc, *_ = bundle
    h = doc["histories"][0]
    dims = dict(p["feature_bounds"])
    for k, spec in p["extended_boundary_parameters"].items():
        dims[k] = spec.get("bounds", spec.get("options"))
    original = build_causal_preissue_signature(h, {})
    assert len(bytes.fromhex(original)) == 32 and len(dims) == 9
    for point in product(*dims.values()):
        assert build_causal_preissue_signature(h, dict(zip(dims, point))) == original
    h["demand"]["preissue"]["promenade_rate_people_min"] += 1
    assert build_causal_preissue_signature(h, {}) != original


def test_lockup_and_throughput():
    locked = [(i, "N", i % 2, i, 3500 if i < 300 else None) for i in range(400)]
    clean = [dict(agent_id=i, ch="S", side=i % 2, entry_frame=i * 5, finish_frame=i * 5 + 50)
             for i in range(400)]
    out = compute_channel_retention_diagnostics(iter(locked + clean))
    n, s = out["N"], out["S"]
    assert n["density_summary"]["peak_density_p_m2"] > 3
    assert n["density_summary"]["sustained_s_ge_2_0"] >= 60
    assert n["crossing_time_s"]["p95"] > 120
    assert n["occupancy_1hz_summary"]["at_600s"] == 400
    assert n["unfinished_at_horizon"] == 100 and n["last_finish_s"] == 700
    assert n["flow_imbalance"]["max_rolling_60s_in_minus_out"] == 300
    assert s["density_summary"]["peak_density_p_m2"] < .5
    assert s["density_summary"]["sustained_s_ge_2_0"] == 0
    assert s["occupancy_1hz_summary"]["at_600s"] == 0
    assert s["crossing_time_s"]["max"] == 10


def test_half_open_frames_and_threshold_equality():
    rows = [(1, "N", 0, 0, 300), (2, "N", 1, 0, 600),
            (3, "N", 0, 1499, 3000), (4, "N", 1, 1500, None)]
    out = compute_channel_retention_diagnostics(rows, ramp_area_m2=1)
    d = out["N"]
    assert d["density_summary"]["sustained_s_ge_2_0"] == 300
    assert d["density_summary"]["cumulative_s_ge_2_0"] == 360
    assert d["occupancy_1hz_summary"]["at_300s"] == 2
    assert d["flow_imbalance"]["cumulative_in_minus_out_at_600s"] == 1
    t = d["crossing_time_s"]
    assert t["count_gt_60s"] == 2 and t["count_gt_120s"] == 1
    assert t["by_side"]["1"]["median"] == 120
    assert t["p95"] == pytest.approx(282.18)
    assert out["S"]["crossing_time_s"]["mean"] is None
    with pytest.raises(ValueError):
        compute_channel_retention_diagnostics([(1, "N", 0, 2, 1)])


def test_csv_proxy():
    a, b = summarize_crossings_csv_rows([
        dict(inside_at_300s="400", inside_at_600s="250", max_s="700"),
        dict(inside_at_300s="10", inside_at_600s="0", max_s="12.5")])
    assert a["density_at_300s_p_m2"] == 400 / RAMP_AREA_M2
    assert a["density_at_600s_p_m2"] == 250 / RAMP_AREA_M2
    assert a["stagnation_flag"] and not b["stagnation_flag"]


def test_degenerate_and_empty(bundle):
    p = bundle[0]
    gates = p["pre_bank_discrimination_gates"]
    rows = [dict(history_id="old", state_id=str(i), u0_hard=False, u0_soft=False,
                 feasible_actions=["east40", "west40"],
                 all_candidate_actions=p["actions"]["v1_full_menu_audit_actions"]) for i in range(5)]
    result = evaluate_discrimination_gates(rows, gates)
    assert not result["passed"]
    assert {"u0_hard_rate", "opp_rate", "best_fixed_measure_coverage", "switching_coverage_gain",
            "within_history_opp_switch_rate", "within_history_feas_reversal_rate",
            "dead_actions", "multi_seed_exact_feas_agreement"} <= set(result["failed_gates"])
    assert {"u1", "u2", "u3b"} <= set(result["metrics"]["dead_actions"])
    assert not evaluate_discrimination_gates([], gates)["passed"]


def test_diverse_pilot(bundle):
    p = bundle[0]
    menu = p["actions"]["candidate_track_a_v2_menu"]
    a, b, c, d, e = menu[1:]
    mixed = [[a], [b], [c], [d], [a, b], [a, b], [], []]
    designs = [[[]] * 8, [[c]] * 4 + [[]] * 4, [[e]] * 8, [[a, b]] * 8,
               [[]] * 8, [[c]] + [[]] * 7] + [mixed] * 4
    rows, regimes = [], set()
    for i, design in enumerate(designs):
        panel = {}
        for j, actions in enumerate(design):
            hard = i in (4, 5) or (i >= 6 and j < 6)
            soft = i == 2
            costs = {key: (1 if (key == a) == bool(j % 2) else 2) for key in actions}
            panel[j] = {key: dict(margin=0 if key in actions else 1, J=costs.get(key, 5),
                                  effective=True) for key in menu}
            panel[j]["u0"].update(margin=int(hard), J=4)
            rows.append(dict(history_id=str(i), state_id=str(j), u0_hard=hard, u0_soft=soft,
                             feasible_actions=actions, action_costs=costs,
                             risk_transfer_actions=[e] if hard and actions else [],
                             by_seed_feasible={str(k): actions for k in range(3)}))
        oracle = classify_panel_v2(panel, menu, dict.fromkeys(menu, 0), 0, {})
        regimes.add(oracle.get("sub_regime", oracle["regime"]))
    assert regimes == {"0-pure", "0-opt", "I", "II", "III", "IV-a", "IV-b"}
    gates = dict(p["pre_bank_discrimination_gates"], all_candidate_actions=menu)
    result = evaluate_discrimination_gates(rows, gates)
    assert result["failed_gates"] == [] and result["passed"] is True
    m = result["metrics"]
    assert m["opp_rate"] == 45 / 80 and m["u0_hard_rate"] == .5
    assert m["u0_soft_only_rate"] == .1 and m["u0_safe_rate"] == .4
    assert m["infeasible_all_actions_rate"] == 15 / 80
    assert m["within_history_cost_reversal_rate"] == .5
    assert m["within_history_feas_reversal_rate"] == .4
    assert m["within_history_opp_switch_rate"] == .6
    assert m["best_fixed_measure_coverage"] == 20 / 45
    assert m["exclusive_opp_counts"][e] == 8
    assert m["multi_seed_exact_feas_agreement"] == 1
    assert set(m["per_seed_switching_gains"].values()) == {25 / 45}
    for row in rows:
        row["by_seed_feasible"]["2"] = [a]
    failed = evaluate_discrimination_gates(rows, gates)
    assert {"multi_seed_exact_feas_agreement", "seed_boundary_state_rate",
            "per_seed_switching_gain"} <= set(failed["failed_gates"])
