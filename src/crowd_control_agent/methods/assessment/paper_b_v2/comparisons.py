"""B2 macro MPC, B3 MAP-CRN, and B4 CVaR-SAA."""

from dataclasses import dataclass
from math import fsum
from statistics import mean

from ....evaluation.open_scene_metrics_v3 import Rule
from .contracts import BASELINE, eligible_intervention, finite, map_centre
from .decision import decision, panel_decision
from .interfaces import REASONS
from .sampling import buy_block, maximin_latin_hypercube_worlds


def b2_macro_rmpc(task, adapter, ledger=None):
    panel = {w.world_id: {a: adapter.predict_macro(task, w, a) for a in task.actions}
             for w in task.pool}
    return panel_decision("b2_macro_rmpc", task, adapter, panel, export_thresholds=True,
                          diagnostics={"macro_evaluations": len(panel) * len(task.actions)})


def empirical_cvar(values, alpha=.85):
    """Exact empirical upper-tail CVaR, with fractional mass at the boundary."""
    x = sorted(values, reverse=True)
    if not x or not finite(alpha) or not 0 <= alpha < 1 or any(not finite(v) for v in x):
        raise ValueError("Invalid CVaR sample or level")
    mass = (1 - alpha) * len(x)
    return fsum(v * min(1.0, mass - i) for i, v in enumerate(x) if i < mass) / mass


def _paired_decision(method, task, ledger, sample, risk, *, diagnostics):
    # Matched deltas, even when B3 spends an incomplete final replication.
    risk_by_action, deltas, eligible = {}, {}, []
    counts = dict.fromkeys(REASONS, 0)
    for a in task.actions:
        rows = [(row, sample[w, BASELINE, seed]) for (w, arm, seed), row in sample.items() if arm == a]
        if not rows:
            continue
        risk_by_action[a] = risk(r.margin for r, _ in rows)
        deltas[a] = mean(r.J - base.J for r, base in rows)
        if eligible_intervention(
            a, chosen_safe=risk_by_action[a] <= 0, effective=all(r.effective for r, _ in rows),
            baseline_violated=risk(base.margin for _, base in rows) > 0,
            saving=-deltas[a], hurdle=task.hurdles[a],
        ):
            eligible.append(a)
        elif a != BASELINE:
            # B3/B4 have one aggregate decision gate per measured arm.
            reason = ("margin" if risk_by_action[a] > 0 else
                      "effectiveness" if any(not r.effective for r, _ in rows) else "hurdle")
            counts[reason] += 1
    complete = set(risk_by_action) == set(task.actions)
    action = min(eligible, key=deltas.get, default=BASELINE) if complete else BASELINE
    alert = complete and all(v > 0 for v in risk_by_action.values())
    return decision(method, ledger=ledger, action=action, alert=alert, regime="IV-a" if alert else None,
                    diagnostics={**diagnostics, "rejection_counts": counts, "risk_by_action": risk_by_action,
                                 "paired_mean_delta": deltas, "eligible": eligible,
                                 "complete_menu_measured": complete})


def _map_sample(task, ledger):
    world = map_centre(task.pool).world_id
    n = min(ledger.remaining, len(task.actions) * len(task.search_seeds))
    # Use the whole budget: full matched blocks plus an at-most-one imbalance.
    # Every measured active arm always has a same-seed u0 comparator.
    plan = [(world, a, s) for s in task.search_seeds for a in task.actions][:n]
    sample = buy_block(ledger, plan)
    return world, n, sample


def b3_map_crn(task, adapter, ledger):
    world, n, sample = _map_sample(task, ledger)
    return _paired_decision("b3_map_crn", task, ledger, sample, max,
                            diagnostics={"map_world": world, "full_crn_reps": n // len(task.actions),
                                         "partial_crn_arms": n % len(task.actions)})


def _saa_sample(task, ledger):
    blocks = ledger.remaining // len(task.actions)
    subset = maximin_latin_hypercube_worlds(task, blocks) if task.search_seeds else ()
    sample, cells = {}, []
    for seed in task.search_seeds if subset else ():
        for world in subset:
            w = world.world_id
            block = buy_block(ledger, ((w, a, seed) for a in task.actions))
            if block is None:
                break
            sample.update(block)
            cells.append((w, seed))
        else:
            continue
        break
    return subset, cells, sample


def b4_cvar_saa(task, adapter, ledger):
    subset, cells, sample = _saa_sample(task, ledger)
    return _paired_decision("b4_cvar_saa", task, ledger, sample, empirical_cvar,
                            diagnostics={"world_subset": tuple(w.world_id for w in subset),
                                         "paired_cells": cells, "cvar_alpha": .85})


@dataclass(frozen=True)
class _Mitig:
    soft: tuple[str, ...]
    rule: Rule

    def select(self, task, ledger, worlds, sample):
        from .rkhs_socp_v4 import combine, compare

        # B3 can end mid-block. Use all measured baseline events for the
        # alert, but only same-seed baselines for each intervention's grade.
        def hard(outcome):
            return any(k.split("::")[-1] not in self.soft for k in outcome.events)

        grades, deltas, reasons = {}, {}, {}
        complete = bool(worlds)
        alert = True
        for w in worlds:
            seeds = [s for s in task.search_seeds if (w, BASELINE, s) in sample]
            if not seeds:
                complete = False
                continue
            alert &= hard(combine([sample[w, BASELINE, s] for s in seeds]))
            for a in task.actions[1:]:
                matched = [s for s in seeds if (w, a, s) in sample]
                if not matched:
                    complete = False
                    continue
                pair = compare(task, a, [sample[w, BASELINE, s] for s in matched],
                               [sample[w, a, s] for s in matched], self.soft)
                grade, why = pair.classify(self.rule)
                grades.setdefault(a, []).append(grade)
                reasons.setdefault(a, []).append(why)
                deltas.setdefault(a, []).append(pair.action.cost - pair.baseline.cost)
                alert &= bool(pair.hard)

        means = {a: mean(values) for a, values in deltas.items()}
        eligible = [a for a, gs in grades.items()
                    if len(gs) == len(worlds) and set(gs) <= {"C1", "C2"}]
        best = min(eligible, key=lambda a: ("C2" in grades[a], means[a], a), default=BASELINE)
        alert = complete and alert
        return decision(self.method_id, ledger=ledger, action=best if complete else BASELINE,
                        alert=alert, regime="IV-a" if alert else None,
                        diagnostics=dict(complete_menu_measured=complete, eligible=eligible,
                                         world_subset=worlds, grades=grades, reasons=reasons,
                                         paired_mean_delta=means))


class B3MapCrnMitig(_Mitig):
    method_id = "b3_map_crn_mitig"

    def __call__(self, task, adapter, ledger):
        world, _, sample = _map_sample(task, ledger)
        return self.select(task, ledger, (world,), sample)


class B4CvarSaaMitig(_Mitig):
    method_id = "b4_cvar_saa_mitig"

    def __call__(self, task, adapter, ledger):
        subset, _, sample = _saa_sample(task, ledger)
        return self.select(task, ledger, tuple(w.world_id for w in subset), sample)
