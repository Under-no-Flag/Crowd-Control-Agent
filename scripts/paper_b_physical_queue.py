"""One-second conservation and free-flow point queues for the anonymous receiver hall.

The input is a proposed work-world configuration. No micro frames, observed future
arrivals, agent-specific positions, shuffle seeds or fitted residuals enter the
equations. The same time endpoints and loss definition are used as in the native
open-loop service-allocation experiment.
"""
import math
from collections import Counter

from run_paper_b_service_allocation import validate


def _nonnegative(values):
    if any(type(x) not in (int, float) or not math.isfinite(x) or x < 0 for x in values):
        raise ValueError("Counts, rates and durations must be finite nonnegative numbers")


def constant_rate_interval(*, arrival_rate_s, initial_upper, queue_limit, downstream_max_rate_s,
                           duration_s, continuously_supplied, receiving_unblocked, no_diversion):
    """B9–B11 for a constant inflow, a sustained actual service rate and a single gate.

    An empty interval describes the specified worst-initial-condition guarantee.
    None for maximum duration on an applicable result means unbounded.
    """
    _nonnegative([arrival_rate_s, initial_upper, queue_limit, downstream_max_rate_s, duration_s])
    if duration_s <= 0:
        raise ValueError("A rate interval requires a positive duration")
    assumptions = [continuously_supplied, receiving_unblocked, no_diversion]
    if any(type(x) is not bool for x in assumptions):
        raise ValueError("Explicit true/false values are required for the constant-flow assumptions")
    if not all(assumptions) or initial_upper > queue_limit:
        return dict(applicable=False, feasible=None, min_rate_s=None, max_rate_s=None,
                    max_duration_s_at_max_rate=None)
    spare = queue_limit - initial_upper
    # c is the realized rate. No control can sustain c > lambda under B9.
    upper = min(arrival_rate_s, downstream_max_rate_s)
    lower = max(0.0, arrival_rate_s - spare / duration_s)
    # Rates converted from persons/minute can straddle equality by one ulp.
    if lower > upper and lower - upper <= 2 * max(math.ulp(lower), math.ulp(upper)):
        lower = upper
    duration_limit = spare / (arrival_rate_s - upper) if upper < arrival_rate_s else None
    return dict(applicable=True, feasible=lower <= upper, min_rate_s=lower, max_rate_s=upper,
                max_duration_s_at_max_rate=duration_limit)


def overflow_lower_bound(*, initial_lower, arrivals_lower, admissions_upper, diversions_upper, queue_limit):
    """B12 one-sided certificate at integer seconds, including the initial frame.

    Inputs must be valid simultaneous cumulative bounds at the *physical queue*
    for the same scenario/action. Predicted means and upstream requests still
    walking towards this queue are not valid arrival lower bounds.
    """
    _nonnegative([initial_lower, queue_limit])
    streams = [list(v) for v in (arrivals_lower, admissions_upper, diversions_upper)]
    if not streams[0] or len({len(v) for v in streams}) != 1:
        raise ValueError("Cumulative bounds must share a nonempty one-second time axis")
    for series in streams:
        _nonnegative(series)
        if series[0] != 0 or any(a > b for a, b in zip(series, series[1:])):
            raise ValueError("Cumulative bounds must start at zero and be nondecreasing")
    lower = []
    first = None
    for t, (arrived, served, diverted) in enumerate(zip(*streams)):
        operands = (initial_lower, arrived, -served, -diverted)
        if all(type(x) is int for x in operands):
            q = sum(operands)
            margin = 0
        else:
            q = math.fsum(operands)
            margin = 2 * max(math.ulp(x) for x in (*operands, queue_limit))
        lower.append(max(0, q))
        if first is None and q - queue_limit > margin:
            first = t
    return dict(certified_overflow=first is not None, first_witness_s=first,
                peak_lower_bound=max(lower), lower_bounds=lower)


def predict_queue(cfg, world, action, *, free_speed_m_s=1.25, horizon_s=None, return_frames=False):
    """Return the right-endpoint pending-person integral and directional peak excesses.

    Geometry follows paper_b_service_allocation_sdk.run. A requested internal
    cohort is spread uniformly over the initial grid rows (the simple S0 prior);
    expected mass is tracked exactly in units of 1/grid_rows persons. Walking
    times use straight-line distance along z to the full-width receiver strip
    and from its near edge to the portal centre. All speeds are metres/second.
    The frozen free speed is a coarse-model parameter, independent of SDK speeds.
    """
    validate(cfg)
    world = str(world)
    if cfg.get("service_location", "origin") != "receiver":
        raise ValueError("This point queue requires service at the receiving strip")
    if "delayed_feedback" in cfg or cfg.get("queue_feedback_measure") == action:
        raise ValueError("This predictor takes a fixed open-loop action")
    if world not in cfg["world_requests_per_s"] or action not in cfg["admission_capacity_per_s"]:
        raise ValueError("Unknown work world or action")
    if type(free_speed_m_s) not in (int, float) or not math.isfinite(free_speed_m_s) or free_speed_m_s <= 0:
        raise ValueError("Free walking speed must be a finite positive number in m/s")
    horizon = cfg["evaluation_s"] if horizon_s is None else horizon_s
    if type(horizon) != int or horizon < 1:
        raise ValueError("Horizon must be a positive integer number of seconds")

    rows = cfg["grid_rows"]
    spacing = cfg["grid_spacing_m"]
    strip = cfg["receiver_strip_depth_m"]
    if type(rows) != int or rows < 1 or not math.isfinite(spacing) or spacing <= 0:
        raise ValueError("The initial grid must have positive rows and spacing")
    portal = rows * spacing / 2 + 15
    if not math.isfinite(strip) or not 0 < strip < portal:
        raise ValueError("Receiver strip must lie in its own half of the hall")
    strip_edge = portal - strip

    # Native internal requests start before a step; arriving walkers join the
    # physical queue after that step and cannot be admitted until the next one.
    def travel_steps(distance):
        return max(1, math.ceil(max(0, distance) / free_speed_m_s))

    approach_lags = Counter(travel_steps(strip_edge - (i - (rows - 1) / 2) * spacing)
                            for i in range(rows))
    # External walkers are instantiated after the step, opposite the receiver.
    external_walk = travel_steps(strip_edge + portal - 8)
    exit_walk = travel_steps(strip)
    cutoff = cfg["cutoff_s"]
    end = cutoff + horizon
    warm = cfg.get("history_rates_per_side")
    if warm is None:
        warm = [cfg.get("history_requests_per_side_s", 0)] * (cutoff - 1)
    start = cfg.get("remaining_dwell_s", {}).get(world, 0)
    request_end = start + cfg["internal_request_window_s"]
    rates = cfg["world_requests_per_s"][world]
    capacities = cfg["admission_capacity_per_s"]
    delivery = cfg.get("extra_service_interval_by_world", {}).get(world, 1)
    external_rate = cfg["external_people_per_direction_per_s"]

    arrivals = [[0, 0] for _ in range(end + 1)]
    completions = [[0, 0] for _ in range(end + 1)]
    issued = [0, 0]
    admitted = [0, 0]
    completed = [0, 0]
    queues = [0, 0]
    peaks = [0, 0]
    pending_integral = 0
    frames = []
    for t in range(end):
        second = t + 1
        offset = t - cutoff
        internal = (0, 0)
        if 1 <= t < cutoff:
            internal = (warm[t - 1], warm[t - 1])
        elif start <= offset < request_end:
            internal = rates
        external = external_rate if 0 <= offset < cfg["external_arrival_window_s"] else 0
        for lag, multiplicity in approach_lags.items():
            arrival_time = t + lag
            if arrival_time <= end:
                for side in (0, 1):
                    arrivals[arrival_time][side] += internal[side] * multiplicity
        external_time = second + external_walk
        if external_time <= end:
            for side in (0, 1):
                arrivals[external_time][side] += external * rows

        applied = action if offset >= 0 and offset % delivery == 0 else "baseline"
        for side, slots in enumerate(capacities[applied]):
            issued[side] += (internal[side] + external) * rows
            served = min(queues[side], slots * rows)
            queues[side] += arrivals[second][side] - served
            admitted[side] += served
            if t + exit_walk <= end:
                completions[t + exit_walk][side] += served
            completed[side] += completions[second][side]

        if second < cutoff:
            continue
        pending = sum(issued) - sum(completed)
        if second > cutoff:
            pending_integral += pending
            peaks = [max(x, q) for x, q in zip(peaks, queues)]
        if return_frames:
            approaching = [issued[i] - queues[i] - admitted[i] for i in (0, 1)]
            walking = [admitted[i] - completed[i] for i in (0, 1)]
            frames.append(dict(second=second, queues=[q / rows for q in queues],
                               requests=[q / rows for q in issued], admitted=[q / rows for q in admitted],
                               completed=[q / rows for q in completed], approaching=[q / rows for q in approaching],
                               walking=[q / rows for q in walking], pending=pending / rows))
    result = dict(J=pending_integral / rows, peaks=[x / rows for x in peaks],
                  g=[x / rows - cfg["queue_limit_per_direction_people"] for x in peaks],
                  pending=(sum(issued) - sum(completed)) / rows,
                  free_speed_m_s=free_speed_m_s, horizon_s=horizon)
    if return_frames:
        result["frames"] = frames
    return result
