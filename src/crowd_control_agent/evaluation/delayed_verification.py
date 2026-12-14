"""Section 5.5 delayed field-verification & Value-of-Information (VoI) evaluator.

Compares direct execution, pure abstention (status quo / wait-only), and
conditional field-verified execution on the same deployment clock across:
- waiting delays ``wait_s`` in {0, 10, 20, 40} s (or custom nonnegative delays),
- observation modes: ``clean``, ``correlated_15pct_noise``, ``late``, ``missing``.

Accounts explicitly for:
1. Spatial exceedances already triggered under baseline ``u0`` during the
   waiting interval ``[issue_s, issue_s + wait_s]`` (via ``facility_summaries``
   ``first_exceed_s`` / ``phase``).
2. Exact native delayed-deployment outcomes when ``delayed_outcomes`` are
   supplied; otherwise transparently tags ``archive_t0_plus_wait_prefix_audit``
   and accrues waiting-window exposure cost rather than treating delay as free.
3. Fallback consequences when a reading is outside the trigger rectangle,
   arrives late past the deadline, or is missing due to sensor dropout.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from math import isfinite
from statistics import mean
from typing import Any

import numpy as np

from ..methods.assessment.paper_b_v2.contracts import BASELINE, BenchmarkTask, BranchOutcome
from ..methods.assessment.paper_b_v2.interfaces import ObservablePolicy, ObservationModel


DEFAULT_WAIT_DELAYS_S = (0, 10, 20, 40)
OBSERVATION_MODES = ("clean", "correlated_15pct_noise", "late", "missing")


@dataclass(frozen=True)
class DelayedVerificationConfig:
    wait_delays_s: tuple[float, ...] = DEFAULT_WAIT_DELAYS_S
    observation_modes: tuple[str, ...] = OBSERVATION_MODES
    relative_noise_std: float = 0.15
    sensor_correlation: float = 0.5
    noise_replicates: int = 20
    seed: int = 20261214
    issue_s: float = 0.0
    control_duration_s: float = 360.0

    def __post_init__(self):
        if not self.wait_delays_s or any(not isfinite(d) or d < 0 for d in self.wait_delays_s):
            raise ValueError("wait_delays_s must be nonempty nonnegative finite numbers")
        if not self.observation_modes or any(m not in OBSERVATION_MODES for m in self.observation_modes):
            raise ValueError(f"observation_modes must be subset of {OBSERVATION_MODES}")
        if not isfinite(self.relative_noise_std) or self.relative_noise_std < 0:
            raise ValueError("relative_noise_std must be nonnegative")
        if not isfinite(self.sensor_correlation) or not -1.0 <= self.sensor_correlation <= 1.0:
            raise ValueError("sensor_correlation must lie in [-1, 1]")
        if type(self.noise_replicates) is not int or self.noise_replicates < 1:
            raise ValueError("noise_replicates must be a positive integer")
        if not isfinite(self.issue_s) or self.issue_s < 0:
            raise ValueError("issue_s must be nonnegative")
        if not isfinite(self.control_duration_s) or self.control_duration_s <= 0:
            raise ValueError("control_duration_s must be positive")


def wait_period_exceeded(outcome: BranchOutcome, issue_s: float, wait_s: float) -> bool:
    """Return True if ``outcome`` recorded any exceedance on or before ``issue_s + wait_s``."""
    if wait_s <= 0:
        return False
    deadline = issue_s + wait_s
    for rec in outcome.facility_summaries or ():
        exc = rec.get("exceedance")
        violated = bool(exc) if isinstance(exc, bool) else (isinstance(exc, (int, float)) and exc > 0)
        if not violated:
            continue
        if rec.get("phase") == "pre_control":
            return True
        first = rec.get("first_exceed_s")
        if first is not None and isfinite(first) and float(first) <= deadline:
            return True
    return False


def _correlated_draws(n_features: int, n_reps: int, corr: float, rng: np.random.Generator) -> np.ndarray:
    """Draw ``(n_reps, n_features)`` standard normal noise with equicorrelation ``corr``."""
    if n_features == 1 or abs(corr) < 1e-12:
        return rng.standard_normal((n_reps, n_features))
    cov = np.full((n_features, n_features), corr, dtype=float)
    np.fill_diagonal(cov, 1.0)
    eigvals, eigvecs = np.linalg.eigh(cov)
    eigvals = np.clip(eigvals, 0.0, None)
    factor = eigvecs * np.sqrt(eigvals)
    return rng.standard_normal((n_reps, n_features)) @ factor.T


def _in_rect(readings: Mapping[str, float | None], rect: Mapping[str, tuple[float, float]]) -> bool:
    for key, (lo, hi) in rect.items():
        val = readings.get(key)
        if val is None or not isfinite(val) or not (lo <= val <= hi):
            return False
    return True


def _score_execution(
    base_outcome: BranchOutcome,
    exec_action: str,
    exec_outcome: BranchOutcome,
    *,
    wait_violated: bool,
    hurdle: float,
    epsilon_loss: float,
    wait_cost_blend: float,
) -> dict[str, Any]:
    active = exec_action != BASELINE
    space_violation = (not exec_outcome.safe) or wait_violated
    # When native delayed outcomes are unavailable and wait_s > 0, blend baseline
    # exposure during the waiting window with post-wait action cost.
    if active and wait_cost_blend > 0:
        effective_cost = wait_cost_blend * base_outcome.J + (1.0 - wait_cost_blend) * exec_outcome.J
    else:
        effective_cost = exec_outcome.J
    net_saving = base_outcome.J - effective_cost
    base_violated = not base_outcome.safe
    safety_rescue = active and base_violated and (not space_violation)
    service_degradation = (net_saving < -epsilon_loss) and (not safety_rescue)
    adverse = active and (space_violation or service_degradation)
    safe_effective_hit = (
        active
        and (not space_violation)
        and exec_outcome.effective
        and (base_violated or net_saving > hurdle)
    )
    return {
        "active": active,
        "space_violation": space_violation,
        "wait_period_violation": wait_violated,
        "post_action_violation": not exec_outcome.safe,
        "adverse": adverse,
        "safety_rescue": safety_rescue,
        "safe_effective_hit": safe_effective_hit,
        "effective_cost": float(effective_cost),
        "baseline_cost": float(base_outcome.J),
        "net_saving": float(net_saving),
    }


def _aggregate_rows(rows: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    n = len(rows)
    if not n:
        raise ValueError("Cannot summarize empty delayed-verification rows")
    sum_base = sum(r["baseline_cost"] for r in rows)
    sum_save = sum(r["net_saving"] for r in rows)
    triggered = [r for r in rows if r["active"]]
    u0_unsafe = [r for r in rows if r["base_violated"]]
    return {
        "evaluations": n,
        "trigger_rate": len(triggered) / n,
        "svr": mean(r["space_violation"] for r in rows),
        "aiar": mean(r["adverse"] for r in rows),
        "wait_period_violation_rate": mean(r["wait_period_violation"] for r in rows),
        "post_trigger_violation_rate": (
            mean(r["space_violation"] for r in triggered) if triggered else None
        ),
        "conditional_precision": (
            mean(not r["adverse"] for r in triggered) if triggered else None
        ),
        "safe_effective_hit_rate": mean(r["safe_effective_hit"] for r in rows),
        "rescue_recovery_rate": (
            mean(r["safety_rescue"] for r in u0_unsafe) if u0_unsafe else None
        ),
        "mean_net_saving": sum_save / n,
        "rdr_agg": (sum_save / sum_base) if sum_base > 0 else None,
    }


def evaluate_delayed_verification(
    task: BenchmarkTask,
    outcomes_by_order: Sequence[Mapping[Any, Mapping[str, BranchOutcome]]],
    policy: ObservablePolicy,
    *,
    config: DelayedVerificationConfig | None = None,
    delayed_outcomes: Mapping[float, Sequence[Mapping[Any, Mapping[str, BranchOutcome]]]] | None = None,
    obs_model: ObservationModel | None = None,
) -> dict[str, Any]:
    """Evaluate direct, status-quo, wait-only, and verified delayed deployment.

    Parameters
    ----------
    task:
        BenchmarkTask providing world pool, features, hurdles, and epsilon_loss.
    outcomes_by_order:
        Sequence of ``world_id -> action -> BranchOutcome`` for evaluation orders
        deployed at ``issue_s`` (``wait_s == 0``).
    policy:
        Conditional ``ObservablePolicy(action, rect)`` with 1 or 2 verifiable
        sensors.
    config:
        Delays, observation impairment modes, noise correlation, and clock info.
    delayed_outcomes:
        Optional mapping ``wait_s -> outcomes_by_order`` containing exact native
        simulations deployed at ``issue_s + wait_s``. When omitted for ``wait_s > 0``,
        falls back transparently to ``outcomes_by_order`` plus ``u0`` waiting-prefix
        violation & exposure-cost auditing.
    obs_model:
        Optional ``ObservationModel`` used to report nominal guaranteed/possible
        trigger sets alongside stochastic reading outcomes.
    """
    cfg = config or DelayedVerificationConfig()
    if policy.action == BASELINE or policy.rect is None:
        raise ValueError("Delayed field verification requires a conditional intervention policy")
    if not outcomes_by_order:
        raise ValueError("Require at least one evaluation order")

    action = policy.action
    rect = dict(policy.rect)
    sensors = tuple(rect.keys())
    hurdle = float(task.hurdles[action])
    eps_loss = float(task.epsilon_loss)
    worlds = tuple(task.pool)

    # Same-clock reference strategies (independent of wait_s / observation noise)
    u0_rows = []
    direct_rows = []
    for order_out in outcomes_by_order:
        for w in worlds:
            base_out = order_out[w.world_id][BASELINE]
            act_out = order_out[w.world_id][action]
            u0_row = _score_execution(
                base_out, BASELINE, base_out, wait_violated=False,
                hurdle=0.0, epsilon_loss=eps_loss, wait_cost_blend=0.0,
            )
            u0_row["base_violated"] = not base_out.safe
            u0_rows.append(u0_row)

            dir_row = _score_execution(
                base_out, action, act_out, wait_violated=False,
                hurdle=hurdle, epsilon_loss=eps_loss, wait_cost_blend=0.0,
            )
            dir_row["base_violated"] = not base_out.safe
            direct_rows.append(dir_row)

    status_quo_summary = _aggregate_rows(u0_rows)
    direct_summary = _aggregate_rows(direct_rows)

    matrix: dict[str, dict[str, Any]] = {}
    for wait_s in cfg.wait_delays_s:
        wait_key = f"{wait_s:g}s"
        has_native_delayed = (
            wait_s == 0
            or (delayed_outcomes is not None and wait_s in delayed_outcomes)
        )
        active_outcomes = (
            outcomes_by_order if wait_s == 0
            else delayed_outcomes[wait_s] if has_native_delayed
            else outcomes_by_order
        )
        if len(active_outcomes) != len(outcomes_by_order):
            raise ValueError(f"Mismatched order count for delayed_outcomes[{wait_s}]")
        evidence_mode = (
            "native_delayed_deployment" if has_native_delayed
            else "archive_t0_plus_wait_prefix_audit"
        )
        cost_blend = 0.0 if has_native_delayed else min(1.0, float(wait_s) / cfg.control_duration_s)

        by_mode: dict[str, Any] = {}
        for mode in cfg.observation_modes:
            rng = np.random.default_rng(
                (cfg.seed + int(round(wait_s * 100)) * 31 + OBSERVATION_MODES.index(mode) * 997) % (2**32)
            )
            n_reps = cfg.noise_replicates if mode == "correlated_15pct_noise" else 1
            rows = []
            for order_idx, (base_order, act_order) in enumerate(zip(outcomes_by_order, active_outcomes)):
                for w in worlds:
                    base_out = base_order[w.world_id][BASELINE]
                    act_out = act_order[w.world_id][action]
                    w_viol = wait_period_exceeded(base_out, cfg.issue_s, wait_s)
                    true_vals = [float(w.features[s]) for s in sensors]
                    if mode == "correlated_15pct_noise":
                        draws = _correlated_draws(len(sensors), n_reps, cfg.sensor_correlation, rng)
                    else:
                        draws = None
                    for rep in range(n_reps):
                        if mode == "clean":
                            readings = {s: v for s, v in zip(sensors, true_vals)}
                            triggered = _in_rect(readings, rect)
                        elif mode == "correlated_15pct_noise":
                            readings = {
                                s: v * (1.0 + cfg.relative_noise_std * float(draws[rep, j]))
                                for j, (s, v) in enumerate(zip(sensors, true_vals))
                            }
                            triggered = _in_rect(readings, rect)
                        elif mode in ("late", "missing"):
                            # Late arrival past deadline or missing sensor forces safe fallback to u0.
                            triggered = False
                        else:
                            raise AssertionError(f"Unhandled mode {mode}")
                        chosen = action if triggered else BASELINE
                        chosen_out = act_out if triggered else base_out
                        scored = _score_execution(
                            base_out,
                            chosen,
                            chosen_out,
                            wait_violated=w_viol,
                            hurdle=hurdle if triggered else 0.0,
                            epsilon_loss=eps_loss,
                            wait_cost_blend=cost_blend if triggered else 0.0,
                        )
                        scored["base_violated"] = not base_out.safe
                        scored["world_id"] = w.world_id
                        scored["order_idx"] = order_idx
                        rows.append(scored)

            summary = _aggregate_rows(rows)
            summary.update({
                "wait_s": float(wait_s),
                "observation_mode": mode,
                "evidence_mode": evidence_mode,
                "voi_svr_reduction_vs_u0": status_quo_summary["svr"] - summary["svr"],
                "voi_aiar_reduction_vs_direct": direct_summary["aiar"] - summary["aiar"],
                "voi_net_saving_vs_u0": summary["mean_net_saving"],
                "voi_net_saving_vs_direct": summary["mean_net_saving"] - direct_summary["mean_net_saving"],
                "fallback_rate": 1.0 - summary["trigger_rate"],
            })
            by_mode[mode] = summary

        # Pure waiting without executing intervention has identical outcomes to status_quo,
        # while exposing how many evaluations already violated within [issue_s, issue_s + wait_s].
        wait_prefix_hits = [
            wait_period_exceeded(order_out[w.world_id][BASELINE], cfg.issue_s, wait_s)
            for order_out in outcomes_by_order
            for w in worlds
        ]
        matrix[wait_key] = {
            "wait_s": float(wait_s),
            "evidence_mode": evidence_mode,
            "u0_wait_prefix_violation_rate": mean(wait_prefix_hits),
            "by_observation_mode": by_mode,
        }

    nominal_triggers = None
    if obs_model is not None:
        g, p = policy.trigger_sets(worlds, obs_model)
        nominal_triggers = {
            "guaranteed_count": len(g),
            "possible_count": len(p),
            "guaranteed_fraction": len(g) / len(worlds),
            "possible_fraction": len(p) / len(worlds),
        }

    return {
        "history_id": task.history_id,
        "scene_id": task.scene_id,
        "action": action,
        "rect": {k: list(v) for k, v in rect.items()},
        "issue_s": cfg.issue_s,
        "orders": len(outcomes_by_order),
        "worlds": len(worlds),
        "nominal_triggers": nominal_triggers,
        "strategies": {
            "status_quo": status_quo_summary,
            "direct_execute": direct_summary,
            "verify_then_execute_by_wait": matrix,
        },
    }
