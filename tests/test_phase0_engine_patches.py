"""Unit tests for Phase 0 common engine patches (offline, zero native launches)."""

from __future__ import annotations

from contextlib import nullcontext
import json
from pathlib import Path
from threading import Barrier
from types import SimpleNamespace

import numpy as np
import pytest

from crowd_control_agent.cli import main as cli_main
from crowd_control_agent.evaluation.delayed_verification import (
    DelayedVerificationConfig,
    evaluate_delayed_verification,
    wait_period_exceeded,
)
from crowd_control_agent.evaluation.monotone_certification import (
    aggregate_pruned_panel,
    certify_history_monotone_v2,
    pending_cells_for_order,
)
from crowd_control_agent.evaluation.urban_oracle_v2 import classify_history_v2
from crowd_control_agent.experiments import (
    itaewon_special,
    native_dual_track_bank as nbank,
    urban_prefix_calibration as prefix,
)
from crowd_control_agent.methods.assessment.paper_b_v2.contracts import (
    BenchmarkTask,
    BranchOutcome,
    ObservationPacket,
    WorldState,
)
from crowd_control_agent.methods.assessment.paper_b_v2.query_ledger import PricedQueryLedger
from crowd_control_agent.methods.assessment.paper_b_v2.interfaces import (
    ObservablePolicy,
    ObservationModel,
)
from crowd_control_agent.methods.assessment.paper_b_v2.physres_v3 import (
    RESOLUTION_STATUSES,
    PhysResActiveV3,
)
from crowd_control_agent.methods.assessment.paper_b_v2.rkhs_socp import (
    RkhsSocpUncertaintySet,
    signed_kernel,
)
from crowd_control_agent.orchestration import (
    fuzimiao_wine,
    urban_wine,
    wine_throughput,
)
from crowd_control_agent.provenance import digest, read, write

ROOT = Path(__file__).resolve().parents[1]


# ---------------------------------------------------------------------------
# 1. Exact Monotone Safety-Pruning Certifier
# ---------------------------------------------------------------------------


def _synthetic_panels_all_regimes():
    """Return panels covering all 6 MECE regimes with cross-order safety flips."""
    actions = ("u0", "u1", "u2")
    hurdles = {"u0": 0.0, "u1": 10.0, "u2": 15.0}
    seeds = (101, 102, 103, 104, 105)
    worlds = (0, 1, 2, 3)

    def mk(spec):
        # spec: {(w, a, s_idx): (margin, J, eff)}
        panel = {}
        for w in worlds:
            panel[w] = {}
            for a in actions:
                panel[w][a] = {}
                for si, s in enumerate(seeds):
                    m, j, e = spec(w, a, si)
                    panel[w][a][s] = {"margin": m, "J": j, "effective": e}
        return panel

    return actions, hurdles, seeds, worlds, {
        # Regime 0: u0 safe everywhere across all orders, no intervention beats hurdle
        "0": mk(lambda w, a, si: (-0.4, 100.0 if a == "u0" else 98.0, a != "u0")),
        # Regime I: u0 flips unsafe on order 2 in w=1, u1 universally safe & saves cost
        "I": mk(lambda w, a, si: (
            (0.2 if (w == 1 and si >= 2) else -0.3, 120.0, False) if a == "u0"
            else (-0.5, 80.0, True) if a == "u1"
            else (0.4 if (w == 0 and si == 0) else -0.2, 95.0, True)
        )),
        # Regime II: u1 safe only on w in {0, 1}, unsafe on w in {2, 3} at order 1
        "II": mk(lambda w, a, si: (
            (0.3, 120.0, False) if a == "u0"
            else ((-0.4 if w in (0, 1) else (0.25 if si >= 1 else -0.1)), 85.0, True) if a == "u1"
            else (0.5, 110.0, True)
        )),
        # Regime III: u1 and u2 both universally safe, reverse J order across w=0 vs w=3
        "III": mk(lambda w, a, si: (
            (0.2 if si == 0 else -0.1, 150.0, False) if a == "u0"
            else (-0.3, 80.0 + 15.0 * w, True) if a == "u1"
            else (-0.2, 125.0 - 15.0 * w, True)
        )),
        # Regime IV-a: every action unsafe at order 0 -> early termination on orders 1..4
        "IV-a": mk(lambda w, a, si: (0.2 + 0.05 * si, 100.0, a != "u0")),
        # Regime IV-b: safe action exists on w=0 (effective=False!) and w=1..3 unsafe
        "IV-b": mk(lambda w, a, si: (
            (0.3, 100.0, False) if a == "u0"
            else (-0.1 if w == 0 else 0.2, 99.0, False) if a == "u1"
            else (0.4, 110.0, True)
        )),
    }


def test_monotone_pruning_bit_exact_all_six_regimes():
    actions, hurdles, seeds, worlds, panels = _synthetic_panels_all_regimes()
    verification = {"u1": [0, 1], "u2": [2, 3]}
    for expected_regime, panel in panels.items():
        full = classify_history_v2(
            panel, actions, hurdles, centre=0, verification=verification,
            seeds=seeds, tau_cond=0.2, expected_worlds=len(worlds), expected_seeds=len(seeds),
        )
        assert full["regime"] == expected_regime

        calls = []

        def evaluator(w, a, s):
            calls.append((w, a, s))
            return panel[w][a][s]

        pruned = certify_history_monotone_v2(
            worlds, actions, hurdles, centre=0, verification=verification,
            seeds=seeds, evaluator=evaluator, tau_cond=0.2,
            expected_worlds=len(worlds), expected_seeds=len(seeds),
        )
        shared_keys = set(full) - {"regime_by_order", "seed_boundary", "seed_agreement_rate"}
        assert shared_keys <= set(pruned)
        for field in sorted(shared_keys):
            assert pruned[field] == full[field], f"Mismatch on {expected_regime}.{field}"

        ledger = pruned["pruning_ledger"]
        assert ledger["executed_branches"] == len(calls)
        assert ledger["executed_branches"] + ledger["pruned_branches"] == len(worlds) * len(actions) * len(seeds)
        if expected_regime == "IV-a":
            assert ledger["pruning_savings_fraction"] == pytest.approx((len(seeds) - 1) / len(seeds))
            assert ledger["early_terminated_orders"] == len(seeds) - 1
        if expected_regime == "IV-b":
            # Safe-but-ineffective (w=0, u1) MUST NOT be pruned across all 5 orders!
            u1_w0_calls = [s for w, a, s in calls if w == 0 and a == "u1"]
            assert u1_w0_calls == list(seeds)

        # batch_runner path matches evaluator path identically
        def batch_runner(keys):
            return {k: panel[k[0]][k[1]][k[2]] for k in keys}

        batched = certify_history_monotone_v2(
            worlds, actions, hurdles, centre=0, verification=verification,
            seeds=seeds, batch_runner=batch_runner, tau_cond=0.2,
            expected_worlds=len(worlds), expected_seeds=len(seeds),
        )
        assert batched == pruned


def test_monotone_pruning_rejects_illegal_safe_skip_and_missing_order0():
    worlds = (0,)
    actions = ("u0", "u1")
    seeds = (1, 2, 3)
    # Skipping order 2 after a SAFE order 0 must raise ValueError
    bad_safe = {
        (0, "u0"): {1: {"margin": -0.2, "J": 100.0, "effective": False}},
        (0, "u1"): {1: {"margin": 0.3, "J": 90.0, "effective": True}},
    }
    with pytest.raises(ValueError, match="Illegal pruning of safe cell"):
        aggregate_pruned_panel(worlds, actions, seeds, bad_safe)

    # Missing initial order 0 must raise ValueError
    missing_o0 = {
        (0, "u0"): {2: {"margin": 0.2, "J": 100.0, "effective": False}},
        (0, "u1"): {1: {"margin": 0.3, "J": 90.0, "effective": True}},
    }
    with pytest.raises(ValueError, match="Missing mandatory initial"):
        aggregate_pruned_panel(worlds, actions, seeds, missing_o0)

    # Pending cells skips already-unsafe cell
    observed = {
        (0, "u0"): {1: {"margin": 0.1, "J": 100.0, "effective": False}},
        (0, "u1"): {1: {"margin": -0.2, "J": 90.0, "effective": True}},
    }
    assert pending_cells_for_order(worlds, actions, observed, seed=2) == [(0, "u1", 2)]


# ---------------------------------------------------------------------------
# 2. Variance-Matched Low-Rank Ablation & Ours-v3 3-Way Unresolved Status
# ---------------------------------------------------------------------------


def test_signed_kernel_variance_matched_ablation_is_psd_and_diagonal_exact():
    rng = np.random.default_rng(42)
    n = 18
    x = rng.uniform(0.0, 1.0, size=(n, 5))
    phi = rng.normal(size=(n, 4))
    arms = np.array([i % 6 for i in range(n)], dtype=int)

    k_full = signed_kernel(x, phi, arms, enable_signed_low_rank=True)
    k_matched = signed_kernel(x, phi, arms, enable_signed_low_rank=False, match_diagonal=True)
    k_legacy = signed_kernel(x, phi, arms, enable_signed_low_rank=False, match_diagonal=False)

    # Diagonal of variance-matched ablation equals full v3 to machine precision
    assert np.allclose(np.diag(k_matched), np.diag(k_full), atol=1e-12)
    # Legacy un-matched has strictly smaller diagonal whenever ||phi|| > 0
    assert np.all(np.diag(k_legacy) < np.diag(k_full))
    # Strictly positive semidefinite
    assert float(np.min(np.linalg.eigvalsh(k_matched))) >= -1e-11
    # Cross-arm entries remove all signed-dot contribution (match legacy cross-arm entries)
    cross_mask = arms[:, None] != arms[None, :]
    assert np.allclose(k_matched[cross_mask], k_legacy[cross_mask], atol=1e-12)


class _DummyV3Adapter:
    scene_id = "dummy_v3"
    actions = ("u0", "u1", "u2")
    hurdles = {"u0": 0.0, "u1": 5.0, "u2": 5.0}
    feature_names = ("x", "y")
    feature_bounds = {"x": (0.0, 100.0), "y": (0.0, 100.0)}
    verifiable_features = ("x",)

    def __init__(self, *, infeasible_all=False, residual_shift=0.0):
        self.infeasible_all = infeasible_all
        self.residual_shift = residual_shift

    def predict_macro(self, task, world, action):
        x = world.features["x"]
        if self.infeasible_all:
            return BranchOutcome(
                margin=0.5, J=100.0, effective=(action != "u0"),
                conservation_margin_lower_bound=0.5,
            )
        if action == "u0":
            return BranchOutcome(margin=(x - 30.0) / 50.0, J=120.0, effective=False)
        if action == "u1":
            return BranchOutcome(margin=(x - 95.0) / 50.0, J=80.0, effective=True)
        return BranchOutcome(margin=(x - 50.0) / 50.0, J=95.0, effective=True)

    def build_verification_rule(self, task, action, eligible_world_ids):
        return {"action": action, "covered_world_ids": tuple(eligible_world_ids)}


def _dummy_v3_task(budget: int = 18) -> BenchmarkTask:
    bounds = {"x": (0.0, 100.0), "y": (0.0, 100.0)}
    worlds = tuple(
        WorldState(i, {"x": 20.0 + 15.0 * i, "y": 50.0}, (20.0 + 15.0 * i, 50.0), abs(i - 2) * 0.5)
        for i in range(6)
    )
    return BenchmarkTask(
        scene_id="dummy_v3",
        history_id="dummy-h1",
        actions=("u0", "u1", "u2"),
        hurdles={"u0": 0.0, "u1": 5.0, "u2": 5.0},
        epsilon_loss=1.0,
        tau_cond=0.2,
        observation=ObservationPacket(180.0, (), ("x", "y"), bounds),
        pool=worlds,
        search_seeds=(11, 22, 33),
        certification_seeds=(44, 55),
        budget=budget,
    )


def test_physres_v3_three_way_resolution_statuses():
    def run_v3(method, task, adapter, backend):
        return method(task, adapter, PricedQueryLedger(task, backend))

    # 1. Resolved
    task = _dummy_v3_task(budget=24)
    adapter = _DummyV3Adapter()
    dec_res = run_v3(
        PhysResActiveV3(), task, adapter,
        lambda h, w, a, s: adapter.predict_macro(task, task.pool[w], a),
    )
    assert dec_res.diagnostics["resolution_status"] == "resolved"
    assert dec_res.diagnostics["unresolved_cause"] is None
    assert dec_res.diagnostics["resolution_status"] in RESOLUTION_STATUSES

    # 2. Physically infeasible (all actions proven unsafe by conservation lower bound)
    infeas_adapter = _DummyV3Adapter(infeasible_all=True)
    dec_inf = run_v3(
        PhysResActiveV3(), task, infeas_adapter,
        lambda h, w, a, s: infeas_adapter.predict_macro(task, task.pool[w], a),
    )
    assert dec_inf.regime_estimate == "IV-a"
    assert dec_inf.diagnostics["resolution_status"] == "physically_infeasible"
    assert dec_inf.diagnostics["unresolved_cause"] == "physically_infeasible"

    # 3. Model incompatible (tiny RKHS radius + massive discontinuous native residuals)
    def wild_oracle(h, w, a, s):
        sign = 1.0 if (w % 2 == 0) else -1.0
        return BranchOutcome(margin=sign * 20.0, J=100.0, effective=(a != "u0"))

    dec_incomp = run_v3(
        PhysResActiveV3(radius=0.05), task, adapter, wild_oracle
    )
    assert dec_incomp.diagnostics["model_incompatible"] is True
    assert dec_incomp.diagnostics["resolution_status"] == "model_incompatible"
    assert dec_incomp.diagnostics["unresolved_cause"] == "model_incompatible"

    # 4. Budget exhausted (model compatible, feasible actions remain, budget=3 too small to certify)
    tiny_task = _dummy_v3_task(budget=3)
    dec_bex = run_v3(
        PhysResActiveV3(radius=4.0), tiny_task, adapter,
        lambda h, w, a, s: adapter.predict_macro(tiny_task, tiny_task.pool[w], a),
    )
    assert dec_bex.diagnostics["model_incompatible"] is False
    assert dec_bex.diagnostics["resolution_status"] == "budget_exhausted"
    assert dec_bex.diagnostics["unresolved_cause"] == "budget_exhausted"

    # Provenance logs match_low_rank_diagonal
    macro = {w.world_id: {a: adapter.predict_macro(tiny_task, w, a) for a in tiny_task.actions} for w in tiny_task.pool}
    uset = RkhsSocpUncertaintySet(
        tiny_task, macro, enable_signed_low_rank=False, match_low_rank_diagonal=True
    )
    assert uset.assumption_provenance["match_low_rank_diagonal"] is True


# ---------------------------------------------------------------------------
# 3. Section 5.5 Delayed Field Verification & VoI Evaluator
# ---------------------------------------------------------------------------


def test_delayed_verification_wait_exceedances_noise_and_evidence_modes():
    task = _dummy_v3_task(budget=12)
    # w=0,1,2 inside rect x in [15, 55]; w=3,4,5 outside rect (u1 unsafe on w=4,5)
    # w=0 has early exceedance under u0 at t=195s (issue_s=180 -> wait_s>=15s triggers wait violation)
    def make_order(delay_penalty=0.0):
        order = {}
        for w in task.pool:
            wid = w.world_id
            u0_unsafe = wid in (0, 1, 2)
            u1_unsafe = wid in (4, 5)
            fac_u0 = (
                ({
                    "facility": "main",
                    "metric": "density",
                    "exceedance": True,
                    "first_exceed_s": 195.0 if wid == 0 else 250.0,
                    "phase": "during_control",
                },)
                if u0_unsafe else ()
            )
            order[wid] = {
                "u0": BranchOutcome(
                    margin=0.4 if u0_unsafe else -0.3,
                    J=120.0,
                    effective=False,
                    facility_summaries=fac_u0,
                ),
                "u1": BranchOutcome(
                    margin=0.5 if u1_unsafe else -0.4,
                    J=80.0 + delay_penalty,
                    effective=True,
                ),
                "u2": BranchOutcome(margin=0.6, J=130.0, effective=True),
            }
        return order

    o_t0 = [make_order(0.0), make_order(0.0)]
    o_t20_native = [make_order(12.0), make_order(12.0)]

    assert wait_period_exceeded(o_t0[0][0]["u0"], issue_s=180.0, wait_s=10.0) is False
    assert wait_period_exceeded(o_t0[0][0]["u0"], issue_s=180.0, wait_s=20.0) is True

    policy = ObservablePolicy(action="u1", rect={"x": (15.0, 55.0)})
    cfg = DelayedVerificationConfig(
        wait_delays_s=(0, 10, 20, 40),
        observation_modes=("clean", "correlated_15pct_noise", "late", "missing"),
        noise_replicates=10,
        issue_s=180.0,
        control_duration_s=360.0,
    )
    obs = ObservationModel(verifiable_features=("x",))
    report = evaluate_delayed_verification(
        task, o_t0, policy, config=cfg, delayed_outcomes={20: o_t20_native}, obs_model=obs
    )

    sq = report["strategies"]["status_quo"]
    direct = report["strategies"]["direct_execute"]
    by_wait = report["strategies"]["verify_then_execute_by_wait"]

    assert sq["svr"] == pytest.approx(0.5)
    assert direct["aiar"] == pytest.approx(2 / 6)

    # At wait_s=0 clean: perfect trigger on w=0,1,2 -> SVR=0, AIAR=0, VoI positive!
    w0_clean = by_wait["0s"]["by_observation_mode"]["clean"]
    assert w0_clean["evidence_mode"] == "native_delayed_deployment"
    assert w0_clean["svr"] == 0.0
    assert w0_clean["aiar"] == 0.0
    assert w0_clean["voi_svr_reduction_vs_u0"] == pytest.approx(0.5)
    assert w0_clean["voi_aiar_reduction_vs_direct"] == pytest.approx(2 / 6)

    # At wait_s=10 (no native delayed): transparently tagged archive_t0_plus_wait_prefix_audit, cost blended
    w10_clean = by_wait["10s"]["by_observation_mode"]["clean"]
    assert w10_clean["evidence_mode"] == "archive_t0_plus_wait_prefix_audit"
    assert w10_clean["mean_net_saving"] < w0_clean["mean_net_saving"]
    assert w10_clean["wait_period_violation_rate"] == 0.0

    # At wait_s=20 (native delayed supplied): tagged native_delayed_deployment AND w=0 wait-period violated!
    w20_clean = by_wait["20s"]["by_observation_mode"]["clean"]
    assert w20_clean["evidence_mode"] == "native_delayed_deployment"
    assert w20_clean["wait_period_violation_rate"] == pytest.approx(1 / 6)
    assert w20_clean["svr"] == pytest.approx(1 / 6)

    # Late & missing force safe fallback to u0
    for mode in ("late", "missing"):
        m = by_wait["20s"]["by_observation_mode"][mode]
        assert m["trigger_rate"] == 0.0
        assert m["fallback_rate"] == 1.0
        assert m["aiar"] == 0.0
        assert m["svr"] == pytest.approx(sq["svr"])


# ---------------------------------------------------------------------------
# 4. VDI 48x1 Opt-In Support & 1-Hour Soak Test Config
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("mod", [urban_wine, fuzimiao_wine])
def test_wine_opt_in_48_slots_keeps_default_24_and_rejects_49(mod, monkeypatch):
    monkeypatch.setattr(mod, "os", SimpleNamespace(sched_getaffinity=lambda pid: set(range(64))))
    monkeypatch.setattr(mod, "exclusive", lambda path: nullcontext())
    monkeypatch.setattr(mod, "_live", lambda: [])

    # Default slot_limit=24 still rejects 25 workers
    with pytest.raises(ValueError):
        mod.run_pool(25, lambda _: None, [])

    # Explicit slot_limit=48 pins cores 16..63 and sets _worker.slot_limit=48
    seen = []
    barrier = Barrier(48, timeout=10)

    def observe(_):
        seen.append((mod._worker.cpu, mod._worker.slot_limit))
        barrier.wait()

    mod.run_pool(48, observe, range(48), slot_limit=48)
    assert sorted(c for c, _ in seen) == list(range(16, 64))
    assert {lim for _, lim in seen} == {48}

    # Ceiling 48 rejects 49
    with pytest.raises(ValueError):
        mod.run_pool(49, lambda _: None, [], slot_limit=49)


def test_wine_48_slot_limit_accepted_by_prefix_and_bank_verifiers(tmp_path, monkeypatch):
    job = {"simulation_threads": 1, "roster": [], "model": "m", "geometry": "g", "folder": "f", "source_dir": "s"}
    write(tmp_path / "gate1_job.json", job)
    receipt = dict(
        success=True, sqlite_quick_check="ok", max_mass_residual=0, pending_at_initial_frame=0,
        exit_errors=0, desired_arrivals=0, simulation_threads=1, public_observation_rows=1,
    )
    monkeypatch.setattr(prefix.urban_gate1, "verify_trial", lambda folder: receipt)
    monkeypatch.setattr(prefix, "public_packet", lambda *a: [("cam", 0)])
    (tmp_path / "UrbanODLog.txt").write_text("[VERBOSE] Threading disabled.\n")

    # 47 other consoles allowed when host_slot_limit=48
    write(tmp_path / "gate1_process.json", dict(threads=1, exit_code=0, host_slot_limit=48,
                                                 other_console_pids_at_start=list(range(47))))
    assert prefix.verify_prefix(tmp_path, job, 0, {"cam"}) == receipt

    # 48 other consoles rejected even with host_slot_limit=48
    write(tmp_path / "gate1_process.json", dict(threads=1, exit_code=0, host_slot_limit=48,
                                                 other_console_pids_at_start=list(range(48))))
    with pytest.raises(ValueError):
        prefix.verify_prefix(tmp_path, job, 0, {"cam"})

    # Forged host_slot_limit=49 rejected
    write(tmp_path / "gate1_process.json", dict(threads=1, exit_code=0, host_slot_limit=49,
                                                 other_console_pids_at_start=[]))
    with pytest.raises(ValueError):
        prefix.verify_prefix(tmp_path, job, 0, {"cam"})

    assert nbank._wine_slot_limit({"host_slot_limit": 48}) == 48
    assert nbank._wine_slot_limit({}) == 24
    with pytest.raises(ValueError):
        nbank._wine_slot_limit({"host_slot_limit": 49})


def test_wine_soak48_protocol_plan_and_multiwave_compare(capsys):
    cli_main([
        "plan",
        "--preset", "itaewon_wine_throughput",
        "--config", str(ROOT / "config/experiments/protocols/itaewon_wine_soak48.json"),
    ])
    planned = json.loads(capsys.readouterr().out)
    trial = planned["trials"][0]
    assert trial == {
        "groups": 8, "workers": 48, "threads": 1, "pin_main": True, "repeats": 14, "retain_native": False
    }

    # Multi-wave compare_trial with repeats=2 and wave_stats
    base_keys = [f"g{i}" for i in range(6)]
    t2 = {"groups": 1, "workers": 6, "threads": 1, "pin_main": True, "repeats": 2, "retain_native": False}
    rows = []
    wave_stats = []
    for rep in range(2):
        wrows = []
        for idx, k in enumerate(base_keys):
            s = (rep * 10 + 1) * 10**9
            dur = (2 if rep == 0 else 2) * 10**9
            r = dict(
                key=f"r{rep}/{k}", started_unix_ns=s, finished_unix_ns=s + dur,
                threads=1, exit_code=0, exit_errors=0, max_mass_residual=0,
                seed=rep, roster_sha256="r", preissue_state_sha256="p",
                public_observation_sha256="o",
                affinity={"cpu": 58 + idx, "samples": 3, "last_mask": [58 + idx]},
            )
            wrows.append(r)
            rows.append(r)
        wave_stats.append({
            **wine_throughput.summary(wrows),
            "wave": rep,
            "wall_s": 2.1,
            "checked_per_hour": 6 * 3600 / 2.1,
            "memory": {"mem_available_mb": 40000.0 - rep * 100.0},
        })
    data = dict(trial=t2, records=rows, wave_stats=wave_stats, wall_s=12.0, **wine_throughput.summary(rows))
    rep_out = wine_throughput.compare_trial(data, t2, base_keys)
    assert rep_out["branches"] == 12
    assert rep_out["paired_prefix_groups"] == 2
    assert rep_out["soak_stability"]["waves"] == 2
    assert rep_out["soak_stability"]["tail_to_head_ratio"] == pytest.approx(1.0)
    assert rep_out["soak_stability"]["min_mem_available_mb"] == 39900.0


# ---------------------------------------------------------------------------
# 5. Itaewon 5.2 Phase Diagram & 5.4 West-Bypass OOD Special Presets
# ---------------------------------------------------------------------------


def test_itaewon_special_phase_2d_and_ood_presets_preflight(capsys):
    # Phase diagram 2D diagnose (zero native runs)
    cli_main(["diagnose", "--preset", "paper_b_itaewon_phase_2d_v2_1"])
    ph = json.loads(capsys.readouterr().out)
    assert ph["mode"] == "phase_diagram_2d"
    assert ph["grid_points"] == 13 * 15 == 195
    assert ph["planned_native_branches"] == 195 * 3 == 585
    assert ph["planned_people_mmdb_max_chars"] < 185
    assert ph["formal_benchmark_allowed"] is False
    assert ph["included_in_main_denominator"] is False
    assert ph["macro_preview"]["native_runs"] == 0
    assert ph["macro_preview"]["has_both_winners"] is True

    # Full 12-history West-Bypass OOD diagnose
    cli_main(["diagnose", "--preset", "paper_b_itaewon_ood_west_closure_v2_1"])
    ood = json.loads(capsys.readouterr().out)
    assert ood["mode"] == "ood_west_closure"
    assert ood["ood_histories"] == 12
    assert ood["history_ids"] == [f"itw21-o{i:02d}" for i in range(1, 13)]
    assert ood["closed_links"] == ["western_bypass"]
    assert ood["topology_audit"]["detour_uses_alternate"] is True
    assert 143.0 < ood["topology_audit"]["detour_delta_m"] < 145.0
    assert ood["planned_people_mmdb_max_chars"] < 185
    assert ood["ood_preflight_pass"] is True

    # 6-branch connectivity smoke preset
    cli_main(["plan", "--preset", "paper_b_itaewon_ood_smoke_v2_1"])
    smoke = json.loads(capsys.readouterr().out)
    assert smoke["planned_native_branches"] == 6
    assert smoke["smoke_centre_only"] is True
    assert smoke["planned_people_mmdb_max_chars"] < 185
