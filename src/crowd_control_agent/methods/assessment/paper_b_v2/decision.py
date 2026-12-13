"""Common decision assembly, full-panel classification, and offline reference."""

from itertools import combinations
from statistics import mean

from .contracts import BASELINE, BranchOutcome, MethodDecision, select_minimax_regret


def summarize_replicates(rows):
    rows = tuple(rows)
    return BranchOutcome(max(r.margin for r in rows), mean(r.J for r in rows),
                         all(r.effective for r in rows))


def decision(method_id, *, ledger=None, action=BASELINE, regime=None, certified=False,
             alert=False, thresholds=None, diagnostics=None, ranked=True):
    return MethodDecision(method_id, action, regime, certified, alert, thresholds,
                          queries_used=ledger.queries_used if ledger is not None else 0,
                          first_counterexample=ledger.first_counterexample if ledger is not None else None,
                          diagnostics=diagnostics or {}, ranked=ranked)


def panel_regime(task, panel, result):
    if result.universal_actions:
        for a, b in combinations(result.universal_actions, 2):
            differences = [arms[a].J - arms[b].J for arms in panel.values()]
            if min(differences) < 0 < max(differences):
                return "III"
        return "I"
    if result.baseline_safe_everywhere:
        return "0"
    if any(len(ids) / len(panel) >= task.tau_cond for ids in result.eligible_worlds.values()):
        return "II"
    return "IV-b" if any(result.feasible.values()) else "IV-a"


def verification_options(task, adapter, eligible_worlds):
    """Ask the adapter for a field rule; never convert a conditional into an action."""
    for action in sorted(task.actions[1:], key=lambda a: -len(eligible_worlds[a])):
        ids = eligible_worlds[action]
        if len(ids) / len(task.pool) >= task.tau_cond:
            rule = adapter.build_verification_rule(task, action, ids)
            if rule is not None:
                covered = tuple(rule.get("covered_world_ids", ids))
                if (rule.get("action", action) == action
                        and len(covered) == len(set(covered)) and set(covered) <= set(ids)
                        and len(covered) / len(task.pool) >= task.tau_cond):
                    yield action, rule, covered


def panel_decision(method_id, task, adapter, panel, *, ledger=None, export_thresholds=False,
                   diagnostics=None):
    result = select_minimax_regret(task, panel)
    regime = panel_regime(task, panel, result)
    rule = None
    if regime == "II" and export_thresholds:
        rule = next((rule for _, rule, _ in verification_options(task, adapter, result.eligible_worlds)), None)
    return decision(method_id, ledger=ledger, action=result.minimax_action or BASELINE,
                    regime=regime, certified=regime == "0", alert=regime in ("IV-a", "IV-b"),
                    thresholds=rule, diagnostics={
                        **(diagnostics or {}), "eligible_worlds": result.eligible_worlds,
                        "worst_regret": result.worst_regret})


def status_quo(task, adapter, ledger=None):
    """Uncertified, unqualified status quo; no simulation and no alert."""
    return decision("status_quo")


def validate_evaluation_seeds(task, expected_evaluation_seeds):
    seeds = tuple(expected_evaluation_seeds)
    if (len(seeds) != 5 or any(type(s) is not int or s < 0 for s in seeds)
            or len(set(seeds)) != 5 or set(seeds).intersection((*task.search_seeds, *task.certification_seeds))):
        raise ValueError("Require five unique final-evaluation seeds disjoint from search and certification")
    return seeds


def omniscient_oracle(task, paired_outcomes, *, expected_evaluation_seeds):
    """Offline only: true-world seed -> complete action row, aligned by seed.

    The regret comparator is every spatially feasible arm, including u0 or an
    arm that does not cross an activation hurdle. No feasible arm means that
    the oracle has no action (the decision record uses u0 with an alert).
    """
    seeds = validate_evaluation_seeds(task, expected_evaluation_seeds)
    if any(type(s) is not int for s in paired_outcomes) or set(paired_outcomes) != set(seeds) or any(
        set(arms) != set(task.actions) or any(not isinstance(r, BranchOutcome) for r in arms.values())
        for arms in paired_outcomes.values()
    ):
        raise ValueError("Oracle requires complete true-world paired outcomes")
    rows = {a: summarize_replicates(paired_outcomes[s][a] for s in seeds) for a in task.actions}
    feasible = tuple(a for a in task.actions if rows[a].safe)
    winner = min(feasible, key=lambda a: rows[a].J, default=None)
    return decision("omniscient_oracle", action=winner or BASELINE, alert=winner is None, ranked=False,
                    diagnostics={"ranked": False, "hindsight_action": winner,
                                 "feasible_actions": feasible, "paired_orders": len(paired_outcomes)})

