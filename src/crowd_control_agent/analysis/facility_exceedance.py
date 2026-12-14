"""Time-resolved facility findings from uniform native measurement grids."""

from math import isfinite
from numbers import Real

import numpy as np


_SUSTAINED = frozenset(("density_people_m2", "low_speed_m_s", "spillback_people"))
_DURATION_GUARD = 1e-4


def _finite_number(value):
    return isinstance(value, Real) and not isinstance(value, bool) and isfinite(value)


def signed_facility_margins(facility_summaries, *, duration_thresholds, legacy_margin=None):
    """Return the worst dimensionless margin and each facility/metric channel.

    Use the sealed episode flag, not a new classification from a peak. A safe
    archive row may store zero *qualified* seconds despite a short raw spike.
    An incomplete, nonviolating grid carries only near-boundary slack, not a
    new safety verdict. Keys are `facility::metric` (one per measurement).
    """
    from ..evaluation.urban_oracle_v2 import validate_facility_exceedance_summary

    records = tuple(facility_summaries)
    validate_facility_exceedance_summary(records)
    margins = {}
    for row in records:
        metric = row["metric"]
        key = f"{row['facility']}::{metric}"
        limit, value = row["threshold"], row["value"]
        if key in margins or limit <= 0:
            raise ValueError(f"Duplicate facility channel or nonpositive threshold: {key}")
        exceeded = bool(row["exceedance"])
        intensity = ((limit - value) if metric == "low_speed_m_s" else (value - limit)) / limit
        # B3 seals measured peak durations directly in seconds. At exact
        # duration equality the episode flag determines qualification.
        if metric in ("rolling_flow_people_min", "rolling_flow_people_min_m", "rolling_flow",
                      "occupancy_people", "outside_pending_people",
                      "density_duration_s", "low_speed_duration_s"):
            margin = max(intensity, 1e-6) if exceeded else min(intensity, 0.)
        elif metric in _SUSTAINED:
            duration = duration_thresholds.get(metric)
            if not _finite_number(duration) or duration <= 0:
                raise ValueError(f"Require a positive frozen duration threshold for {metric}")
            seconds = row["max_continuous_s"]
            duration_margin = (seconds - duration) / duration
            if exceeded:
                margin = max(duration_margin, intensity, _DURATION_GUARD)
            elif seconds > 0:
                margin = min(duration_margin, -_DURATION_GUARD)
            else:
                # Safe intensity: from a full threshold of slack to no slack.
                margin = -.5 + .5 * max(-1., min(intensity, 0.))
        else:
            raise ValueError(f"Unknown facility safety metric: {metric}")
        if not row["grid_complete"] and not exceeded:
            margin = max(margin, -_DURATION_GUARD)
        if not isfinite(margin):
            raise ValueError(f"Nonfinite relative safety margin: {key}")
        margins[key] = float(margin)
    if not margins:
        raise ValueError("Missing facility safety summaries")
    overall = max(margins.values())
    # Fail even under python -O; the sealed label is never rewritten.
    if legacy_margin is not None and (not _finite_number(legacy_margin)
                                      or (overall <= 0) != (legacy_margin <= 0)):
        raise ValueError(f"Signed/legacy safety sign mismatch: {overall} vs {legacy_margin}")
    return overall, margins


def facility_record(facility, metric, values, threshold, qualified, *, first_sample_s,
                    fps, control_start_s, control_duration_s, grid_complete=True, below=False,
                    relative_peak=False):
    """Reduce qualifying episodes, counting overlapping cells only once per frame.

    Use relative_peak for Table 5-3 WES, especially with a different mixing
    limit in each rolling window. Default retains legacy archive semantics.
    """
    values = np.asarray(values)
    qualified = np.asarray(qualified, dtype=bool)
    ticks = qualified if qualified.ndim == 1 else qualified.any(axis=0)
    edges = np.flatnonzero(np.diff(np.r_[False, ticks, False]))
    lengths = edges[1::2] - edges[::2]
    first = float(first_sample_s + edges[0] / fps) if ticks.any() else None
    phase = ("none" if first is None else "pre_control" if first < control_start_s
             else "during_control" if first < control_start_s + control_duration_s else "post_control")
    # Report the most adverse measured value, paired with its local threshold.
    limits = np.broadcast_to(threshold, values.shape)
    difference = limits - values if below else values - limits
    if relative_peak and (not np.all(np.isfinite(limits)) or np.any(limits <= 0)):
        raise ValueError("Relative peak requires positive finite thresholds")
    severity = difference / limits if relative_peak else difference
    index = np.unravel_index(np.argmax(np.where(qualified, severity, -np.inf)
                                      if qualified.any() else severity), values.shape)
    record = {"facility": facility, "metric": metric, "value": float(values[index]),
              "threshold": float(limits[index]), "exceedance": bool(ticks.any()), "first_exceed_s": first,
              "max_continuous_s": float(lengths.max() / fps) if lengths.size else 0.0,
              "cumulative_s": float(ticks.sum() / fps), "phase": phase, "grid_complete": bool(grid_complete)}
    if relative_peak:
        record["below"] = bool(below)
    return record
