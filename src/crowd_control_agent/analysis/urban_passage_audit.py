"""Reconstruct branch admissions and completed crossings from native transitions."""

import csv
from collections import defaultdict, deque

from .gate1_trajectory_review import source_ledger


ROUTES = ("main_slope", "western_bypass", "eastern_bypass")
DIRECTIONS = ("south_to_north", "north_to_south")


def peak_per_minute(frames, fps, seconds):
    recent = deque()
    peak = 0
    for frame in frames:
        recent.append(frame)
        while recent[0] <= frame - fps * seconds:
            recent.popleft()
        peak = max(peak, len(recent))
    return peak * 60 / seconds


def completed_crossings(folder, job, geometry):
    endpoints = {f"route_{edge['id']}": (f"floor_{edge['a']}", f"floor_{edge['b']}")
                 for edge in geometry["links"] if edge["id"] in ROUTES}
    if set(endpoints) != {"route_" + route for route in ROUTES}:
        raise ValueError("The registered slope-and-bypass topology is incomplete")
    entries, crossings = {}, defaultdict(list)
    return_to_entrance = defaultdict(int)
    cut = job["issue_frame"]
    with (folder/"events.csv").open(newline="", encoding="utf8") as stream:
        for row in csv.DictReader(stream):
            if row["event"] != "transition":
                continue
            person = int(row["roster_index"])
            before, after = row["from"], row["to"]
            if after in endpoints:
                if before not in endpoints[after]:
                    raise ValueError(f"Unregistered link access {before} to {after}")
                entries[person, after] = before
            if before not in endpoints:
                continue
            origin = entries.pop((person, before), None)
            if origin is None or after not in endpoints[before]:
                raise ValueError(f"Missing or unregistered link transition at {before}")
            frame = int(row["frame"])
            if frame <= cut:
                continue
            if after == origin:
                return_to_entrance[before] += 1
                continue
            direction = DIRECTIONS[endpoints[before].index(origin)]
            crossings[before, direction].append(frame)
    result = {}
    for route in endpoints:
        by_direction = {direction: sorted(crossings[route, direction]) for direction in DIRECTIONS}
        total = sorted(frame for frames in by_direction.values() for frame in frames)
        groups = {**by_direction, "both_directions": total}
        result[route.removeprefix("route_")] = {
            direction: {"through_crossings": len(frames), "peak_30s_people_min": peak_per_minute(frames, job["fps"], 30),
                        "peak_60s_people_min": peak_per_minute(frames, job["fps"], 60)}
            for direction, frames in groups.items()}
        result[route.removeprefix("route_")]["returned_to_entry"] = return_to_entrance[route]
    return result


def audit_branch(folder, job, receipt, geometry):
    waiting = {}
    for origin in sorted({row["origin"] for row in job["roster"]}):
        admitted, departed, stat = source_ledger(folder, origin)
        waiting[origin] = {**stat, "native_admissions": len(admitted), "completed_journeys": len(departed)}
    return {"upstream_sources_during_control": waiting, "observed_through_crossings": completed_crossings(folder, job, geometry),
            "total_upstream_delay_person_s": receipt["outside_wait_person_seconds"],
            "overall_native_clearance": receipt["departed"] == receipt["desired_arrivals"]}
