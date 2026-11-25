"""Staff a single reserve exit lane using only reports observable in the two halls."""
from dataclasses import dataclass


@dataclass(frozen=True)
class HallReport:
    observed_at: int
    available_at: int
    west: int
    east: int


def dispatch(action, now, cutoff, rules, reports):
    """Return a side for a single deployment, or wait for the next inspection."""
    if now < cutoff or action == "usual":
        return None
    if action in ("open_west", "open_east"):
        return action.split("_")[1]
    if action not in ("field_dispatch","sustained_dispatch"):
        raise ValueError(f"Unknown station action {action}")
    if (now - cutoff) % rules["inspection_period_s"]:
        return None
    report = next((r for r in reversed(reports) if r.observed_at <= r.available_at <= now), None)
    if report is None:
        return None
    if max(report.west, report.east) < rules["min_approach_people"]:
        return None
    if abs(report.west - report.east) >= rules["min_side_difference"]:
        return "west" if report.west > report.east else "east"
    if action == "sustained_dispatch":
        # Three consecutive operator inspections, including the present one.
        # Each report must have been observable at that inspection.
        period = rules["inspection_period_s"]
        checks = [now-2*period,now-period,now]
        if checks[0] >= cutoff:
            snapshots = [next((r for r in reversed(reports) if r.observed_at<=r.available_at<=t),None) for t in checks]
            if all(r and r.available_at==t and min(r.west,r.east)>=rules["min_approach_people"]
                   for t,r in zip(checks,snapshots)):
                return "west" if report.west>=report.east else "east"
    return None


def acceptable(candidate, baseline, limits):
    """Paired service and local-load screen for this experiment."""
    return (
        baseline["approach_person_s"] > 0
        and candidate["approach_person_s"] <= (1 - limits["min_relative_approach_person_s_gain"]) * baseline["approach_person_s"]
        and all(c <= b + limits["max_side_peak_increase_people"] for c, b in zip(candidate["peak"], baseline["peak"]))
        and all(c <= b + limits["max_stair_peak_increase_people"] for c, b in zip(candidate["stair_peak"], baseline["stair_peak"]))
        and candidate["completed"] >= baseline["completed"] - limits["max_completion_shortfall_people"]
    )
