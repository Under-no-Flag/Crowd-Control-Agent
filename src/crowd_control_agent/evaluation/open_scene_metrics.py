"""Evaluate the frozen Open Scenario Mode B risk and service metric contract."""

from dataclasses import dataclass
from itertools import chain
from math import isfinite
from statistics import mean, median, quantiles


@dataclass(frozen=True)
class Redline:
    location: str
    unit: str
    limit: float
    duration_s: int
    below: bool = False


@dataclass(frozen=True)
class Exceedance:
    location: str
    unit: str
    extra: float
    pct: float
    start_s: float
    duration_s: float


@dataclass(frozen=True)
class Safety:
    complete: bool
    worst: Exceedance | None

    @property
    def violated(self):
        if self.worst is not None:
            return True
        return False if self.complete else None

    @property
    def wes_pct(self):
        if not self.complete:
            return None
        return self.worst.pct if self.worst else 0.0


def sustained(rule, samples, fps=1):
    """Score one location at a uniform cadence. Missing frames split episodes."""
    if (type(fps) is not int or fps <= 0 or not isfinite(rule.limit) or rule.limit <= 0
            or type(rule.duration_s) is not int or rule.duration_s <= 0):
        raise ValueError("Positive frame rate, limit and episode duration required")
    complete, seen = True, False
    worst = None
    length, peak = 0, 0.0
    closed = object()
    for frame, value in enumerate(chain(samples, (closed,))):
        if value is not closed:
            seen = True
            if value is None:
                complete = False
            elif not isfinite(value) or value < 0:
                raise ValueError(f"Invalid physical reading for {rule.location}: {value!r}")
            else:
                extra = rule.limit - value if rule.below else value - rule.limit
                if extra > 0:
                    length += 1
                    peak = max(extra, peak)
                    continue
        if length >= rule.duration_s * fps and (worst is None or peak > worst.extra):
            worst = Exceedance(rule.location, rule.unit, peak, peak / rule.limit * 100,
                               (frame - length) / fps, length / fps)
        length, peak = 0, 0.0
    return Safety(complete and seen, worst)


def combine_safety(evidence):
    evidence = tuple(evidence)
    worst = max((r.worst for r in evidence if r.worst), key=lambda w: w.pct, default=None)
    return Safety(bool(evidence) and all(r.complete for r in evidence), worst)


def sampled_window(rule, observations, start_frame, end_frame, fps):
    """Score (start_frame, end_frame] for states sampled at each step's right edge."""
    if type(start_frame) is not int or type(end_frame) is not int or not 0 <= start_frame < end_frame:
        raise ValueError("Invalid sampled evaluation window")
    values = {}
    for frame, value in observations:
        if start_frame < frame <= end_frame:
            if frame in values:
                raise ValueError("Duplicate condition reading in evaluation window")
            values[frame] = value
    return sustained(rule, (values.get(frame) for frame in range(start_frame + 1, end_frame + 1)), fps)


def service_cost(buffer_wait, congestion, detour, unserved_at_end, tail_weight_s=60):
    """Combine audited components in equivalent person-seconds."""
    if (type(unserved_at_end) is not int or not all(isfinite(v) and v >= 0 for v in
            (buffer_wait, congestion, detour, unserved_at_end, tail_weight_s))):
        raise ValueError("Invalid equivalent person-second components")
    return buffer_wait + congestion + detour + unserved_at_end * tail_weight_s


def clearance_window(issue_s, control_end_s, detour_s, recovery_s, eval_end_s, clearance_end_s,
                     residual_people):
    """Check the declared main horizon and separate extended clearance observation."""
    durations = (issue_s, control_end_s, detour_s, recovery_s, eval_end_s, clearance_end_s)
    if (not all(isfinite(value) and value >= 0 for value in durations)
            or not issue_s <= control_end_s <= eval_end_s < clearance_end_s
            or residual_people is not None and (type(residual_people) is not int or residual_people < 0)):
        raise ValueError("Invalid ordered control, cost or extended-clearance windows")
    required_end_s = control_end_s + detour_s + recovery_s
    return {"required_eval_end_s": required_end_s, "main_window_long_enough": eval_end_s >= required_end_s,
            "cleared": residual_people == 0 if residual_people is not None else None}


@dataclass(frozen=True)
class NativeOrder:
    seed: int
    roster_sha256: str
    safety: Safety
    cost: float | None


@dataclass(frozen=True)
class ActionFact:
    safety: Safety
    violated_orders: int
    unknown_orders: int
    cost: float | None


def paired_facts(branches, expected_seeds):
    """Safety is assessed per order before averaging each action's service cost."""
    seeds = tuple(expected_seeds)
    if len(seeds) != 5 or len(set(seeds)) != 5 or "u0" not in branches:
        raise ValueError("Five independent reference seeds and a baseline are required")
    baseline = {row.seed: row.roster_sha256 for row in branches["u0"]}
    result = {}
    for action, rows in branches.items():
        if len(rows) != 5 or {r.seed for r in rows} != set(seeds):
            raise ValueError(f"Incomplete or duplicate evaluation seed for {action}")
        if any(not r.roster_sha256 or r.roster_sha256 != baseline[r.seed] for r in rows):
            raise ValueError(f"Different arrival roster for {action}")
        if any(row.cost is not None and (not isfinite(row.cost) or row.cost < 0) for row in rows):
            raise ValueError(f"Invalid service cost for {action}")
        safety = combine_safety(r.safety for r in rows)
        samples = [r.cost for r in rows if r.cost is not None]
        flags = [r.safety.violated for r in rows]
        result[action] = ActionFact(safety, flags.count(True), flags.count(None),
                                    mean(samples) if len(samples) == 5 else None)
    return result


def score_task(facts, selected, regime, physically_effective, certified_baseline, alert,
               epsilon_loss, hurdles, queries, first_counterexample, wall_s):
    if regime not in ("0", "I", "II", "III", "IV", None):
        raise ValueError(f"Unknown independent regime {regime!r}")
    if (not isfinite(epsilon_loss) or epsilon_loss < 0 or set(facts) != set(hurdles) or selected not in facts
            or any(not isfinite(v) or v < 0 for v in hurdles.values())):
        raise ValueError("Use nonnegative, action-specific registered thresholds")
    if (type(queries) is not int or queries < 0 or not isfinite(wall_s) or wall_s < 0
            or first_counterexample is not None and
            (type(first_counterexample) is not int or not 1 <= first_counterexample <= queries)):
        raise ValueError("Invalid budget ledger or censored QFC")
    if ((physically_effective is not None and type(physically_effective) is not bool)
            or type(certified_baseline) is not bool or type(alert) is not bool):
        raise ValueError("Decision flags must be boolean, with an explicit unknown effect if needed")
    assigned = selected != "u0"
    if (certified_baseline and (assigned or alert) or alert and assigned or
            not assigned and physically_effective is True):
        raise ValueError("Decision flags disagree with the selected physical action")

    baseline, chosen = facts["u0"], facts[selected]
    gain = baseline.cost - chosen.cost if baseline.cost is not None and chosen.cost is not None else None
    failed = chosen.safety.violated
    loss = gain < -epsilon_loss if gain is not None else None
    if not assigned:
        spatial, pure_loss, adverse = False, False, False
    else:
        spatial = failed
        pure_loss = False if failed is True or loss is False else loss if failed is False else None
        adverse = True if True in (failed, loss) else False if failed is loss is False else None

    opportunity = regime in ("I", "III") if regime is not None else None
    if not assigned or opportunity is False or failed is True or physically_effective is False:
        hit = False
    elif gain is not None and gain <= hurdles[selected]:
        hit = False
    elif opportunity is True and failed is False and gain is not None and physically_effective is True:
        hit = True
    else:
        hit = None

    flags = [r.safety.violated for r in facts.values()]
    feasible = [r for r in facts.values() if r.safety.violated is False]
    no_action = True if all(flag is True for flag in flags) else False if feasible else None
    oracle_complete = None not in flags and all(r.cost is not None for r in feasible)
    regret = chosen.cost - min(r.cost for r in feasible) if failed is False and oracle_complete else None
    return {
        "assigned": assigned, "effective": physically_effective if assigned else False, "spatial_failure": failed,
        "active_spatial_failure": spatial, "pure_service_loss": pure_loss, "adverse": adverse,
        "safety_evidence": chosen.safety, "violated_orders": chosen.violated_orders,
        "unknown_orders": chosen.unknown_orders, "opportunity": opportunity, "hit": hit,
        "regime_zero": regime == "0" if regime is not None else None, "certified_baseline": certified_baseline,
        "alert": alert, "overloaded": no_action, "baseline_cost": baseline.cost, "gain": gain,
        "empty_feasible": no_action, "regret": regret,
        "npr_pct": 100 * regret / baseline.cost if regret is not None and baseline.cost else None,
        "qfc": first_counterexample, "qfc_detected": first_counterexample is not None,
        "qfc_follow_up_queries": first_counterexample if first_counterexample is not None else queries,
        "queries": queries, "wall_s": wall_s,
    }


def _rate(flags):
    flags = tuple(flags)
    positive, unknown, total = flags.count(True), flags.count(None), len(flags)
    return {"n": total, "positive": positive, "unknown": unknown,
            "pct": 100 * positive / total if total and not unknown else None}


def common_regret_difference(method, comparison):
    """Report mean paired difference on the shared scorable registered histories."""
    if set(method) != set(comparison):
        raise ValueError("Compare methods over the same registered histories")
    differences = [task["regret"] - comparison[key]["regret"] for key, task in method.items()
                   if task["regret"] is not None and comparison[key]["regret"] is not None]
    return {"registered": len(method), "common": len(differences),
            "paired_difference": mean(differences) if differences else None}


def summarize(tasks):
    if not tasks:
        raise ValueError("No registered evaluation tasks")
    opportunities = [r for r in tasks if r["opportunity"] is True]
    zero = [r for r in tasks if r["regime_zero"]]
    assigned = [r for r in tasks if r["assigned"]]
    paired = [r for r in tasks if r["gain"] is not None]
    exact_regrets = [r["regret"] for r in tasks if r["regret"] is not None]
    severity = [r["safety_evidence"].wes_pct for r in tasks]
    severity_complete = None not in severity
    baseline = sum(r["baseline_cost"] for r in paired)
    gains = [r["gain"] for r in paired]
    relative = [100 * r["gain"] / r["baseline_cost"] for r in paired if r["baseline_cost"]]
    alert_data = [(r["alert"], r["overloaded"]) for r in tasks]
    tp, fp, fn = (alert_data.count(key) for key in ((True, True), (True, False), (False, True)))
    alert_den = 2 * tp + fp + fn
    qfc = [r["qfc"] for r in tasks if r["qfc"] is not None]
    npr = [r["npr_pct"] for r in tasks if r["npr_pct"] is not None]
    unknown_regime = sum(r["opportunity"] is None for r in tasks)
    sear, oir = _rate(r["hit"] for r in opportunities), _rate(r["assigned"] for r in zero)
    certified = _rate(r["certified_baseline"] for r in zero)
    if unknown_regime:
        for rate in (sear, oir, certified):
            rate["pct"] = None
    return {
        "tasks": len(tasks), "AIAR": _rate(r["adverse"] for r in tasks),
        "assigned": _rate(r["assigned"] for r in tasks),
        "effective": _rate(r["effective"] for r in tasks),
        "active_spatial_failure": _rate(r["active_spatial_failure"] for r in tasks),
        "pure_service_loss": _rate(r["pure_service_loss"] for r in tasks),
        "SVR": _rate(r["spatial_failure"] for r in tasks),
        "CHR": _rate(r["adverse"] for r in assigned),
        "WES": {"mean_pct": mean(severity) if severity_complete else None,
                "p95_pct": (quantiles(severity, n=20, method="inclusive")[-1] if len(severity) > 1
                            else severity[0]) if severity_complete else None,
                "unknown": severity.count(None)},
        "SEAR": sear, "regime_unknown": unknown_regime,
        "hit_all_tasks": _rate(r["hit"] for r in tasks), "OIR": oir, "baseline_certified": certified,
        "alert": {"f1": 2 * tp / alert_den if alert_den and all(f is not None for _, f in alert_data) else None,
                  "tp": tp, "fp": fp, "fn": fn, "unknown": sum(f is None for _, f in alert_data)},
        "cost": {"complete_pairs": len(paired), "net_saving": mean(gains) if len(paired) == len(tasks) else None,
                 "RDR_agg_pct": 100 * sum(gains) / baseline if baseline and len(paired) == len(tasks) else None,
                 "median_rdr_pct": median(relative) if relative else None,
                 "improved": sum(g > 0 for g in gains), "worsened": sum(g < 0 for g in gains)},
        "regret": {"scored": len(exact_regrets), "coverage_pct": 100 * len(exact_regrets) / len(tasks),
                   "mean": mean(exact_regrets) if exact_regrets else None, "NPR_pct": mean(npr) if npr else None,
                   "empty_feasible": _rate(r["empty_feasible"] for r in tasks)},
        "budget": {"qfc_detected": len(qfc), "qfc_censored": len(tasks) - len(qfc),
                   "qfc_detected_mean": mean(qfc) if qfc else None,
                   "qfc_censored_at_calls": sorted(r["qfc_follow_up_queries"] for r in tasks if not r["qfc_detected"]),
                   "mean_queries": mean(r["queries"] for r in tasks), "mean_wall_s": mean(r["wall_s"] for r in tasks)},
    }


# v2 uses the same all-task denominators and three-valued safety evidence,
# but separates physical outcomes from full-pool information alignment.


@dataclass(frozen=True)
class NativeOrderV2:
    """One held-out order, with facilities already qualified under Table 5-2.

    The event flag must be computed from the full series at replay time (e.g.
    60 s complete flow windows, not a peak rate). An older qualification
    profile cannot be converted to Table 5-2 from peak summaries alone.
    For varying limits, use facility_record(..., relative_peak=True) to
    record the value/threshold pair at the worst relative excursion.
    """

    seed: int
    roster_sha256: str
    facility_summaries: tuple
    cost: float | None
    effective: bool | None


@dataclass(frozen=True)
class ActionFactV2(ActionFact):
    facility_summaries: tuple = ()
    effective: bool | None = None


def _facility_evidence(records, expected):
    from .urban_oracle_v2 import validate_facility_exceedance_summary

    validate_facility_exceedance_summary(records)
    keys = {(r["facility"], r["metric"]) for r in records}
    if len(keys) != len(records) or not keys <= expected:
        raise ValueError("Duplicate or unregistered facility record")
    events = []
    for r in records:
        if r["threshold"] <= 0:
            raise ValueError("A positive facility threshold is required for relative WES")
        if not r["exceedance"]:
            continue
        if r["first_exceed_s"] is None or r["max_continuous_s"] <= 0:
            raise ValueError("A qualifying facility event needs timing evidence")
        below = r.get("below", r["metric"] == "low_speed_m_s")
        if type(below) is not bool:
            raise ValueError("Facility direction must be boolean")
        difference = r["threshold"] - r["value"] if below else r["value"] - r["threshold"]
        extra = max(0.0, difference)
        events.append(Exceedance(r["facility"], r["metric"], extra, 100 * extra / r["threshold"],
                                 r["first_exceed_s"], r["max_continuous_s"]))
    return Safety(bool(expected) and keys == expected and all(r["grid_complete"] for r in records),
                  max(events, key=lambda event: event.pct, default=None))


def paired_facts_v2(branches, expected_seeds, *, expected_facilities=None):
    """Aggregate independent paired Table 5-2 evidence: any violation, mean J, all-effective.

    expected_facilities is the registered set of (facility, metric) pairs.
    Without an explicit menu, the panel's union detects partially missing
    measurements but cannot detect a facility absent in every branch.
    """
    from ..methods.assessment.paper_b_v2.contracts import finite

    seeds = tuple(expected_seeds)
    if (len(seeds) != 5 or any(type(s) is not int or s < 0 for s in seeds)
            or len(set(seeds)) != 5 or "u0" not in branches):
        raise ValueError("Require five independent reference seeds and baseline")
    by_action = {a: tuple(rows) for a, rows in branches.items()}
    for a, rows in by_action.items():
        if len(rows) != len(seeds) or {r.seed for r in rows} != set(seeds):
            raise ValueError(f"Incomplete or duplicate reference order for {a}")
    roster = {r.seed: r.roster_sha256 for r in by_action["u0"]}
    expected = (set(expected_facilities) if expected_facilities is not None else
                {(r["facility"], r["metric"]) for rows in by_action.values()
                 for order in rows for r in order.facility_summaries})
    result = {}
    for a, rows in by_action.items():
        evidence, costs, effects, summaries = [], [], [], []
        for order in rows:
            if (not order.roster_sha256 or order.roster_sha256 != roster[order.seed]
                    or order.cost is not None and not finite(order.cost, nonnegative=True)
                    or order.effective is not None and type(order.effective) is not bool):
                raise ValueError(f"Mispaired roster or invalid cost/effect for {a}")
            evidence.append(_facility_evidence(order.facility_summaries, expected))
            costs.append(order.cost)
            effects.append(order.effective)
            summaries.extend({**r, "seed": order.seed} for r in order.facility_summaries)
        flags = [e.violated for e in evidence]
        result[a] = ActionFactV2(combine_safety(evidence), flags.count(True), flags.count(None),
                                 mean(costs) if None not in costs else None, tuple(summaries),
                                 False if False in effects else None if None in effects else True)
    return result


def score_task_v2(facts, selected, regime, physically_effective, certified_baseline, alert,
                  epsilon_loss, hurdles, queries, first_counterexample, wall_s, *, track=None):
    """Score a decision against independent facts and a separate v2 MECE label.

    As in score_task, facts contain already aggregated matched orders. Use
    paired_facts_v2 for the structured Table 5-2 WES and order audit. Legacy
    ActionFact inputs can score non-WES metrics; their WES is not assumed to
    use the v2 qualification profile.
    """
    from ..methods.assessment.paper_b_v2.contracts import (
        REGIMES, MethodDecision, eligible_intervention, finite, validate_menu,
    )

    validate_menu(("u0", *(a for a in facts if a != "u0")), hurdles)
    if (set(facts) != set(hurdles) or selected not in facts or regime not in (*REGIMES, None)
            or not finite(epsilon_loss, nonnegative=True) or track not in ("A", "B", None)
            or any(r.cost is not None and not finite(r.cost, nonnegative=True) for r in facts.values())
            or physically_effective is not None and type(physically_effective) is not bool):
        raise ValueError("Invalid v2 reference facts, thresholds or flags")
    MethodDecision("scored", selected, None, certified_baseline, alert, queries_used=queries,
                   first_counterexample=first_counterexample, wall_s=wall_s)
    chosen = facts[selected]
    if isinstance(chosen, ActionFactV2):
        if (physically_effective is not None and chosen.effective is not None
                and physically_effective != chosen.effective):
            raise ValueError("Supplied effect disagrees with independent order evidence")
        # Do not turn an unknown audited effect into a positive based on a
        # caller-supplied method estimate.
        physically_effective = chosen.effective
    # The legacy scorer supplies only the invariant paired cost, feasible
    # regret, queries and decision audit pieces. Replace v1 regime/hit/loss.
    task = score_task(facts, selected, None, physically_effective, certified_baseline, alert,
                      epsilon_loss, hurdles, queries, first_counterexample, wall_s)
    failed, gain, assigned = task["spatial_failure"], task["gain"], task["assigned"]
    base_failed = facts["u0"].safety.violated
    rescue = (False if not assigned or failed is True or base_failed is False else
              True if failed is False and base_failed is True else None)
    over_tolerance = gain < -epsilon_loss if gain is not None else None
    pure_loss = (False if not assigned or rescue is True or over_tolerance is False else
                 True if rescue is False and over_tolerance is True else None)
    # The two flags can coexist; their union counts a task only once.
    adverse = (True if assigned and (failed is True or pure_loss is True) else
               False if not assigned or failed is False and pure_loss is False else None)
    hit = eligible_intervention(selected, chosen_safe=None if failed is None else not failed,
                                effective=physically_effective, baseline_violated=base_failed,
                                saving=gain, hurdle=hurdles[selected])
    facilities = chosen.facility_summaries if isinstance(chosen, ActionFactV2) else ()
    safety = chosen.safety
    return {
        **task, "regime": regime, "track": track, "hit": hit, "safety_rescue": rescue,
        "pure_service_loss": pure_loss, "adverse": adverse,
        "opportunity": regime in ("I", "III") if regime is not None else None,
        "regime_zero": regime == "0" if regime is not None else None,
        "facility_summaries": facilities, "wes_pct": safety.wes_pct if facilities else None,
        "wes_lower_bound_pct": safety.worst.pct if facilities and safety.worst is not None else None,
    }


def summarize_v2(tasks):
    """Aggregate Table 5-3; never mix Track A and Track B denominators."""
    from ..methods.assessment.paper_b_v2.contracts import REGIMES

    tasks = tuple(tasks)
    if not tasks:
        raise ValueError("No registered evaluation tasks")
    if len({r["track"] for r in tasks}) != 1:
        raise ValueError("Summarize each evaluation track separately")
    summary = summarize(tasks)
    unknown = summary["regime_unknown"]
    severities = [r["wes_pct"] for r in tasks]
    complete = None not in severities

    def alert_rate(regimes):
        rate = _rate(r["alert"] for r in tasks if r["regime"] in regimes)
        if unknown:
            rate["pct"] = None  # unknown labels can change the denominator
        return rate

    summary.update(
        track=tasks[0]["track"],
        regime_counts={regime: sum(r["regime"] == regime for r in tasks) for regime in REGIMES},
        alert={"Rec_IVa": alert_rate(("IV-a",)), "Alert_IVb": alert_rate(("IV-b",)),
               "FAR_0_I_III": alert_rate(("0", "I", "III")),
               "unknown_regime": unknown},
        WES={
            "mean_pct": mean(severities) if complete else None,
            "p95_pct": (quantiles(severities, n=20, method="inclusive")[-1] if len(tasks) > 1
                        else severities[0]) if complete else None,
            "unknown": severities.count(None),
            "known_lower_bounds": sum(r["wes_pct"] is None and r["wes_lower_bound_pct"] is not None
                                      for r in tasks),
        },
    )
    summary["regret"]["safety_failures"] = _rate(r["spatial_failure"] for r in tasks)
    summary["budget"]["qfc_detection_pct"] = 100 * summary["budget"]["qfc_detected"] / len(tasks)
    return summary
