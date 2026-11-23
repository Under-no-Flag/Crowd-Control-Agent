"""Replay Paper B's four analytical examples and verify its rate and overflow rules."""

import argparse
import hashlib
import json
import math
from fractions import Fraction
from pathlib import Path

from paper_b_physical_queue import constant_rate_interval, overflow_lower_bound


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = ROOT / "artifacts/paper_b_baselines/residual_l0_20261123_v1/results.json"
SOURCE = ROOT / "doc/framework/论文B核心问题与数学方案.md"
SHARE = (Fraction(2, 5), Fraction(4, 5))
LIMITS = (130, 110, 65)
ARRIVALS = 60


def check(test, description):
    if not test:
        raise ArithmeticError(description)


def people(held, share, initial_queue):
    """Exact mass in target, adjacent area and upstream queue at three minutes."""
    released = ARRIVALS - held
    result = (105 + released * share, 70 + released * (1 - share), initial_queue + held)
    check(sum(result) == 105 + 70 + ARRIVALS + initial_queue, "Mass conservation failed")
    return result


def intervals(held, initial_queue):
    # Each ledger is affine in the share, so these extrema cover the closed continuum.
    endpoints = [people(held, share, initial_queue) for share in SHARE]
    return [(min(values), max(values)) for values in zip(*endpoints)]


def feasible_holds(initial_queue):
    return [n for n in range(ARRIVALS + 1)
            if all(upper <= limit for (_, upper), limit in zip(intervals(n, initial_queue), LIMITS))]


def paired_dwell():
    rows = []
    for outflow in (20, 50):
        baseline = 100 + ARRIVALS - outflow
        action = 100 + (ARRIVALS - 30) - outflow
        rows.append(dict(outflow=outflow, baseline=baseline, action=action, paired_change=action-baseline))
    changes = [r["paired_change"] for r in rows]
    baseline = [r["baseline"] for r in rows]
    independent_upper = max(r["action"] for r in rows) - min(baseline)
    check((min(baseline), max(baseline), min(changes), max(changes), independent_upper) ==
          (110, 140, -30, -30, 0), "B22 paired effects")
    return dict(rows=rows, baseline_span=max(baseline)-min(baseline),
                paired_change_bounds=[min(changes),max(changes)], unpaired_upper_change=independent_upper)


def destination_reversal():
    regions = intervals(0, 0)[:2]
    rows = []
    for share in (Fraction(1, 2), SHARE[1]):
        target, adjacent, upstream = people(15, share, 0)
        rows.append(dict(target_share=share, target=target, adjacent=adjacent, held_upstream=upstream,
                         within_both_region_limits=target <= LIMITS[0] and adjacent <= LIMITS[1]))
    check(regions == [(129,153), (82,106)] and
          [r["within_both_region_limits"] for r in rows] == [True, False], "B23/B24 reversal")
    return dict(baseline_region_bounds=regions, action_held=15, regional_limits=LIMITS[:2], rows=rows)


def robust_family():
    holds = feasible_holds(30)
    minimum = math.ceil(ARRIVALS - Fraction(LIMITS[0] - 105, SHARE[1]))
    maximum = min(ARRIVALS, LIMITS[2] - 30)
    check(holds == list(range(minimum, maximum+1)) == list(range(29,36)), "B25-B27 robust set")
    sample = intervals(32, 30)
    margins = [limit - upper for limit, (_, upper) in zip(LIMITS, sample)]
    check(margins == [Fraction(13,5),Fraction(116,5),3], "B27 margins")
    return dict(integer_candidates=[0,ARRIVALS], action_set=holds, total_people=265, limits=LIMITS,
                order=["target","adjacent","upstream"], example_held=32, example_bounds=sample,
                example_margins=margins, minimum_whole_person_headroom=list(map(math.floor,margins)),
                adjacent_excluded_holds={"28_target_upper":intervals(28,30)[0][1],
                                         "36_upstream_upper":intervals(36,30)[2][1]})


def conditional_queue():
    # The worst upper queue is attained in this rectangular family; test each integer upper
    # through capacity. Above capacity, even the no-hold upstream queue violates its limit.
    computed = {q:feasible_holds(q) for q in range(LIMITS[2]+2)}
    threshold = max(q for q, options in computed.items() if options)
    check(threshold == 36 and all(options == list(range(29, min(ARRIVALS,65-q)+1))
                                  for q, options in computed.items()), "B28 activation boundary")
    return dict(maximum_baseline_queue_for_common_action=threshold,
                queue_upper_to_actions={q:computed[q] for q in (30,36,37,42)},
                scope="A bound above 36 removes a uniform guarantee; each realized queue has its own feasible set.")


def rate_and_overflow():
    windows = []
    for seconds in (180, 240, 241, 300):
        predicted = constant_rate_interval(arrival_rate_s=70/60, initial_upper=40, queue_limit=100,
                                           downstream_max_rate_s=55/60, duration_s=seconds,
                                           continuously_supplied=True, receiving_unblocked=True, no_diversion=True)
        minimum = max(0, 70 - Fraction(60 * 60, seconds))
        check(predicted["feasible"] == (minimum <= 55) and math.isclose(predicted["min_rate_s"]*60, minimum)
              and math.isclose(predicted["max_rate_s"]*60, 55)
              and math.isclose(predicted["max_duration_s_at_max_rate"], 240), "B9-B11 rate window")
        windows.append(dict(seconds=seconds, required_min_per_min=minimum, maximum_per_min=55,
                            feasible=predicted["feasible"], max_duration_s=240))

    def certificate(arrival_lower_rate, horizon):
        times = range(horizon + 1)
        result = overflow_lower_bound(initial_lower=40, arrivals_lower=[arrival_lower_rate*t/60 for t in times],
                                      admissions_upper=[55*t/60 for t in times], diversions_upper=[0]*len(times),
                                      queue_limit=100)
        return {key:result[key] for key in ("certified_overflow","first_witness_s","peak_lower_bound")}

    short = certificate(70,240)
    full = certificate(70,300)
    ambiguous = certificate(50,300)
    check(not short["certified_overflow"] and math.isclose(short["peak_lower_bound"],100)
          and full["first_witness_s"] == 241 and math.isclose(full["peak_lower_bound"],115)
          and not ambiguous["certified_overflow"], "B12 one-sided elimination")
    return dict(rate_units="people/min", initial_queue=40, queue_limit=100, assumed_arrival_rate=70,
                receiving_limit=55, assumptions=["constant sustained rates","no downstream block","no diversion"],
                rate_windows=windows, exact_input_initial_lower=40,
                overflow_at_240s=short, overflow_at_300s=full,
                uncertain_arrivals_per_min=[50,70], uncertain_overflow_at_300s=ambiguous,
                safe_witness={"arrivals_per_min":50,"admissions_per_min":50,"queue_all_times":40},
                unsafe_witness={"arrivals_per_min":70,"admissions_per_min":55,"terminal_queue":115},
                bound_direction="Lower-bound initial queue and arrivals, upper-bound admissions and diversions.")


def evaluate():
    return dict(evidence="L0 analytic synthetic mass balances", horizon_s_for_B22_B28=180,
                population_scope="Analytical examples use the published active counts and no added background.",
                numeric_scope="Regional destination shares are continuous masses; held counts are integers.",
                framework_path=SOURCE.relative_to(ROOT).as_posix(),
                framework_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                result="pass", B22=paired_dwell(), B23_B24=destination_reversal(), B25_B27=robust_family(),
                B28=conditional_queue(), B9_B12=rate_and_overflow())


def json_number(value):
    if isinstance(value, Fraction):
        return value.numerator if value.denominator == 1 else float(value)
    raise TypeError(type(value).__name__)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    destination = parser.parse_args().output.resolve()
    result = evaluate()
    destination.parent.mkdir(exist_ok=True, parents=True)
    destination.write_text(json.dumps(result, default=json_number, indent=2, ensure_ascii=False)+"\n",
                           encoding="utf-8")
    print(f"Passed L0 analytical checks: {destination}")
