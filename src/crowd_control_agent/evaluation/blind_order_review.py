"""Staged review of non-spatial outcome tables, with the cohort kept in the denominator."""

from collections import Counter
from math import isfinite
import re

from ..provenance import digest
from .single_scene_bank import ACTIONS, QUALITY, REGIMES, fields, require
from .urban_oracle import _classify, classify_history


WORLDS = 96
CELLS = WORLDS * len(ACTIONS)
ORDER_QUALITY = (*QUALITY, "safety_complete", "cost_complete", "actuation_audited")


def checksum(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def make_cohort(release, intake, release_sha):
    rows = release["reference_histories"]
    evidence = {r["id"]: r for r in intake["history_evidence"]}
    require(intake["release_sha256"] == release_sha
            and len(evidence) == len(intake["history_evidence"]) == len(rows)
            and {r["id"] for r in rows} == set(evidence), "Intake and registration differ")
    candidates = {}
    used = set()
    for row in rows:
        item = evidence[row["id"]]
        require(item["split"] == row["split"] and item["members"] == WORLDS
                and item["ready_for_certification"] is True and item["reference_covered"] is True,
                "Missing accepted reference pool")
        streams = row["streams"]
        seeds = [s for stream in streams.values() for s in stream]
        require(len(seeds) == len(set(seeds)) and not used.intersection(seeds)
                and len(streams["certification"]) == 5, "Invalid or overlapping registered orders")
        used.update(seeds)
        case = digest([release_sha, item["id"], item["pool_members_sha256"]])
        candidates[case] = {"split": row["split"], "orders": [digest([case, s]) for s in streams["certification"]]}
    return dict(sorted(candidates.items()))


def check_design(design, cases, expected_hurdles):
    """Bind centre, independently verified subsets and blinded row/column order before scores."""
    fields(design, ("hurdles", "cases"), "Invalid blinded review design")
    hurdles = design["hurdles"]
    fields(hurdles, ACTIONS, "Missing anonymous policy column")
    require(all(type(x) in (int, float) and isfinite(x) for x in hurdles.values()) and hurdles[ACTIONS[0]] == 0
            and sorted(hurdles.values()) == sorted(expected_hurdles), "Changed registered cost hurdles")
    fields(design["cases"], cases, "Blinded design does not cover the frozen cohort")
    for case in design["cases"].values():
        fields(case, ("index_sha256", "centre", "verification"), "Invalid blinded case design")
        require(checksum(case["index_sha256"]) and type(case["centre"]) is int and 0 <= case["centre"] < WORLDS,
                "Invalid blind index commitment or centre")
        verification = case["verification"]
        require(isinstance(verification, dict) and set(verification) <= set(ACTIONS[1:]), "Invalid field-check arms")
        for members in verification.values():
            require(isinstance(members, list) and all(type(w) is int and 0 <= w < WORLDS for w in members)
                    and len(set(members)) == len(members), "Invalid predeclared field-check subset")


def decode(row, design, case):
    """Require a complete order or an explicit quality rejection. Preserve missingness."""
    fields(row, ("case", "order", "index_sha256", "source_sha256", "quality", "scores"), "Invalid score-table fields")
    require(row["order"] in case["orders"] and row["index_sha256"] == design["index_sha256"]
            and checksum(row["source_sha256"]), "Unregistered order, blind index, or source digest")
    fields(row["quality"], ORDER_QUALITY, "Missing panel quality evidence")
    require(all(type(x) is bool for x in row["quality"].values()), "Invalid quality flag")
    if not all(row["quality"].values()):
        require(row["scores"] is None, "Keep quality-rejected panel scores missing")
        return None
    scores = row["scores"]
    require(isinstance(scores, list) and len(scores) == WORLDS, "Expected 96 blinded state rows")
    panel = {}
    for w, values in enumerate(scores):
        require(isinstance(values, list) and len(values) == len(ACTIONS), "Expected six paired scores per state")
        arms = {}
        for arm, value in zip(ACTIONS, values, strict=True):
            require(isinstance(value, list) and len(value) == 3
                    and all(type(x) in (float, int) and isfinite(x) for x in value[:2])
                    and value[1] >= 0 and type(value[2]) is bool, "Invalid safety margin, cost or effect")
            arms[arm] = {"margin": value[0], "J": value[1], "effective": value[2]}
        panel[w] = arms
    return panel


def review(cases, design, rows):
    orders = {c: {} for c in cases}
    sources = set()
    require(design is not None or not rows, "Missing predeclared review design")
    for row in rows:
        require(isinstance(row, dict) and all(checksum(row.get(k)) for k in ("case", "order", "source_sha256")),
                "Missing blinded score identity or source digest")
        key, order = row["case"], row["order"]
        require(key in cases and order not in orders[key] and row["source_sha256"] not in sources,
                "Unexpected case or duplicate order/source")
        orders[key][order] = decode(row, design["cases"][key], cases[key])
        sources.add(row["source_sha256"])

    labels = {}
    rejected = 0
    for key, case in cases.items():
        first = case["orders"][0]
        if first not in orders[key]:
            continue
        if orders[key][first] is None:
            rejected += 1
            continue
        rule = design["cases"][key]
        labels[key] = _classify(orders[key][first], ACTIONS, design["hurdles"], rule["centre"], rule["verification"])["regime"]
    completed = len(labels) + rejected
    counts = Counter(labels.values())
    followup_allowed = completed == len(cases) and all(counts[r] for r in REGIMES)
    remaining_orders = len(rows) - completed
    require(followup_allowed or not remaining_orders, "Later orders supplied before five-class first-order coverage")
    stable, unstable, rejected_reviews = Counter(), 0, 0
    for key, group in orders.items():
        if len(group) != 5:
            continue
        if any(panel is None for panel in group.values()):
            rejected_reviews += 1
            continue
        rule = design["cases"][key]
        paired = {w: {a: {o: p[w][a] for o, p in group.items()} for a in ACTIONS} for w in range(WORLDS)}
        full = classify_history(paired, ACTIONS, design["hurdles"], rule["centre"], rule["verification"], cases[key]["orders"])
        if full["regime_stable"] and full["regime"] == labels[key]:
            stable[full["regime"]] += 1
        else:
            unstable += 1

    return {
        "candidate_count": len(cases),
        "expected_first_order_cells": len(cases) * CELLS,
        "first_order_scored_cells": len(labels) * CELLS,
        "first_order_pending_histories": len(cases) - completed,
        "first_order_quality_rejections": rejected,
        "first_order_unclassified": counts[None],
        "provisional_by_regime": {r: counts[r] for r in REGIMES},
        "followup_allowed": followup_allowed,
        "followup_orders_received": remaining_orders,
        "stable_after_five_orders": {r: stable[r] for r in REGIMES},
        "unstable_or_unclassified_after_five_orders": unstable,
        "quality_rejected_after_five_orders": rejected_reviews,
        "formal_benchmark_allowed": False,
    }
