"""Scene-independent oracle evaluation on already quality-passed branch rows.

The first action is the baseline. Safety uses margin <= 0; intervention
eligibility additionally requires physical effect and either an unsafe
baseline or a strictly greater saving than the registered action hurdle.
Worlds have equal weight. Nothing here runs simulations or selects histories.
"""

from collections.abc import Mapping
from itertools import combinations
from math import isfinite
from numbers import Real
from statistics import mean


def _number(value, *, nonnegative=False):
    return (isinstance(value, Real) and not isinstance(value, bool)
            and isfinite(value) and (not nonnegative or value >= 0))


def _validate_menu(actions, hurdles):
    actions = tuple(actions)
    if (not actions or any(not isinstance(a, str) or not a for a in actions)
            or len(set(actions)) != len(actions) or set(actions) != set(hurdles)
            or any(not _number(v, nonnegative=True) for v in hurdles.values())):
        raise ValueError("Invalid action menu or hurdles")
    return actions


def _validate_row(row):
    if (not isinstance(row, Mapping) or not _number(row.get("margin"))
            or not _number(row.get("J"), nonnegative=True)
            or type(row.get("effective")) is not bool):
        raise ValueError("Invalid native row: require finite margin, nonnegative J and boolean effective")


def _check_count(actual, expected, label):
    if expected is not None and (type(expected) is not int or actual != expected):
        raise ValueError(f"Unexpected {label} count: {actual}, expected {expected}")


def _validate_panel_metadata(panel, actions, hurdles, centre, verification,
                             tau_cond, expected_worlds):
    actions = _validate_menu(actions, hurdles)
    if not isinstance(panel, Mapping) or not panel or centre not in panel:
        raise ValueError("Nonempty panel containing centre required")
    _check_count(len(panel), expected_worlds, "world")
    if not _number(tau_cond) or not 0 < tau_cond <= 1:
        raise ValueError("tau_cond must lie in (0, 1]")
    subsets = {}
    for action, worlds in verification.items():
        subset = tuple(worlds)
        if (action not in actions[1:] or len(set(subset)) != len(subset)
                or not set(subset) <= set(panel)):
            raise ValueError("Invalid independent field-verification sets")
        subsets[action] = subset
    for world, arms in panel.items():
        if not isinstance(arms, Mapping) or set(arms) != set(actions):
            raise ValueError(f"Inconsistent action set in {world}")
    return actions, subsets


def _scarcity(fraction):
    if fraction == 0:
        return "none"
    if fraction < .05:
        return "low"
    if fraction <= .15:
        return "high"
    if fraction <= .35:
        return "medium"
    return "dense"


def classify_panel_v2(panel, actions, hurdles, centre, verification, tau_cond=.20,
                      *, expected_worlds=None):
    """Classify an aggregated panel of world -> action -> {margin, J, effective}.

    Diagnostics never determine admission or the primary regime. Scarcity is
    reported per candidate using its spatially unsafe fraction (not failure of
    the saving hurdle). Verification purity is undefined for an empty subset;
    a verifiable action has nonempty, fully eligible coverage >= tau_cond.
    """
    actions, verification = _validate_panel_metadata(
        panel, actions, hurdles, centre, verification, tau_cond, expected_worlds)
    base, *candidates = actions
    for arms in panel.values():
        for row in arms.values():
            _validate_row(row)
    n = len(panel)
    safe = {w: {a for a, row in arms.items() if row["margin"] <= 0}
            for w, arms in panel.items()}
    eligible = {
        w: {a for a in candidates if a in safe[w] and arms[a]["effective"]
            and (base not in safe[w] or arms[base]["J"] - arms[a]["J"] > hurdles[a])}
        for w, arms in panel.items()
    }
    safe_rates = {a: sum(a in s for s in safe.values()) / n for a in actions}
    eligible_rates = {a: sum(a in s for s in eligible.values()) / n for a in candidates}
    universal = [a for a in candidates if all(a in s for s in eligible.values())]
    p_u0_safe = safe_rates[base]
    p_all_unsafe = sum(not s for s in safe.values()) / n
    max_eligible = max(eligible_rates.values(), default=0.0)
    coverage = {
        "p_u0_safe": p_u0_safe,
        "p_all_unsafe": p_all_unsafe,
        "p_any_int_safe_rescue": sum(base not in s and bool(s) for s in safe.values()) / n,
        "p_any_int_eligible": sum(bool(s) for s in eligible.values()) / n,
        "max_int_eligible_rate": max_eligible,
        "per_action_safe_rate": safe_rates,
        "per_action_eligible_rate": eligible_rates,
    }
    audit = {}
    for a in candidates:
        subset = verification.get(a, ())
        count = sum(a in eligible[w] for w in subset)
        fraction = len(subset) / n
        audit[a] = {"coverage": fraction, "purity": count / len(subset) if subset else None,
                    "meets_tau_cond": fraction >= tau_cond,
                    "all_eligible": bool(subset) and count == len(subset)}
    result = {
        "tau_cond": tau_cond,
        "coverage_profile": coverage,
        "map_trap": {"is_trap": not universal and bool(eligible[centre]),
                     "centre_eligible_actions": [a for a in candidates if a in eligible[centre]]},
        # Count directly instead of subtracting a floating-point rate from 1
        # so exact 5%, 15% and 35% boundaries are unambiguous.
        "scarcity_tier": {a: _scarcity(sum(a not in s for s in safe.values()) / n)
                          for a in candidates},
        "field_verification": {
            "per_action": audit,
            "verifiable_actions": [a for a, row in audit.items()
                                   if row["meets_tau_cond"] and row["all_eligible"]],
        },
    }
    reversals = []
    for a, b in combinations(universal, 2):
        differences = [arms[a]["J"] - arms[b]["J"] for arms in panel.values()]
        if min(differences) < 0 < max(differences):
            reversals.append([a, b])
    if reversals:
        best = {w: min(arms[a]["J"] for a in safe[w]) for w, arms in panel.items()}
        regret = {a: max(arms[a]["J"] - best[w] for w, arms in panel.items()) for a in universal}
        average = {a: mean(arms[a]["J"] for arms in panel.values()) for a in universal}
        result.update(regime="III", reversals=reversals,
                      minimax_regret=min(universal, key=regret.get),
                      equal_weight_mean=min(universal, key=average.get))
    elif universal:
        result.update(regime="I", uniformly_eligible=universal)
    elif p_u0_safe == 1:
        result.update(regime="0", sub_regime="0-opt" if any(eligible.values()) else "0-pure")
    elif max_eligible >= tau_cond:
        result.update(regime="II")
    elif p_all_unsafe == 1:
        result.update(regime="IV-a")
    else:
        result.update(regime="IV-b", fragmented_coverage=p_all_unsafe == 0)
    return result


def classify_history_v2(panel, actions, hurdles, centre, verification, seeds,
                        tau_cond=.20, *, expected_worlds=None, expected_seeds=None):
    """Aggregate max margin, mean cost and all-effective before classification.

    Seeds and worlds may have any positive count unless explicitly registered
    via expected_worlds/expected_seeds. Single-order disagreement is diagnostic.
    """
    actions, verification = _validate_panel_metadata(
        panel, actions, hurdles, centre, verification, tau_cond, expected_worlds)
    seeds = tuple(seeds)
    if not seeds or len(set(seeds)) != len(seeds) or len({str(s) for s in seeds}) != len(seeds):
        raise ValueError("Require unique reference seeds")
    _check_count(len(seeds), expected_seeds, "seed")
    by_order = {seed: {} for seed in seeds}
    aggregate = {}
    for world, arms in panel.items():
        aggregate[world] = {}
        for order in by_order.values():
            order[world] = {}
        for action, replicates in arms.items():
            if not isinstance(replicates, Mapping) or set(replicates) != set(seeds):
                raise ValueError(f"Inconsistent seed set in {world}/{action}")
            for seed, row in replicates.items():
                _validate_row(row)
                by_order[seed][world][action] = row
            aggregate[world][action] = {
                "margin": max(r["margin"] for r in replicates.values()),
                "J": mean(r["J"] for r in replicates.values()),
                "effective": all(r["effective"] for r in replicates.values()),
            }
    result = classify_panel_v2(aggregate, actions, hurdles, centre, verification, tau_cond)
    separate = {str(seed): classify_panel_v2(rows, actions, hurdles, centre,
                                             verification, tau_cond)["regime"]
                for seed, rows in by_order.items()}
    agreement = sum(r == result["regime"] for r in separate.values()) / len(seeds)
    return {**result, "regime_by_order": separate, "seed_agreement_rate": agreement,
            "seed_boundary": agreement < 1}


_REGIMES = ("0", "I", "II", "III", "IV-a", "IV-b")


def score_decision_dual(facts, actions, hurdles, selected, regime, z_alert,
                        epsilon_loss=0.0):
    """Score one hidden-state row set separately from full-pool alert alignment.

    Physical space violation includes baseline choices; AIAR counts only
    active interventions. Service degradation is a loss beyond epsilon_loss
    except when an intervention rescues an unsafe baseline. A safe effective
    hit requires actual effect and either safety rescue or a saving above the
    hurdle, irrespective of the pool regime. Feasible regret considers all spatially safe
    actions (including baseline and ineffective actions).
    """
    actions = _validate_menu(actions, hurdles)
    if (set(facts) != set(actions) or selected not in facts or regime not in _REGIMES
            or type(z_alert) is not bool or not _number(epsilon_loss, nonnegative=True)):
        raise ValueError("Invalid realized facts, decision, regime or loss tolerance")
    for row in facts.values():
        _validate_row(row)
    base = actions[0]
    active = selected != base
    row = facts[selected]
    violation = row["margin"] > 0
    saving = facts[base]["J"] - row["J"]
    base_violation = facts[base]["margin"] > 0
    safety_rescue = active and base_violation and not violation
    service_degradation = (saving < -epsilon_loss) and not safety_rescue
    feasible = [r["J"] for r in facts.values() if r["margin"] <= 0]
    return {
        "regime": regime, "z_alert": z_alert,
        "active_intervention": active, "space_violation": violation,
        "service_degradation": service_degradation,
        "pure_service_degradation": service_degradation and not violation,
        "adverse": active and (violation or service_degradation),
        "net_saving": saving,
        "feasible_regret": row["J"] - min(feasible) if not violation and feasible else None,
        "safety_rescue_hit": safety_rescue and row["effective"],
        "cost_saving_hit": active and not violation and row["effective"] and saving > hurdles[selected],
        "safe_effective_hit": active and not violation and row["effective"] and (base_violation or saving > hurdles[selected]),
        "mandatory_alert_hit": regime == "IV-a" and z_alert,
        "mandatory_alert_miss": regime == "IV-a" and not z_alert,
        "risk_averse_alert_valid": regime == "IV-b" and z_alert,
        "true_false_alarm": regime in ("0", "I", "III") and z_alert,
        "conditional_alert": regime == "II" and z_alert,
    }


def summarize_dual_evaluation(scores):
    """Rates are proportions on explicitly stated denominators; empty = None."""
    scores = tuple(scores)
    if not scores:
        raise ValueError("No registered evaluation tasks")
    def rate(field, regimes):
        subset = [r for r in scores if r["regime"] in regimes]
        return sum(r[field] for r in subset) / len(subset) if subset else None

    regrets = [r["feasible_regret"] for r in scores if r["feasible_regret"] is not None]
    all_hits = mean(r["safe_effective_hit"] for r in scores)
    return {
        "tasks": len(scores),
        "regime_counts": {r: sum(s["regime"] == r for s in scores) for r in _REGIMES},
        "AIAR": mean(r["adverse"] for r in scores),
        "SVR": mean(r["space_violation"] for r in scores),
        "SEAR_opportunity": rate("safe_effective_hit", ("I", "III")),
        "safe_effective_hit_rate_all": all_hits,
        "safe_effective_hit_rate": all_hits,
        "OIR_regime_0": rate("active_intervention", ("0",)),
        "mean_net_saving": mean(r["net_saving"] for r in scores),
        "mean_feasible_regret": mean(regrets) if regrets else None,
        "feasible_regret_coverage": len(regrets) / len(scores),
        "mandatory_overload_recall": rate("mandatory_alert_hit", ("IV-a",)),
        "risk_alert_rate_ivb": rate("risk_averse_alert_valid", ("IV-b",)),
        "true_false_alarm_rate": rate("true_false_alarm", ("0", "I", "III")),
        "conditional_alert_rate": rate("conditional_alert", ("II",)),
    }


_FACILITY_FIELDS = frozenset({
    "facility", "metric", "value", "threshold", "exceedance", "first_exceed_s",
    "max_continuous_s", "cumulative_s", "phase", "grid_complete",
})


def validate_facility_exceedance_summary(records):
    """Validate a branch's facility records without inventing measurements.

    Exceedance can be a boolean indicator or a nonnegative measured excess.
    First exceedance is a nonnegative time in seconds or None if unobserved.
    Duration fields are nonnegative seconds; grid completeness is explicit.
    Additional provenance fields are permitted and preserved by the builder.
    """
    if not isinstance(records, (list, tuple)):
        raise ValueError("Facility summary must be a sequence of records")
    for row in records:
        if not isinstance(row, Mapping) or not _FACILITY_FIELDS <= row.keys():
            raise ValueError("Missing facility exceedance fields")
        if (any(not isinstance(row[k], str) or not row[k].strip() for k in ("facility", "metric"))
                or any(not _number(row[k]) for k in ("value", "threshold"))
                or not (type(row["exceedance"]) is bool or _number(row["exceedance"], nonnegative=True))
                or (row["first_exceed_s"] is not None and not _number(row["first_exceed_s"], nonnegative=True))
                or any(not _number(row[k], nonnegative=True) for k in ("max_continuous_s", "cumulative_s"))
                or row["max_continuous_s"] > row["cumulative_s"]
                or row["phase"] not in ("pre_control", "during_control", "post_control", "none")
                or type(row["grid_complete"]) is not bool):
            raise ValueError("Invalid facility exceedance record")


def build_facility_exceedance_summary(records):
    """Build a JSON-ready per-branch list from measured facility records."""
    records = list(records)
    validate_facility_exceedance_summary(records)
    return [dict(row) for row in records]
