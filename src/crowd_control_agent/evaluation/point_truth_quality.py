"""Quality-only checks for sealed, paired point-truth observations.

Incomplete initialization invalidates an entire history's reference decision,
not just the affected arm. These checks do not change pedestrian inputs or
generate a label for an unobserved compatibility pool.
"""
from math import isfinite


def assess_point_quality(groups, actions):
    if (len(groups) != 5 or len({g["seed"] for g in groups}) != 5
            or len({g["history"] for g in groups}) != 1
            or len({g["roster_sha256"] for g in groups}) != 1
            or any(g.get("paired_preissue") is not True or set(g["actions"]) != set(actions) for g in groups)):
        raise ValueError("Point-truth quality requires five complete paired orders of one history")
    reasons = set()
    for group in groups:
        for row in group["actions"].values():
            count = row.get("initial_residents_unplaced_at_issue")
            if count is None:
                reasons.add("initialization_unverified")
            elif type(count) is not int or count < 0:
                raise ValueError("Invalid initialization accounting count")
            elif count:
                reasons.add("initialization_unplaced")

            safety = row.get("safety")
            if not isinstance(safety, dict) or type(safety.get("complete")) is not bool or "worst" not in safety:
                reasons.add("incomplete_safety")
            else:
                known_safe = False if safety["worst"] is not None else True if safety["complete"] else None
                if "space_safe" in row and row["space_safe"] is not known_safe:
                    raise ValueError("Inconsistent sealed safety flag")
                if known_safe is None:
                    reasons.add("incomplete_safety")

            cost = row.get("J_person_s")
            if cost is None:
                reasons.add("incomplete_cost")
            elif type(cost) not in (int, float) or not isfinite(cost) or cost < 0:
                raise ValueError("Invalid reference cost")
            if type(row.get("physical_effect")) is not bool:
                reasons.add("unknown_physical_effect")

    return {"point_truth_admissible": not reasons,
            "initialization_complete": not {"initialization_unverified", "initialization_unplaced"}.intersection(reasons),
            "reasons": sorted(reasons), "full_pool_label_eligible": False}


def mask_reference_options(options, actions, quality):
    """Withhold reference facts on invalid input, preserving diagnostic results separately."""
    if quality["point_truth_admissible"]:
        return options
    return {arm: {"safety": {"complete": False, "worst": None}, "violated_orders": None,
                  "unknown_orders": 5, "cost": None, "space_safe": None, "effective_orders": None}
            for arm in actions}
