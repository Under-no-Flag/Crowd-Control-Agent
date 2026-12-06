"""Non-spatial dual-track registration, certification and CLI regressions."""
from copy import deepcopy
from pathlib import Path
import sys

import pytest

from crowd_control_agent.cli import main
from crowd_control_agent.evaluation import dual_track_bank as bank
from crowd_control_agent.provenance import digest, read, write

ROOT = Path(__file__).resolve().parents[1]
PRESET = "paper_b_dual_track_bank_v2_pilot"
INDEX = ROOT / f"config/experiments/heldout/{PRESET}_index.json"
PROTOCOL = ROOT / f"config/experiments/protocols/{PRESET}.json"
EVIDENCE = ROOT / f"config/experiments/heldout/{PRESET}_evidence.json"


@pytest.fixture
def inputs():
    return read(PROTOCOL), read(INDEX), read(EVIDENCE)


@pytest.fixture
def registered(inputs):
    protocol, reference, evidence = inputs
    return bank.build_dual_track_registry(protocol, reference), evidence


def test_outcome_blind_deterministic_registration(inputs):
    protocol, reference, _ = inputs
    registry = bank.build_dual_track_registry(protocol, reference)
    assert registry == bank.build_dual_track_registry(protocol, reference)
    assert registry["reference_digest"] == digest(reference)
    assert registry["protocol_digest"] == digest(protocol)
    assert len(registry["records"]) == 12
    seeds = [s for row in registry["records"] for stream in row["streams"].values() for s in stream]
    assert len(seeds) == len(set(seeds)) == 12 * sum(protocol["random_streams"].values())
    assert all(set(row["streams"]) == set(bank.STREAMS) for row in registry["records"])
    assert not registry["formal_benchmark_allowed"]


@pytest.mark.parametrize("defect,match", [
    ("id", "Duplicate id"), ("history_ref", "Duplicate history_ref"),
    ("roster_ref", "Duplicate roster_ref"), ("prefix_ref", "Duplicate prefix_ref"),
    ("family_track", "family crosses"), ("family_split", "family crosses"),
    ("stratum", "pre-declared"), ("reviewed", "unreviewed"),
    ("outcome", "outcome labels"), ("deficit", "fixed input-stratum"),
])
def test_registry_rejects_leakage_and_invalid_design(inputs, defect, match):
    protocol, reference, _ = inputs
    rows = reference["records"]
    if defect in ("id", "history_ref", "roster_ref", "prefix_ref"):
        rows[-1][defect] = rows[0][defect]
    elif defect == "family_track":
        rows[-1]["family"] = rows[0]["family"]
    elif defect == "family_split":
        rows[2]["family"] = rows[0]["family"]
    elif defect == "stratum":
        rows[0]["source_stratum"] = "undeclared"
    elif defect == "reviewed":
        rows[0]["reviewed"] = False
    elif defect == "outcome":
        rows[0]["target_regime"] = "I"
    else:
        rows.pop()
    with pytest.raises(ValueError, match=match):
        bank.build_dual_track_registry(protocol, reference)


def test_track_a_zero_rejection_and_quality_denominator(registered):
    registry, evidence = registered
    result = bank.evaluate_track_a(registry, evidence["track_a"])
    assert result["registered_count"] == result["denominator"] == 8
    assert result["quality_passed"] == result["admitted_count"] == 7
    assert result["quality_rejected"] == 1
    assert result["regime_counts"] == {"0": 1, "I": 1, "II": 1, "III": 1, "IV-a": 1, "IV-b": 2}
    assert result["seed_boundary_count"] == 1
    assert result["by_split"]["validation"]["quality_rejected"] == 1
    assert result["by_split"]["calibration"]["registered_count"] == 2
    assert result["by_input_stratum"]["validation"]["input_b"]["quality_rejected"] == 1
    assert result["records"][-1]["failed_quality"] == ["accounting_valid"]
    assert result["records"][-1]["regime"] is None
    boundary = [r for r in result["records"] if r["seed_boundary"]]
    assert len(boundary) == 1 and boundary[0]["regime"] == "IV-b"
    assert boundary[0]["id"] in result["admitted_ids"]
    assert result["registry_digest"] == digest(registry)
    assert result["evidence_digest"] == digest(evidence["track_a"])
    assert not result["final_evaluation_used"]
    assert not result["formal_benchmark_allowed"]


@pytest.mark.parametrize("defect,match", [
    ("cross_track", "cross-track"),
    ("duplicate", "duplicated"),
    ("missing", "Missing certification"),
    ("stream", "label stream mismatch"),
    ("source_digest", "source digest"),
    ("bad_panel", "Incomplete abstract panel"),
    ("bad_quality", "Quality flags must be boolean"),
    ("registry", "Registry sources"),
])
def test_invalid_evidence_is_an_error_not_extra_rejection(registered, defect, match):
    registry, evidence = registered
    main_evidence = evidence["track_a"]
    rows = main_evidence["rows"]
    if defect == "cross_track":
        rows.append(evidence["track_b"]["rows"][0])
    elif defect == "duplicate":
        rows.append(deepcopy(rows[0]))
    elif defect == "missing":
        rows.pop()
    elif defect == "stream":
        rows[0]["label_seeds"] = registry["records"][0]["streams"]["final_evaluation"]
    elif defect == "source_digest":
        rows[0]["source_record_digest"] = "changed"
    elif defect == "bad_panel":
        rows[0]["blocks"] = []
    elif defect == "bad_quality":
        rows[0]["quality"]["paired_inputs"] = 1
    else:
        registry["records"][0]["streams"]["search"][0] = -1
    with pytest.raises(ValueError, match=match):
        bank.evaluate_track_a(registry, main_evidence)


def test_track_b_separate_funnel_and_provenance(registered):
    registry, evidence = registered
    result = bank.register_track_b_funnel(registry, evidence["prescreen_log"], evidence["track_b"])
    assert [result[k] for k in ("scanned", "prescreened", "quality_passed", "quality_rejected")] == [4, 3, 2, 1]
    assert result["confirmed_by_regime"] == {"0": 0, "I": 0, "II": 0, "III": 0, "IV-a": 1, "IV-b": 1}
    assert result["by_split"]["validation"]["scanned"] == 2
    assert result["by_split"]["validation"]["quality_passed"] == 0
    assert result["prescreen_log_digest"] == digest(evidence["prescreen_log"])
    assert not result["included_in_main_denominator"]
    assert bank.evaluate_track_a(registry, evidence["track_a"])["denominator"] == 8


@pytest.mark.parametrize("defect,match", [
    ("cross_track_log", "cross-track prescreen"),
    ("cross_track_evidence", "cross-track certification"),
    ("not_prescreened", "cross-track certification"),
    ("missing_scan", "Incomplete scan log"),
    ("stream", "prescreen provenance"),
])
def test_track_b_funnel_rejects_mixed_or_incomplete_inputs(registered, defect, match):
    registry, evidence = registered
    log, labels = evidence["prescreen_log"], evidence["track_b"]
    if defect == "cross_track_log":
        row = registry["records"][0]
        log["rows"].append({"id": row["id"], "source_record_digest": row["source_record_digest"],
                            "search_seeds": row["streams"]["search"], "prescreened": True})
    elif defect == "cross_track_evidence":
        labels["rows"].append(evidence["track_a"]["rows"][0])
    elif defect == "not_prescreened":
        log["rows"][0]["prescreened"] = False
    elif defect == "stream":
        log["rows"][0]["search_seeds"] = labels["rows"][0]["label_seeds"]
    else:
        log["rows"].pop()
    with pytest.raises(ValueError, match=match):
        bank.register_track_b_funnel(registry, log, labels)


@pytest.mark.parametrize("fallback", [False, True])
def test_identifiability_and_band(fallback, monkeypatch):
    if fallback:
        monkeypatch.setitem(sys.modules, "numpy", None)
    bad = bank.audit_identifiability_and_band(
        [[1, 2, 0], [2, 4, 0]], ["x", "y", "z"], 1, 8, 1,
        {"a1": {"safe_rate": .1, "rescue_rate": 0}, "a2": {"safe_rate": .1, "rescue_rate": .1}},
        min_rank=2, max_zero_dims=0, max_disc_share=.5, min_safe_rate=.5)
    assert bad["effective_rank"] == 1
    assert bad["singular_values"] == pytest.approx([5, 0], abs=1e-7)
    assert bad["zero_sensitivity_dims"] == ["z"]
    assert bad["column_l2_norms"] == pytest.approx({"x": 5**.5, "y": 20**.5, "z": 0})
    assert bad["discrepancy_trace_share"] == .8
    assert not bad["identifiability_pass"] and not bad["action_band_pass"]
    assert bad["inactive_rescue_actions"] == ["a1"]
    good = bank.audit_identifiability_and_band(
        [[2, 0], [0, 1], [1, 1]], ["x", "y"], 2, 1, 1,
        {"a1": {"safe_rate": .5, "rescue_rate": 0}}, max_disc_share=.25)
    assert good["effective_rank"] == 2
    assert good["singular_values"] == pytest.approx([((7+13**.5)/2)**.5, ((7-13**.5)/2)**.5])
    assert good["zero_sensitivity_dims"] == []
    assert good["discrepancy_trace_share"] == .25
    assert good["identifiability_pass"] and good["action_band_pass"]
    no_band = bank.audit_identifiability_and_band([[1]], ["x"])
    assert no_band["action_band_pass"] is None and no_band["discrepancy_trace_share"] is None


def test_identifiability_input_validation():
    for matrix, names in [([], ["x"]), ([[1, 2]], ["x"]), ([[float("nan")]], ["x"]),
                          ([[1, 2]], ["x", "x"]), ([[True]], ["x"])]:
        with pytest.raises(ValueError):
            bank.audit_identifiability_and_band(matrix, names)
    with pytest.raises(ValueError):
        bank.audit_identifiability_and_band([[1]], ["x"], obs_trace=1, disc_trace=-1, sim_trace=1)


def test_identifiability_thresholds_independently_gate():
    assert not bank.audit_identifiability_and_band([[1, 0]], ["x", "y"], min_rank=2,
                                                   max_zero_dims=1)["identifiability_pass"]
    assert not bank.audit_identifiability_and_band([[1, 0]], ["x", "y"], min_rank=1,
                                                   max_zero_dims=0)["identifiability_pass"]
    assert not bank.audit_identifiability_and_band([[1]], ["x"], 1, 8, 1,
                                                   max_disc_share=.5)["identifiability_pass"]
    assert bank.audit_identifiability_and_band([[1, 0]], ["x", "y"], min_rank=1,
                                               max_zero_dims=1)["identifiability_pass"]


def test_offline_cli_plan_register_evaluate_verify(tmp_path, capsys):
    args = ["--workspace", str(ROOT), "--preset", PRESET, "--out", str(tmp_path)]
    folder = tmp_path / PRESET
    main(["plan", *args])
    assert not folder.exists()
    main(["register", *args])
    main(["evaluate", *args, "--reference", str(EVIDENCE)])
    main(["verify", *args, "--reference", str(EVIDENCE)])
    report = read(folder / "evaluation.json")
    assert report["track_a"]["admitted_count"] == 7
    assert report["track_b"]["scanned"] == 4
    assert report["identifiability"]["identifiability_pass"]
    assert report["native_branches_launched"] == 0
    assert not report["formal_benchmark_allowed"]
    assert '"verified": true' in capsys.readouterr().out
    write(folder / "evaluation.json", {"tampered": True})
    with pytest.raises(SystemExit, match="2"):
        main(["verify", *args, "--reference", str(EVIDENCE)])
    assert "Changed or missing frozen bank input" in capsys.readouterr().err


def test_track_b_macro_prescreener_generates_funnel_log(registered):
    registry, _ = registered
    contract = registry["protocol"]["oracle_contract"]
    actions = contract["actions"]
    n = contract["world_count"]
    track_b_ids = [r["id"] for r in registry["records"] if r["track"] == bank.TRACK_B]

    def make_panel(mode):
        panel = {}
        for w in range(n):
            if mode == "regime_iii":
                # a1 and a2 both universally safe/effective with reversing costs
                c1, c2 = (40.0, 60.0) if w < n // 2 else (60.0, 40.0)
                panel[w] = {
                    actions[0]: {"margin": 1.0, "J": 100.0, "effective": False},
                    actions[1]: {"margin": 0.0, "J": c1, "effective": True},
                    actions[2]: {"margin": 0.0, "J": c2, "effective": True},
                    **{a: {"margin": 1.0, "J": 120.0, "effective": True} for a in actions[3:]},
                }
            elif mode == "scarce":
                # a1 unsafe on 10% of worlds (high scarcity 5-15%), safe on 90%
                unsafe_a1 = w < max(1, round(0.10 * n))
                panel[w] = {
                    actions[0]: {"margin": 1.0, "J": 100.0, "effective": False},
                    actions[1]: {"margin": 1.0 if unsafe_a1 else 0.0, "J": 70.0, "effective": True},
                    **{a: {"margin": 1.0, "J": 120.0, "effective": True} for a in actions[2:]},
                }
            else:
                # pure Regime 0: u0 universally safe, no intervention saves cost
                panel[w] = {
                    actions[0]: {"margin": 0.0, "J": 50.0, "effective": False},
                    **{a: {"margin": 0.0, "J": 80.0, "effective": True} for a in actions[1:]},
                }
        return {"panel": panel, "centre": n - 1, "verification": {}}

    modes = ["regime_iii", "scarce"] + ["calm"] * (len(track_b_ids) - 2)
    macro_panels = {cid: make_panel(m) for cid, m in zip(track_b_ids, modes)}
    out = bank.prescreen_macro_candidates(
        registry, macro_panels, ("scarce_counterexample", "regime_iii_reversal", "map_trap_reversal")
    )
    assert out["scanned"] == len(track_b_ids)
    assert out["prescreened"] == 2
    assert out["target_hits"]["regime_iii_reversal"] == 1
    assert out["target_hits"]["scarce_counterexample"] == 1
    assert out["target_hits"]["map_trap_reversal"] == 1
    assert out["prescreen_log"]["registry_digest"] == digest(registry)
    assert sum(r["prescreened"] for r in out["prescreen_log"]["rows"]) == 2
    with pytest.raises(ValueError, match="Invalid or empty Track B prescreening targets"):
        bank.prescreen_macro_candidates(registry, macro_panels, ("unknown_target",))
