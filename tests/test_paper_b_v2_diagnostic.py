"""Synthetic one-order bank and scorer tests; never open external archives."""

from dataclasses import replace
from types import SimpleNamespace

import pytest

from crowd_control_agent.analysis.paper_b_v2_diagnostic import (
    QUALITY, SingleOrderReplay, _CountingMacro, _audit_conservation, _signed_margin_audit, build_history,
    evaluate_decision, fidelity,
    load_probe_bank, load_probe_cell, summarize_replay,
)
from crowd_control_agent.evaluation.urban_oracle_v2 import classify_panel_v2
from crowd_control_agent.methods.assessment.paper_b_v2.contracts import (
    BenchmarkTask, BranchOutcome, ObservationPacket, WorldState,
)
from crowd_control_agent.methods.assessment.paper_b_v2.decision import decision
from crowd_control_agent.methods.assessment.paper_b_v2.query_ledger import PricedQueryLedger
from crowd_control_agent.methods.assessment.paper_b_v2.registry import run_method
from crowd_control_agent.provenance import digest, read, write


ACTIONS = ("u0", "u1a")
HURDLES = {"u0": 0., "u1a": 1.}
SCENE = {"id": "synthetic", "actions": [{"id": a} for a in ACTIONS]}
CAPACITY = {"id": "test"}
DURATIONS = {"spillback_people": 5.}
NAMES = ("stock",)
BOUNDS = {"stock": (0., 10.)}


def _record(unsafe, complete=True):
    return {"facility": "gate", "metric": "spillback_people", "value": 6. if unsafe else 0.,
            "threshold": 3., "exceedance": unsafe, "first_exceed_s": 10. if unsafe else None,
            "max_continuous_s": 5. if unsafe else 0., "cumulative_s": 5. if unsafe else 0.,
            "phase": "during_control" if unsafe else "none", "grid_complete": complete}


def _panel():
    return (
        {"u0": {"margin": 1, "J": 10., "effective": False}, "u1a": {"margin": 0, "J": 12., "effective": True}},
        {"u0": {"margin": 0, "J": 10., "effective": False}, "u1a": {"margin": 1, "J": 11., "effective": True}},
    )


def _history(track="A"):
    worlds = tuple(WorldState(i, {"stock": float(i)}, (float(i),), float(i)) for i in range(2))
    task = BenchmarkTask("synthetic", "sample", ACTIONS, HURDLES, 0., .2,
                         ObservationPacket(0, (), NAMES, BOUNDS), worlds, (101, 102), (7,), 4,
                         {"track": track, "split": "calibration" if track == "A" else "stress"})
    outcomes = {i: {a: BranchOutcome(**row, facility_summaries=(_record(row["margin"] > 0,
                                                                       complete=i == 0 or a == "u0"),))
                    for a, row in arms.items()} for i, arms in enumerate(_panel())}
    return build_history(task, track, "fixture", 7, outcomes)


def _write_cell(path, bind, arms):
    receipts = {a: {"receipt": {"success": True, "sqlite_quick_check": "ok", "seed": bind["seed"],
                                "max_mass_residual": 0, "exit_errors": 0, "simulation_threads": 8,
                                "roster_sha256": "same-roster"},
                    "process": {"exit_code": 0, "threads": 8, "other_console_pids_at_start": []}}
                for a in arms}
    data = {"binding": bind, "quality": dict.fromkeys(QUALITY, True),
            "scores": arms, "receipts": receipts,
            "facility_summaries": {a: [_record(row["margin"] > 0)] for a, row in arms.items()}}
    write(path, data | {"content_sha256": digest(data)})
    return data


def test_probe_cell_checks_seal_binding_receipts_and_quality(tmp_path):
    path = tmp_path / "w0.json"
    bind = {"seed": 7, "order": 0}
    data = _write_cell(path, bind, _panel()[0])
    def load(binding=bind):
        return load_probe_cell(path, binding, ACTIONS, duration_thresholds=DURATIONS)

    arms, seal = load()
    assert arms["u1a"].safe and not arms["u0"].safe
    assert arms["u1a"].margin == -1 and arms["u0"].margin == 1
    assert seal == digest(data)
    with pytest.raises(ValueError, match="misbound"):
        load({"seed": 8, "order": 0})
    changed = read(path)
    changed["scores"]["u0"]["J"] = 1.
    write(path, changed)
    with pytest.raises(ValueError, match="Changed"):
        load()
    data["scores"]["u1a"]["margin"] = 1
    write(path, data | {"content_sha256": digest(data)})
    with pytest.raises(ValueError, match="sign mismatch"):
        load()
    data["scores"]["u1a"]["margin"] = 0
    data["receipts"]["u1a"]["receipt"]["roster_sha256"] = "different"
    write(path, data | {"content_sha256": digest(data)})
    with pytest.raises(ValueError, match="Mispaired"):
        load()
    data["quality"]["paired_inputs"] = False
    write(path, data | {"content_sha256": digest(data)})
    with pytest.raises(ValueError, match="Quality"):
        load()


def test_probe_loader_checks_full_inventory_and_does_not_publish_hidden_outcomes(tmp_path):
    adapter = SimpleNamespace(scene_id="synthetic", actions=ACTIONS, hurdles=HURDLES,
                              feature_names=NAMES, feature_bounds=BOUNDS, duration_thresholds=DURATIONS,
                              benchmark_identity=lambda: {"scene": digest(SCENE), "capacity": digest(CAPACITY)})
    cand = {"id": "probe", "seed": 7, "target_regime": "I", "history": {"demand": {
        "preissue": {"route_rates_people_min": {"Q4a": 1, "Q4b": 1, "Q5": 1, "Q6": 1},
                     "station_pulse_phase_s": 0, "station_pulse_width_s": 10},
        "future_forecast": {"station_interarrival_s": 180, "horizon_s": 360,
                            "south_lateral_people_min": {"Q1": {"point": 2}, "Q2": {"point": 2}}}}},
        "corner_states": [{"id": f"c{i}", "state": {"stock": float(i)}} for i in range(4)]}
    cand["corner_states"][0]["extra_od_flows"] = [{"route": "example"}]
    flags = {"track": "macro_prescreened_stress", "formal_benchmark_allowed": False,
             "included_in_main_denominator": False}
    plan = flags | {"schema": 2, "scene": SCENE, "capacity": CAPACITY, "candidates": [cand],
                    "protocol": {"feature_bounds": BOUNDS, "issue_s": 180, "sample_period_s": 2, "tau_cond": .2,
                                 "special": {"main_comparison": {}}, "random_streams": {"search": 8}}}
    binding = digest(plan)
    write(tmp_path/"probe_plan.json", plan)
    panel = {}
    for i, corner in enumerate(cand["corner_states"]):
        payload = ({"state": corner["state"], "extra_od_flows": corner["extra_od_flows"]}
                   if "extra_od_flows" in corner else corner["state"])
        panel[i] = _panel()[i%2]
        _write_cell(tmp_path/f"scores/probe/o0/w{i}.json",
                    {"probe_sha256": binding, "candidate_id": "probe", "order": 0, "member": i,
                     "seed": 7, "corner_id": corner["id"], "world_sha256": digest(payload)}, panel[i])
    label = classify_panel_v2(panel, ACTIONS, HURDLES, 0, {}, .2)
    write(tmp_path/"probe_evaluation.json", flags | {"probe_sha256": binding, "candidates": [
        {"id": "probe", "corners": 4, "observed_regime": label["regime"], "classification": label}]})
    snapshot = {p: p.read_bytes() for p in tmp_path.rglob("*.json")}
    histories, proof = load_probe_bank(tmp_path, "test", adapter)
    assert histories[0].track == "B" and histories[0].extra_od_worlds == (0,)
    assert histories[0].classification["regime"] == "II"
    audit = _signed_margin_audit(histories)
    assert audit == {"checked": 8, "matched": 8, "match_rate": 1.,
                     "safe": {"count": 4, "min": -1., "median": -1., "max": -1.},
                     "unsafe": {"count": 4, "min": 1., "median": 1., "max": 1.}}
    assert histories[0].task.centre.world_id == 0 and not histories[0].task.observation.readings
    assert "extra_od_flows" not in histories[0].task.metadata
    assert proof["probe_binding"] == binding and snapshot == {p: p.read_bytes() for p in snapshot}
    write(tmp_path/"scores/probe/o1/w0.json", {})
    with pytest.raises(ValueError, match="Unexpected/missing"):
        load_probe_bank(tmp_path, "test", adapter)


def test_ledger_aliases_are_charged_and_deterministic():
    h = _history()
    replay = SingleOrderReplay(h)
    ledger = PricedQueryLedger(h.task, replay)
    r = ledger.query(1, "u1a", 101)
    assert r is ledger.query(1, "u1a", 102)
    assert r is ledger.query(1, "u1a", 101)
    with pytest.raises(ValueError, match="Unregistered"):
        ledger.query(1, "u1a", h.native_seed)
    out = decision("test", ledger=ledger, diagnostics={"confirmation_seeds": (102,)})
    audit = replay.audit(out)
    assert out.first_counterexample == 1 and out.queries_used == 2
    assert audit["unique_o0_cells"] == audit["repeated_o0_queries"] == 1
    assert audit["confirmation_o0_cells_already_in_search"] == 1
    assert not audit["confirmation_independent"]


def test_full_pool_expected_centre_and_worst_with_unresolved_severity():
    h = _history()
    row = evaluate_decision(h, decision("test", action="u1a"))
    s = summarize_replay([row])
    assert (s["SVR"], s["AIAR"], s["AIAR_spatial"], s["AIAR_pure_service_loss"]) == (.5, .5, .5, .5)
    assert s["WES_p95_pct"] is None and s["WES_p95_lower_bound_pct"] == 100
    assert s["WES_mean_lower_bound_pct"] == 50 and s["WES_unknown_worlds"] == 1
    assert s["net_saving"] == -1.5 and s["RDR_agg"] == -.15
    assert s["Regret"] == 0 and s["regret_coverage"] == .5
    assert s["SEAR"]["rate"] is None and s["Rec_IVa"]["rate"] is None
    centre = summarize_replay([row], "centre")
    assert centre["AIAR"] == centre["SVR"] == 0 and centre["net_saving"] == -2
    worst = summarize_replay([row], "worst")
    assert worst["AIAR"] == worst["SVR"] == 1
    assert s["QFC_censored_at"] == [0]
    oracle = evaluate_decision(h)
    assert [w["action"] for w in oracle["world_scores"]] == ["u1a", "u0"]
    assert summarize_replay([oracle])["Regret"] == 0
    assert summarize_replay([oracle])["QFC_censored_at"] is None
    with pytest.raises(ValueError, match="Cannot combine"):
        summarize_replay([row, evaluate_decision(_history("B"))])
    with pytest.raises(ValueError, match="Incomplete"):
        build_history(h.task, "A", "x", 7, {0: h.outcomes[0]})
    with pytest.raises(ValueError, match="regime"):
        build_history(replace(h.task), "A", "x", 7, h.outcomes, expected_regime="0")


def test_safety_confusion_and_tied_rank():
    rows = [{"native_margin": n, "predicted_margin": p, "native_J": i, "predicted_J": i}
            for i, (n,p) in enumerate(((0,-2), (0,1), (1,-1), (1,2)))]
    s = fidelity(rows)
    assert s["n"] == 4 and s["accuracy"] == .5
    assert s["false_safe_rate"] == s["false_unsafe_rate"] == .5
    assert s["J"]["pearson"] == pytest.approx(1.)
    assert s["margin"]["spearman"] > 0
    assert fidelity([rows[0]])["margin"]["spearman"] is None


def test_macro_fidelity_records_the_registered_b2_prediction_once_per_cell():
    h = _history()
    adapter = SimpleNamespace(scene_id=h.task.scene_id, actions=ACTIONS, hurdles=HURDLES,
                              feature_names=NAMES, feature_bounds=BOUNDS,
                              extract_feedback_signals=lambda task: {},
                              build_verification_rule=lambda *args: None,
                              predict_macro=lambda task, w, a: h.outcomes[w.world_id][a])
    counted = _CountingMacro(adapter, h)
    result = run_method("b2_macro_rmpc", h.task, counted)
    assert result.regime_estimate == "II"
    assert len(counted.rows) == 4
    assert fidelity(counted.rows)["accuracy"] == 1.


def test_conservation_audit_checks_both_false_prunes_and_numeric_lower_bound():
    h = _history()
    predictions = {(w, a): row for w, arms in h.outcomes.items() for a, row in arms.items()}
    predictions[1, "u1a"] = replace(predictions[1, "u1a"], conservation_margin_lower_bound=.5)
    audit = _audit_conservation(h, predictions, .1)
    assert not audit["pruned_actions"]
    assert audit["by_action"]["u1a"]["unsafe_branches_above_threshold"] == 1
    predictions[0, "u1a"] = replace(predictions[0, "u1a"], conservation_margin_lower_bound=.5)
    with pytest.raises(ValueError, match="false prune"):
        _audit_conservation(h, predictions, .1)
    predictions[0, "u1a"] = h.outcomes[0]["u1a"]
    predictions[1, "u1a"] = replace(predictions[1, "u1a"], conservation_margin_lower_bound=2.)
    with pytest.raises(ValueError, match="exceeds native"):
        _audit_conservation(h, predictions, .1)
