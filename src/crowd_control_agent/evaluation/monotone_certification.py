"""Exact monotone safety-pruned multi-order regime certification.

For ``classify_history_v2`` / ``classify_panel_v2`` aggregation:
- Spatial safety across M independent certification orders is logical AND
  (``max_s margin(w, a, s) <= 0``).
- Once ANY certification order observes ``margin(w, a, s) > 0`` (including for
  the baseline ``u0``), cell ``(w, a)`` is permanently unsafe in the pooled
  multi-order panel:
    * For non-baseline actions ``a != u0``: ``a`` cannot enter ``safe[w]``,
      ``eligible[w]``, ``universal``, ``reversals``, ``best[w]``, ``regret``,
      or ``average``.
    * For baseline ``u0``: ``u0 not in safe[w]`` is permanently locked, and
      ``arms[u0]["J"]`` is short-circuited in eligibility and excluded from
      ``safe[w]`` in ``best[w]``.
- Therefore skipping subsequent certification orders on any ``(w, a)`` that has
  already violated spatial safety is 100% mathematically lossless for the pooled
  regime, coverage profile, MAP trap, scarcity tier, field-verification audit,
  reversals, minimax-regret winner, and equal-weight-mean winner.

Note:
- Actions that remain spatially safe (``margin <= 0``) MUST continue across all
  M certification orders even if ``effective == False``, because their pooled
  ``safe[w]`` membership and mean cost ``J`` can still affect ``p_all_unsafe``,
  ``safe_rates``, ``scarcity_tier``, and ``best[w]`` in Regime III.
- Per-order standalone classifications (``regime_by_order``) are NOT fabricated
  for pruned orders; order 0 is always fully evaluated and reported alongside
  the exact pruning ledger.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from statistics import mean
from typing import Any

from .urban_oracle_v2 import _validate_menu, _validate_row, classify_panel_v2


def _normalize_row(row: Mapping[str, Any] | Any) -> dict[str, Any]:
    if isinstance(row, Mapping):
        out = {
            "margin": float(row["margin"]),
            "J": float(row["J"]),
            "effective": bool(row["effective"]),
        }
    else:
        out = {
            "margin": float(row.margin),
            "J": float(row.J),
            "effective": bool(row.effective),
        }
    _validate_row(out)
    return out


def pending_cells_for_order(
    worlds: Sequence[Any],
    actions: Sequence[str],
    observed: Mapping[tuple[Any, str], Mapping[Any, Mapping[str, Any]]],
    seed: Any,
) -> list[tuple[Any, str, Any]]:
    """Return ``(world, action, seed)`` keys that still need evaluation on ``seed``.

    A cell ``(w, a)`` is skipped for ``seed`` iff at least one earlier order has
    already recorded ``margin > 0`` (exact monotone safety pruning).
    """
    pending: list[tuple[Any, str, Any]] = []
    for w in worlds:
        for a in actions:
            prior = observed.get((w, a), {})
            if seed in prior:
                continue
            if any(row["margin"] > 0 for row in prior.values()):
                continue
            pending.append((w, a, seed))
    return pending


def aggregate_pruned_panel(
    worlds: Sequence[Any],
    actions: Sequence[str],
    seeds: Sequence[Any],
    observed: Mapping[tuple[Any, str], Mapping[Any, Mapping[str, Any]]],
) -> tuple[dict[Any, dict[str, dict[str, Any]]], dict[str, Any]]:
    """Aggregate a monotone-pruned multi-order panel into ``classify_panel_v2`` form.

    Validates the lossless pruning invariant: every ``(w, a)`` either has all M
    certification orders observed, OR was pruned strictly after observing
    ``margin > 0`` on at least one earlier order (and always includes ``seeds[0]``).
    """
    seeds = tuple(seeds)
    if not seeds or len(set(seeds)) != len(seeds):
        raise ValueError("Require nonempty unique certification seeds")
    n_worlds = len(worlds)
    n_actions = len(actions)
    n_orders = len(seeds)
    full_cells = n_worlds * n_actions * n_orders

    aggregate: dict[Any, dict[str, dict[str, Any]]] = {}
    executed_by_order = {str(s): 0 for s in seeds}
    pruned_by_order = {str(s): 0 for s in seeds}
    pruned_cells = 0
    executed_cells = 0
    safe_surviving_cells = 0

    for w in worlds:
        aggregate[w] = {}
        for a in actions:
            replicates = observed.get((w, a), {})
            if seeds[0] not in replicates:
                raise ValueError(f"Missing mandatory initial certification order for ({w}, {a})")
            rows_in_order = []
            violated_so_far = False
            for idx, s in enumerate(seeds):
                if s in replicates:
                    row = _normalize_row(replicates[s])
                    rows_in_order.append(row)
                    executed_by_order[str(s)] += 1
                    executed_cells += 1
                    if row["margin"] > 0:
                        violated_so_far = True
                else:
                    if not violated_so_far:
                        raise ValueError(
                            f"Illegal pruning of safe cell ({w}, {a}) at order index {idx} (seed {s})"
                        )
                    pruned_by_order[str(s)] += 1
                    pruned_cells += 1
            max_margin = max(r["margin"] for r in rows_in_order)
            if max_margin <= 0:
                if len(rows_in_order) != n_orders:
                    raise ValueError(f"Safe cell ({w}, {a}) must have all {n_orders} orders")
                safe_surviving_cells += 1
            aggregate[w][a] = {
                "margin": max_margin,
                "J": mean(r["J"] for r in rows_in_order),
                "effective": all(r["effective"] for r in rows_in_order),
            }

    if executed_cells + pruned_cells != full_cells:
        raise AssertionError("Pruning ledger mismatch")

    ledger = {
        "worlds": n_worlds,
        "actions": n_actions,
        "certification_orders": n_orders,
        "full_panel_branches": full_cells,
        "executed_branches": executed_cells,
        "pruned_branches": pruned_cells,
        "pruning_savings_fraction": pruned_cells / full_cells if full_cells else 0.0,
        "safe_surviving_world_action_pairs": safe_surviving_cells,
        "executed_by_order": executed_by_order,
        "pruned_by_order": pruned_by_order,
        "early_terminated_orders": sum(1 for s in seeds[1:] if executed_by_order[str(s)] == 0),
    }
    return aggregate, ledger


def certify_history_monotone_v2(
    worlds: Sequence[Any],
    actions: Sequence[str],
    hurdles: Mapping[str, float],
    centre: Any,
    verification: Mapping[str, Sequence[Any]],
    seeds: Sequence[Any],
    evaluator: Callable[[Any, str, Any], Mapping[str, Any] | Any] | None = None,
    *,
    batch_runner: Callable[[Sequence[tuple[Any, str, Any]]], Mapping[tuple[Any, str, Any], Mapping[str, Any] | Any]] | None = None,
    tau_cond: float = 0.20,
    expected_worlds: int | None = None,
    expected_seeds: int | None = None,
) -> dict[str, Any]:
    """Run exact monotone safety-pruned certification over ``seeds`` and classify.

    Supply either ``batch_runner(keys) -> {(w, a, seed): row}`` (recommended for
    parallel VDI waves) or single-cell ``evaluator(w, a, seed) -> row``.
    """
    actions = _validate_menu(actions, hurdles)
    worlds = tuple(worlds)
    seeds = tuple(seeds)
    if not worlds or len(set(worlds)) != len(worlds) or centre not in worlds:
        raise ValueError("Require nonempty unique worlds containing centre")
    if not seeds or len(set(seeds)) != len(seeds) or len({str(s) for s in seeds}) != len(seeds):
        raise ValueError("Require nonempty unique certification seeds")
    if expected_worlds is not None and len(worlds) != expected_worlds:
        raise ValueError(f"Unexpected world count: {len(worlds)}, expected {expected_worlds}")
    if expected_seeds is not None and len(seeds) != expected_seeds:
        raise ValueError(f"Unexpected seed count: {len(seeds)}, expected {expected_seeds}")
    if (evaluator is None) == (batch_runner is None):
        raise ValueError("Specify exactly one of evaluator or batch_runner")

    observed: dict[tuple[Any, str], dict[Any, dict[str, Any]]] = {
        (w, a): {} for w in worlds for a in actions
    }
    for seed in seeds:
        keys = pending_cells_for_order(worlds, actions, observed, seed)
        if not keys:
            continue
        if batch_runner is not None:
            batch = batch_runner(keys)
            if set(batch) != set(keys):
                raise ValueError("batch_runner returned unexpected key set")
            for w, a, s in keys:
                observed[(w, a)][s] = _normalize_row(batch[(w, a, s)])
        else:
            for w, a, s in keys:
                observed[(w, a)][s] = _normalize_row(evaluator(w, a, s))

    aggregate, ledger = aggregate_pruned_panel(worlds, actions, seeds, observed)
    result = classify_panel_v2(
        aggregate, actions, hurdles, centre, verification, tau_cond, expected_worlds=expected_worlds
    )
    order0_panel = {w: {a: observed[(w, a)][seeds[0]] for a in actions} for w in worlds}
    order0_regime = classify_panel_v2(
        order0_panel, actions, hurdles, centre, verification, tau_cond, expected_worlds=expected_worlds
    )["regime"]
    return {
        **result,
        "certification_mode": "exact_monotone_safety_pruned",
        "exact_pooled_equivalence": True,
        "order0_regime": order0_regime,
        "order0_matches_pooled": order0_regime == result["regime"],
        "pruning_ledger": ledger,
    }
