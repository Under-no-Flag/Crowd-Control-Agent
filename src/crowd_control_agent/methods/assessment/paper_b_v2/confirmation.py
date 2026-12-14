"""V2 screen and independent, priced top-K confirmation shared by B6/B7."""

from dataclasses import dataclass
from math import sqrt
from statistics import mean, stdev

from .contracts import BASELINE, eligible_intervention
from .decision import decision, verification_options
from .interfaces import REASONS
from .sampling import buy_block, crn_keys


@dataclass(frozen=True)
class ScreenCell:
    margin_upper: float
    margin_lower: float
    cost_upper: float
    delta_upper: float
    effective: bool
    observed_violation: bool = False

    @property
    def safe(self):
        return self.margin_upper <= 0 and not self.observed_violation

    @property
    def violated(self):
        return self.margin_lower > 0 or self.observed_violation


def screen_eligibility(task, panel):
    return {a: tuple(w for w, row in panel.items() if eligible_intervention(
        a, chosen_safe=row[a].safe, effective=row[a].effective,
        baseline_violated=row[BASELINE].violated, saving=-row[a].delta_upper,
        hurdle=task.hurdles[a])) for a in task.actions[1:]}


def screen_rejections(task, panel, eligible):
    """Attribute each rejected screening cell to its first failed gate."""
    counts = dict.fromkeys(REASONS, 0)
    for w, row in panel.items():
        for a in task.actions[1:]:
            if w in eligible[a]:
                continue
            if not row[a].safe:
                reason = "margin"
            elif not row[a].effective:
                reason = "effectiveness"
            elif not row[BASELINE].safe and not row[BASELINE].violated:
                reason = "baseline_rescue_uncertain"
            else:
                reason = "hurdle"
            counts[reason] += 1
    return counts


def screen_rank(panel, actions):
    """Minimize the worst regret in the conservative upper-outcome panel."""
    per_world_best = {
        w: min((c.cost_upper for c in row.values() if c.safe), default=None)
        for w, row in panel.items()
    }
    regret = {a: max(row[a].cost_upper - per_world_best[w] for w, row in panel.items())
              for a in actions}
    return sorted(actions, key=regret.get), regret


def _upper(values, beta):
    return mean(values) + (beta * stdev(values) / sqrt(len(values)) if len(values) > 1 else 0.)


def _reversal(panel, actions):
    for i, a in enumerate(actions):
        for b in actions[i+1:]:
            d = [row[a].cost_upper - row[b].cost_upper for row in panel.values()]
            if min(d) < 0 < max(d):
                return True
    return False


def confirm_top_k(task, ledger, panel, action, worlds, seeds, *, cap, k, beta, checks,
                  complete_block=False):
    """Freeze risk ranking before validation; a partial plan cannot certify.

    Every confirmed intervention must be physically safe and effective. Its
    same-seed baseline either violates safety (rescue) or the upper paired
    cost difference crosses the strict action-specific hurdle.
    """
    if not seeds or not worlds:
        return False
    top = sorted(worlds, key=lambda w: (
        panel[w][action].margin_upper, panel[w][action].delta_upper), reverse=True)[:k]
    ceiling = ledger.queries_used + cap
    keys = [key for w in top for s in seeds for key in crn_keys(w, action, s)]
    if not ledger.can_afford(keys, ceiling=ceiling):
        return False
    all_pass = True
    for w in top:
        block = buy_block(ledger, (key for seed in seeds for key in crn_keys(w, action, seed)),
                          ceiling=ceiling)
        active = [block[w, action, s] for s in seeds]
        base = [block[w, BASELINE, s] for s in seeds]
        margin_upper = _upper([r.margin for r in active], beta)
        delta_upper = _upper([r.J - b.J for r, b in zip(active, base, strict=True)], beta)
        safe = all(r.safe for r in active) and margin_upper <= 0
        rescue = any(not b.safe for b in base)
        passed = safe and (action == BASELINE or eligible_intervention(
            action, chosen_safe=safe, effective=all(r.effective for r in active),
            baseline_violated=rescue, saving=-delta_upper, hurdle=task.hurdles[action]))
        checks.append({"world": w, "action": action, "margin_upper": margin_upper,
                       "delta_upper": delta_upper, "passed": passed, "baseline_violated": rescue,
                       "observed_violation": any(not r.safe for r in active)})
        if not passed:
            if not complete_block:
                return False
            all_pass = False
    return all_pass


def confirm_screen(method_id, task, adapter, ledger, panel, split, *, vetoed, k, beta,
                   export_thresholds, diagnostics, baseline_fallback=False, predictive_only=False,
                   validate_baseline_extrapolation=False):
    """Confirm universal actions first, then u0, then a separately verified subset."""
    search, held = set(split.search), set(split.confirmation)
    if (search & held or search | held != set(task.search_seeds)
            or any(record.key[2] not in search for record in ledger.call_log)):
        raise ValueError("Independent online confirmation requires a disjoint preregistered seed split")
    start = ledger.queries_used
    checks = []
    eligible = screen_eligibility(task, panel)
    counts = screen_rejections(task, panel, eligible)
    universal = [a for a in task.actions[1:] if a not in vetoed and len(eligible[a]) == len(panel)]
    rank, regret = screen_rank(panel, universal)
    complete_scope = set(panel) == {w.world_id for w in task.pool}

    def confirm(a, ids):
        if predictive_only:
            return True
        cap = split.confirmation_budget - (ledger.queries_used - start)
        passed = confirm_top_k(task, ledger, panel, a, ids, split.confirmation, cap=cap,
                               k=k, beta=beta, checks=checks, complete_block=baseline_fallback)
        counts["confirmation"] += int(not passed)
        return passed

    def finish(**kwargs):
        return decision(method_id, ledger=ledger, **kwargs, diagnostics={
            **diagnostics, "rejection_counts": counts,
            "screened_worlds": tuple(panel), "screen_covers_full_pool": complete_scope,
            "scope": "predictive_full_pool" if complete_scope else "sampled_subset",
            "eligible_worlds": eligible, "worst_regret": regret, "confirmation_checks": checks,
            "screen_safe_worlds": {a: tuple(w for w in panel if panel[w][a].safe) for a in task.actions},
            "confirmation_queries": ledger.queries_used - start,
        })

    for a in (rank[:1] if baseline_fallback else rank):
        if confirm(a, eligible[a]):
            regime = ("III" if _reversal(panel, universal) else "I") if complete_scope else None
            return finish(action=a, regime=regime)

    base_safe = all(row[BASELINE].safe for row in panel.values())
    base_passes = (base_safe or baseline_fallback) and confirm(BASELINE, tuple(panel))
    if base_passes and base_safe and validate_baseline_extrapolation and len(panel) > k:
        # Physical safety at K worlds is not enough to endorse a one-world
        # trend if held observations already refute its upper safety envelope.
        base_passes = all(c["margin_upper"] <= panel[c["world"]][BASELINE].margin_upper
                          for c in checks if c["action"] == BASELINE)
        counts["confirmation"] += int(not base_passes)
    if base_safe and base_passes:
        # A sampled subset cannot certify the full compatible pool.
        return finish(regime="0" if complete_scope else None,
                      certified=complete_scope and not predictive_only)

    baseline_counterexample = any(c["action"] == BASELINE and c["observed_violation"] for c in checks)
    if export_thresholds and (not base_safe or baseline_counterexample):
        partial = {a: ids if len(ids) < len(panel) else () for a, ids in eligible.items()}
        considered = set()
        for a, rule, ids in verification_options(task, adapter, partial):
            considered.add(a)
            if confirm(a, ids):
                return finish(regime="II", thresholds=rule)
        counts["observability"] = sum(a not in considered and len(ids) >= task.tau_cond * len(task.pool)
                                      for a, ids in partial.items())

    if baseline_counterexample or any(row[BASELINE].violated for row in panel.values()):
        all_unsafe = complete_scope and all(c.violated for row in panel.values() for c in row.values())
        return finish(regime="IV-a" if all_unsafe else "IV-b", alert=True)
    return finish()

