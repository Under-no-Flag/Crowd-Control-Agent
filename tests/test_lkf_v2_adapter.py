"""Contract tests for Lan Kwai Fong v3 Paper B adapter, multi-order replay, and Wine preflight."""

from __future__ import annotations

from argparse import Namespace
from contextlib import nullcontext
from math import isfinite
from pathlib import Path
from types import SimpleNamespace

import pytest

from crowd_control_agent.analysis import paper_b_v2_multi_order as multi
from crowd_control_agent.analysis.facility_exceedance import signed_facility_margins
from crowd_control_agent.analysis.paper_b_v2_diagnostic import _resolve_bank_adapter
from crowd_control_agent.evaluation.lkf_replay import QUALITY
from crowd_control_agent.experiments import lkf_track_b as lkf_exp, track_b_regime_probe as probe
from crowd_control_agent.methods.assessment.paper_b_v2.adapters import (
    LKFSceneAdapter,
    builtin_registry,
    load_lkf_task_from_bank,
)
from crowd_control_agent.methods.assessment.paper_b_v2.adapters.lkf import FEATURES
from crowd_control_agent.methods.assessment.paper_b_v2.contracts import (
    BenchmarkTask,
    BranchOutcome,
    ObservationPacket,
    SceneAdapter,
    WorldState,
)
from crowd_control_agent.orchestration import lkf_wine
from crowd_control_agent.provenance import digest, read, sha, write

ROOT = Path(__file__).resolve().parents[1]
PRESET_R4 = read(ROOT / "config/experiments/presets/paper_b_lkf_track_b_r4.json")


def _world(wid, stock=14.0, dwell=36.0, surge=1.0, share=0.5, queen=0.9):
    vec = (stock, dwell, surge, share, queen)
    return WorldState(wid, dict(zip(FEATURES, vec)), vec, 0.0)


def test_lkf_adapter_registry_and_contract_attributes():
    reg = builtin_registry(ROOT)
    adapter = reg.get("lkf_mode_b_v3")
    assert isinstance(adapter, LKFSceneAdapter)
    assert isinstance(adapter, SceneAdapter)
    assert adapter.actions == ("u0", "u1", "u2", "u3", "u4", "u5")
    assert dict(adapter.hurdles) == {"u0": 0, "u1": 240, "u2": 160, "u3": 360, "u4": 480, "u5": 400}
    assert adapter.feature_names == FEATURES
    assert dict(adapter.duration_thresholds) == {
        "density_people_m2": 10.0,
        "low_speed_m_s": 15.0,
        "spillback_people": 30.0,
    }
    ident = adapter.benchmark_identity()
    assert set(ident) == {"scene", "capacity", "protocol", "layout"}


def test_lkf_macro_physics_directionality_and_channels():
    adapter = LKFSceneAdapter(ROOT)
    low = _world("low", stock=10.0, dwell=30.0, surge=0.65, share=0.50, queen=0.8)
    high = _world("high", stock=26.0, dwell=45.0, surge=1.55, share=0.55, queen=1.2)

    for w in (low, high):
        for arm in adapter.actions:
            out = adapter.predict_macro(None, w, arm)
            assert isinstance(out, BranchOutcome)
            assert isfinite(out.margin) and isfinite(out.J) and out.J > 0
            assert out.effective is (arm != "u0")
            assert out.margin == pytest.approx(max(out.facility_margins.values()))
            assert "diag_s1::rolling_flow_people_min_m" in out.facility_margins
            assert "floor_lkf_turn::density_people_m2" in out.facility_margins
            assert "wellington_w::spillback_people" in out.facility_margins
            assert "diag_n2::spillback_people" in out.facility_margins
            assert "lkf_reserve::spillback_people" in out.facility_margins

    # Higher demand increases baseline risk and travel cost
    u0_low = adapter.predict_macro(None, low, "u0")
    u0_high = adapter.predict_macro(None, high, "u0")
    assert u0_high.margin > u0_low.margin and u0_high.J > u0_low.J

    # u1 one-way detour increases travel time at light load while lowering bidirectional slope flow margin
    u1_low = adapter.predict_macro(None, low, "u1")
    assert u1_low.J > u0_low.J
    assert u1_low.facility_margins["diag_s2::rolling_flow_people_min_m"] < u0_low.facility_margins["diag_s2::rolling_flow_people_min_m"]

    # u5 stricter wave meter creates higher approach spillback pressure than u3
    u3_high = adapter.predict_macro(None, high, "u3")
    u5_high = adapter.predict_macro(None, high, "u5")
    assert u5_high.facility_margins["wellington_w::spillback_people"] > u3_high.facility_margins["wellington_w::spillback_people"]

    # u4 physical reserve relieves diag_n2 queue relative to u3
    u4_high = adapter.predict_macro(None, high, "u4")
    assert u4_high.facility_margins["diag_n2::spillback_people"] <= u3_high.facility_margins["diag_n2::spillback_people"]

    with pytest.raises(ValueError):
        adapter.predict_macro(None, low, "u99")


def test_lkf_feedback_signals_and_verification_rule():
    adapter = LKFSceneAdapter(ROOT)
    readings = (
        {"camera": "queen_east_public", "observed_at": 100, "available_at": 102,
         "occupancy_people": 12, "forward_crossings_people": 4, "reverse_crossings_people": None},
        {"camera": "queen_east_public", "observed_at": 175, "available_at": 178,
         "occupancy_people": 24, "forward_crossings_people": 9, "reverse_crossings_people": 3},
        {"camera": "wellington_public", "observed_at": 170, "available_at": 172,
         "occupancy_people": 18, "forward_crossings_people": 6, "reverse_crossings_people": 2},
        # Verification-only sensor must be ignored by extract_feedback_signals
        {"camera": "core_lower", "observed_at": 170, "available_at": 172,
         "occupancy_people": 999, "forward_crossings_people": 999, "reverse_crossings_people": 999},
    )
    pool = (
        _world("c0", stock=10.0, surge=0.80, share=0.45),
        _world("c1", stock=12.0, surge=0.90, share=0.48),
        _world("c2", stock=18.0, surge=1.20, share=0.60),
        _world("c3", stock=22.0, surge=1.40, share=0.70),
    )
    task = BenchmarkTask(
        adapter.scene_id, "lkf-test", adapter.actions, adapter.hurdles, 0.0, 0.2,
        ObservationPacket(180.0, readings, FEATURES, adapter.feature_bounds),
        pool, (9501,), (9502,),
    )
    sig = adapter.extract_feedback_signals(task)
    assert "queen_east_public/occupancy_people" in sig
    assert "wellington_public/forward_crossings_people" in sig
    assert all(not k.startswith("core_lower/") for k in sig)

    rule = adapter.build_verification_rule(task, "u1", ["c0", "c1"])
    assert rule is not None and rule["action"] == "u1" and rule["pool_purity"] == 1.0
    assert set(rule["covered_world_ids"]) == {"c0", "c1"}
    assert adapter.build_verification_rule(task, "u1", []) is None
    with pytest.raises(ValueError):
        adapter.build_verification_rule(task, "u0", ["c0"])


def _lkf_facility_summary(unsafe: bool):
    return [
        {
            "facility": "diag_s2",
            "metric": "rolling_flow_people_min_m",
            "value": 46.0 if unsafe else 28.0,
            "threshold": 40.0,
            "exceedance": bool(unsafe),
            "first_exceed_s": 210.0 if unsafe else None,
            "max_continuous_s": 60.0 if unsafe else 0.0,
            "cumulative_s": 60.0 if unsafe else 0.0,
            "phase": "during_control" if unsafe else "none",
            "grid_complete": True,
        },
        {
            "facility": "floor_lkf_turn",
            "metric": "density_people_m2",
            "value": 3.4 if unsafe else 1.8,
            "threshold": 3.0,
            "exceedance": bool(unsafe),
            "first_exceed_s": 220.0 if unsafe else None,
            "max_continuous_s": 14.0 if unsafe else 0.0,
            "cumulative_s": 14.0 if unsafe else 0.0,
            "phase": "during_control" if unsafe else "none",
            "grid_complete": True,
        },
        {
            "facility": "wellington_w",
            "metric": "spillback_people",
            "value": 2.0,
            "threshold": 10.0,
            "exceedance": False,
            "first_exceed_s": None,
            "max_continuous_s": 0.0,
            "cumulative_s": 0.0,
            "phase": "none",
            "grid_complete": True,
        },
    ]


def _build_synthetic_lkf_m3_bank(tmp_path: Path):
    adapter = LKFSceneAdapter(ROOT)
    base_cand = PRESET_R4["candidates"][0]
    preset = {
        **PRESET_R4,
        "id": "lkf_syn3",
        "candidates": [
            {**base_cand, "id": f"r4i_o{o}", "seed": 9501 + o}
            for o in range(3)
        ],
    }
    preset = probe.validate_preset(preset, adapter="lkf_v3")
    plan = lkf_exp.design(ROOT, tmp_path, preset)
    plan_id = digest(plan)
    write(tmp_path / "probe_plan.json", plan)

    obs_doc = {
        "issue_time": 180,
        "observations": [
            {"camera": "queen_east_public", "observed_at": 175, "available_at": 178,
             "occupancy_people": 15, "forward_crossings_people": 5, "reverse_crossings_people": 4},
            {"camera": "queen_wyndham_public", "observed_at": 175, "available_at": 177,
             "occupancy_people": 12, "forward_crossings_people": 3, "reverse_crossings_people": 2},
            {"camera": "wellington_public", "observed_at": 175, "available_at": 178,
             "occupancy_people": 10, "forward_crossings_people": 4, "reverse_crossings_people": 1},
        ],
    }

    for c in plan["candidates"]:
        cid = c["id"]
        obs_path = tmp_path / "observations" / f"{cid}.json"
        write(obs_path, obs_doc)
        obs_hash = sha(obs_path)
        for m, corner in enumerate(c["corner_states"]):
            binding = probe._binding(plan_id, c, m, corner)
            scores, summaries, receipts = {}, {}, {}
            for arm in adapter.actions:
                unsafe = arm == "u0" or (arm == "u2" and m >= 2)
                scores[arm] = {
                    "margin": 1 if unsafe else 0,
                    "J": 180000.0 if arm == "u0" else (150000.0 if arm == "u1" else 160000.0),
                    "effective": arm != "u0",
                }
                summaries[arm] = _lkf_facility_summary(unsafe)
                receipts[arm] = {
                    "receipt": {
                        "success": True,
                        "sqlite_quick_check": "ok",
                        "simulation_threads": 8,
                        "max_mass_residual": 0,
                        "exit_errors": 0,
                        "seed": c["seed"],
                        "action": arm,
                        "public_observation_sha256": obs_hash,
                        "preissue_state_sha256": f"pre-{cid}",
                        "population_sha256": corner["planned_population_sha256"],
                    },
                    "process": {
                        "threads": 8,
                        "exit_code": 0,
                        "other_console_pids_at_start": [],
                    },
                }
            payload = {
                "binding": binding,
                "quality": dict.fromkeys(sorted(QUALITY), True),
                "scores": scores,
                "facility_summaries": summaries,
                "receipts": receipts,
                "included_in_main_denominator": False,
                "formal_benchmark_allowed": False,
            }
            write(probe._score_path(tmp_path, cid, m), {**payload, "content_sha256": digest(payload)})

    report = probe._evaluate(tmp_path, plan, plan_id)
    write(tmp_path / "probe_evaluation.json", report)
    return adapter


def test_lkf_signed_margins_multi_order_loader_and_replay(tmp_path):
    adapter = _build_synthetic_lkf_m3_bank(tmp_path)

    # Verify rolling_flow_people_min_m + sustained metrics parse cleanly
    m_safe, ch_safe = signed_facility_margins(
        _lkf_facility_summary(False), duration_thresholds=adapter.duration_thresholds, legacy_margin=0
    )
    m_bad, ch_bad = signed_facility_margins(
        _lkf_facility_summary(True), duration_thresholds=adapter.duration_thresholds, legacy_margin=1
    )
    assert m_safe <= 0 < m_bad
    assert "diag_s2::rolling_flow_people_min_m" in ch_safe

    resolved_adapter, loader = _resolve_bank_adapter(tmp_path, ROOT)
    assert isinstance(resolved_adapter, LKFSceneAdapter)
    assert loader is load_lkf_task_from_bank

    histories, manifest = multi.load_bank(tmp_path, resolved_adapter, task_loader=loader, bank_label="lkf-syn")
    assert len(histories) == 1
    assert manifest["scene_id"] == "lkf_mode_b_v3"
    assert manifest["certification_orders"] == 3
    assert manifest["formal_benchmark_allowed"] is False

    out = multi.run_multi_order_evaluation(
        histories, resolved_adapter, manifest=manifest, budgets=(12,),
        enable_b5=False, include_v22=True, include_v3=True,
    )
    assert out["native_simulations_launched"] == 0
    assert "Ours-v3@12" in out["method_results"]
    assert "Ours-v2.2@12" in out["method_results"]


def test_lkf_wine_preflight_and_slot_limits(tmp_path, monkeypatch):
    monkeypatch.setattr(lkf_exp, "sys", SimpleNamespace(platform="linux"))
    monkeypatch.setattr(probe, "sys", SimpleNamespace(platform="linux"))
    preset = probe.validate_preset(PRESET_R4, adapter="lkf_v3")
    out = tmp_path / "native_banks" / "lkf_r4"

    # Mock Linux path preflight (< 185 incl Z:)
    plan = lkf_exp.design(ROOT, out, preset)
    assert plan["wine"] is True and plan["threads"] == 1
    assert "orchestration/lkf_wine.py" in plan["sources"]
    assert len(plan["people_mmdb_max_path"]) + 2 < 185

    # CLI accepts up to 48 workers on Linux for lkf_v3 and rejects 49
    for w in (24, 48):
        args = Namespace(
            stage="plan", workspace=ROOT, out=ROOT / "native_banks",
            workers=w, config=None, initializer=None, assessment=None,
            policy=None, bank_dir=None, frozen_workspace=None,
            dispatch_config=None, reference=None,
        )
        summary = probe.command(args, PRESET_R4)
        assert summary["threads_per_branch"] == 1 and summary["max_workers"] == 24

    bad_args = Namespace(
        stage="plan", workspace=ROOT, out=ROOT / "native_banks",
        workers=49, config=None, initializer=None, assessment=None,
        policy=None, bank_dir=None, frozen_workspace=None,
        dispatch_config=None, reference=None,
    )
    with pytest.raises(ValueError, match="at most 48"):
        probe.command(bad_args, PRESET_R4)

    # lkf_wine.run_build mocks pinned single CPU
    monkeypatch.setattr(lkf_wine, "os", SimpleNamespace(
        sched_getaffinity=lambda pid: set(range(64)),
        environ={"MM_WINE": "fake-wine", "MM_CONSOLE": "fake-console"},
    ))
    monkeypatch.setattr(lkf_wine, "exclusive", lambda path: nullcontext())
    monkeypatch.setattr(lkf_wine, "_live", lambda: [])
    build_dir = tmp_path / "m"

    def fake_popen(cmd, **kw):
        assert cmd[:3] == ["taskset", "-c", "63"] and cmd[-2:] == ["--threads", "1"]
        (build_dir / "controls.mm").write_text("mock-mm")
        write(build_dir / "build_receipt.json", {
            "success": True,
            "model_sha256": sha(build_dir / "controls.mm"),
            "native_polarities": {},
        })
        return SimpleNamespace(pid=77)

    monkeypatch.setattr(lkf_wine, "subprocess", SimpleNamespace(Popen=fake_popen, STDOUT=-2))
    monkeypatch.setattr(lkf_wine, "wait_console", lambda process, cpu: (0, {"last_mask": [cpu]}))
    receipt = lkf_wine.run_build(
        build_dir, {"mode": "build", "model": "Z:\\base.mm"}, ["controls.mm"], tmp_path / "w.py", "K"
    )
    assert receipt["success"] is True and (build_dir / "build_files.json").is_file()
