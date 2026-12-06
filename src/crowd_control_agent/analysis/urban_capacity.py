"""Measure ordered flow at registered sections of an urban pedestrian model."""

from dataclasses import asdict, dataclass
from math import atan2, degrees, isclose, isfinite

import numpy as np
from shapely.geometry import LineString, Polygon

from ..simulation.urban_control_geometry import footprint
from ..simulation.urban_geometry import Street


@dataclass(frozen=True)
class Section:
    link: str
    center_xy: tuple[float, float]
    axis_xy: tuple[float, float]
    width_m: float
    slope_degrees: float
    grade_factor: float


def section_for(edge, nodes, piece, fraction, grade_factor):
    street = Street(edge, nodes)
    if not 0 < fraction < 1 or not 0 < grade_factor <= 1:
        raise ValueError(f"Invalid capacity section for {street.id}")
    chainage = fraction * street.length
    a, b = (p[:2] for p in street.section(chainage, public=False))
    line = LineString([a, b])
    shape = footprint(piece["geometry"])
    # Native vertices are rounded to six decimal places.
    if not shape.buffer(1e-5).covers(line):
        raise ValueError(f"Capacity section is outside the native ramp: {street.id}")
    center = tuple((i + j) / 2 for i, j in zip(a, b, strict=True))
    grade = degrees(atan2(abs(street.end[2] - street.start[2]), street.length))
    return Section(street.id, center, (street.ux, street.uy), street.width(chainage), grade, grade_factor)


def queue_area(piece, boundary):
    floor = footprint(piece["geometry"])
    area = floor.intersection(Polygon(boundary["polygon"])).area
    line = LineString(boundary["spillback_line"])
    if (area <= 0 or not isclose(area, boundary["walkable_area_m2"], abs_tol=5e-5)
            or floor.intersection(line).length <= 0):
        raise ValueError("Queue storage area or spillback line differs from the native floor")
    return boundary["walkable_area_m2"]


def crossing_counts(samples, section, cut, end):
    """Count both directions at the same finite section at native frame cadence."""
    counts = np.zeros((2, end - cut), dtype=int)
    if samples.empty:
        return counts
    ordered = samples.sort_values(["roster_index", "frame"])
    ids = ordered["roster_index"].to_numpy()
    frame = ordered["frame"].to_numpy()
    x = ordered["x_m"].to_numpy() - section.center_xy[0]
    y = ordered["y_m"].to_numpy() - section.center_xy[1]
    ux, uy = section.axis_xy
    longitudinal = ux * x + uy * y
    lateral = -uy * x + ux * y
    same_person = ids[:-1] == ids[1:]
    if (same_person & (frame[:-1] == frame[1:])).any():
        raise ValueError(f"Duplicate section observation on {section.link}")
    eligible = same_person & (frame[1:] == frame[:-1] + 1) & (frame[1:] > cut) & (frame[1:] <= end)
    forward = (longitudinal[:-1] < 0) & (longitudinal[1:] >= 0)
    backward = (longitudinal[:-1] >= 0) & (longitudinal[1:] < 0)
    # Assign a point on the line to the same side in both directions.
    for direction, travel in enumerate((forward, backward)):
        rows = np.flatnonzero(eligible & travel)
        fraction = -longitudinal[rows] / (longitudinal[rows + 1] - longitudinal[rows])
        crossing_y = lateral[rows] + fraction * (lateral[rows + 1] - lateral[rows])
        on_line = np.abs(crossing_y) <= section.width_m / 2 + .001
        counts[direction] = np.bincount(frame[rows[on_line] + 1] - cut - 1, minlength=end - cut)
    return counts


def flow_redline(counts, section, cut, fps, seconds, one_way, balanced, scales=(1.0,), *, facility_context=None):
    """Evaluate full rolling windows (right minus window, right], with no pre-issue load."""
    ticks = seconds * fps
    if (type(seconds) is not int or type(fps) is not int or ticks < 1
            or counts.shape[0] != 2 or counts.shape[1] < ticks or (counts < 0).any()
            or not 0 < balanced <= one_way or not all(isfinite(v) and v > 0 for v in scales)):
        raise ValueError(f"Invalid rolling capacity inputs for {section.link}")
    totals = np.cumsum(np.pad(counts, ((0, 0), (1, 0))), axis=1)
    forward, backward = totals[:, ticks:] - totals[:, :-ticks]
    people = forward + backward
    two_way = np.divide(2 * np.minimum(forward, backward), people,
                        out=np.zeros(people.size), where=people > 0)
    nominal = section.width_m * section.grade_factor * (one_way - (one_way - balanced) * two_way)
    rate = people * 60 / seconds

    def at(index):
        right = (cut + ticks + index) / fps
        return {"from_s": right - seconds, "through_s": right, "people_min": float(rate[index]),
                "south_to_north": int(forward[index]), "north_to_south": int(backward[index]),
                "nominal_people_min": float(nominal[index])}

    findings = {}
    for scale in scales:
        cap = nominal * scale
        extra = rate - cap
        exceeds = extra > 1e-9
        worst = None
        if exceeds.any():
            severity = 100 * extra / cap
            i = int(severity.argmax())
            ends = np.flatnonzero(np.diff(np.r_[False, exceeds, False]))
            j = (int(np.searchsorted(ends, i, side="right")) - 1)
            start, stop = ends[j:j+2]
            worst = {"location": section.link, "unit": "people/min", "extra": float(extra[i]),
                     "pct": float(severity[i]), "start_s": (cut + ticks + int(start)) / fps,
                     "duration_s": (int(stop) - int(start)) / fps}
            worst.update(window=at(i), limit_people_min=float(cap[i]))
        findings[str(scale)] = {"exceeds": bool(exceeds.any()), "worst_event": worst}
        if facility_context is not None and scale == 1.0:
            from .facility_exceedance import facility_record

            findings[str(scale)]["facility_summary"] = facility_record(
                section.link, "rolling_flow_people_min", rate, cap, exceeds,
                first_sample_s=(cut+ticks)/fps, fps=fps, **facility_context)
    return {**asdict(section), "window_s": seconds, "peak_window": at(int(rate.argmax())),
            "crossings_after_issue": [int(value) for value in counts.sum(axis=1)], "thresholds": findings}


def native_loads(folder, job, receipt, sections, zone, settings):
    """Read shared trajectories once for cross-sections and physical queue storage."""
    import pandas as pd

    from ..evaluation.urban_gate2_replay import _queue_codes, persistent, timing

    cut, end, fps = (job[k] for k in ("issue_frame", "duration_frames", "fps"))
    domain, outside, _, _ = timing(folder, job, receipt)
    rows = ("frame", "roster_index", "object", "x_m", "y_m", "flow", "zone", "activity", "speed_m_s")
    routes = {"route_" + name: [] for name in sections}
    queue_state = np.zeros((len(job["roster"]), end - cut), dtype=np.uint8)
    controlled = np.zeros(queue_state.shape, dtype=bool)
    occupancy = np.zeros(end - cut, dtype=int)
    for chunk in pd.read_csv(folder / "trajectories.csv.gz", usecols=rows, chunksize=250_000):
        chunk = chunk[chunk["frame"] >= cut]
        local = chunk[chunk["object"].isin(routes)]
        for surface, samples in local.groupby("object", sort=False):
            routes[surface].append(samples[["frame", "roster_index", "x_m", "y_m"]])
        post = chunk[chunk["frame"] > cut]
        ticks = post["frame"].to_numpy() - cut - 1
        if ticks.size and ticks.max() >= end - cut:
            raise ValueError(f"Native trajectory extends beyond the enrolled horizon: {folder}")
        occupancy += np.bincount(ticks, minlength=end - cut)
        moving = post["activity"] != "voluntary_dwell"
        stopped = post["activity"] == "controlled_queue"
        waiting = post[moving & (stopped | (post["speed_m_s"] < zone["low_speed_m_s"]))]
        people = waiting["roster_index"].to_numpy()
        frames = waiting["frame"].to_numpy() - cut - 1
        inputs = [waiting[k].to_numpy() for k in ("object", "x_m", "y_m", "flow", "zone")]
        codes = _queue_codes(*inputs, job["control_layout"], settings)
        queue_state[people, frames] = codes
        controlled[people, frames] = waiting["activity"].to_numpy() == "controlled_queue"
    if not np.array_equal(occupancy, domain):
        raise ValueError(f"Cross-section trajectory does not reconcile with the native ledger: {folder}")
    eligible = persistent(queue_state > 0, settings["queue_confirmation_s"] * fps) | controlled
    counts = {}
    for name, section in sections.items():
        parts = routes["route_" + name]
        samples = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()
        counts[name] = crossing_counts(samples, section, cut, end)
    return counts, eligible, queue_state, outside[0]
