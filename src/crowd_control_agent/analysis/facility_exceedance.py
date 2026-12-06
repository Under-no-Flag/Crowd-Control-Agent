"""Time-resolved facility findings from uniform native measurement grids."""

import numpy as np


def facility_record(facility, metric, values, threshold, qualified, *, first_sample_s,
                    fps, control_start_s, control_duration_s, grid_complete=True, below=False):
    """Reduce qualifying episodes, counting overlapping cells only once per frame."""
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
    index = np.unravel_index(np.argmax(np.where(qualified, difference, -np.inf)
                                      if qualified.any() else difference), values.shape)
    return {"facility": facility, "metric": metric, "value": float(values[index]),
            "threshold": float(limits[index]), "exceedance": bool(ticks.any()), "first_exceed_s": first,
            "max_continuous_s": float(lengths.max() / fps) if lengths.size else 0.0,
            "cumulative_s": float(ticks.sum() / fps), "phase": phase, "grid_complete": bool(grid_complete)}
