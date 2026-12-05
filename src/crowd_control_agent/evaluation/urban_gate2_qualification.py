"""Qualify urban control mechanisms under the registered capacity thresholds."""

from pathlib import Path

from ..analysis import urban_capacity
from ..experiments.urban_bank import require
from ..experiments.urban_native_controls import verify_pilot
from ..orchestration.native_capacity import THREADS
from ..provenance import read, sha
from . import open_scene_metric_replay as replay
from . import open_scene_metrics as metrics


def assess_panel(name, past, measured, hurdles):
    """Find effective positive cases, reversals and observable risk transfer."""
    positives, pairs, transfers = [], [], []
    for world, rows in measured.items():
        reference = past["worlds"][world]
        if reference["forecast_outside_band"] or reference["initial_residents_unplaced_at_issue"]:
            continue
        baseline = rows["u0"]
        a_breach = bool(baseline["A_events"]) or any(overload(baseline, route) for route in baseline["sections"])
        for arm, controlled in rows.items():
            if arm == "u0" or controlled["effective"] is not True or controlled["unserved_at_end"]:
                continue
            old, new = reference["actions"]["u0"], reference["actions"][arm]
            saving = baseline["cost_person_s"] - controlled["cost_person_s"]
            slowdown = old["congestion_slowdown_person_s"] - new["congestion_slowdown_person_s"]
            if controlled["space_safe"] is True and (a_breach or min(saving, slowdown) > hurdles[arm]):
                positives.append({"panel": name, "world": world, "action": arm, "seed": controlled["seed"],
                                  "roster_sha256": controlled["roster_sha256"], "clears_baseline_A_event": a_breach,
                                  "net_saving_person_s": saving, "slowdown_reduction_person_s": slowdown})
            changes = {route: peak(controlled, route) - peak(baseline, route) for route in baseline["sections"]}
            b_wait = controlled["B_wait_person_s"] - baseline["B_wait_person_s"]
            if changes["main_slope"] < 0 and (b_wait > 0 or max(changes.values()) > 0):
                transfers.append({"panel": name, "world": world, "action": arm,
                                  "peak_change_people_min": changes, "B_wait_change_person_s": b_wait})
    for pair in past["paired_reversals"]:
        worlds, arms = pair["worlds"], pair["opposed_actions"]
        if not all(world in measured for world in worlds):
            continue
        if pair["same_microscopic_prefix"] is not True or pair["different_public_observation_rows"] or pair["proof_exclusions"]:
            continue
        rows = [[measured[world][arm] for arm in arms] for world in worlds]
        if not all(row["effective"] is True and row["unserved_at_end"] == 0 for side in rows for row in side):
            continue
        states = [[row["space_safe"] for row in side] for side in rows]
        gaps = [a["cost_person_s"] - b["cost_person_s"] for a, b in rows]
        pairs.append({"panel": name, "worlds": worlds, "actions": arms, "seed": past["seed"],
                      "rosters": [side[0]["roster_sha256"] for side in rows], "same_public_observation": True,
                      "space_safe": states, "cost_gaps_person_s": gaps,
                      "safety_reversal": states in ([[True, False], [False, True]], [[False, True], [True, False]]),
                      "safe_ranking_reversal": states == [[True, True], [True, True]] and gaps[0] * gaps[1] < 0,
                      "worst_safety_events": [[row["safety"]["worst"] for row in side] for side in rows]})
    return positives, pairs, transfers


def peak(row, route):
    return row["sections"][route]["peak_window"]["people_min"]


def overload(row, route):
    return row["sections"][route]["thresholds"]["1.0"]["exceeds"]


def evaluate_capacity_signoff(root, output, preset, historical, historical_path):
    profile_path = root / preset["capacity_profile"]
    profile = read(profile_path)
    scene = read(root / preset["scene"])
    geometry = root / scene["geometry"]
    source = {"capacity_profile": sha(profile_path), "native_capacity_analysis": sha(Path(urban_capacity.__file__)),
              "metric_replay": sha(Path(replay.__file__)), "metrics": sha(Path(metrics.__file__))}
    require(profile["scene_id"] == scene["id"], "Gate 2 capacity profile is from another scene")
    light_path = root / preset["gate3_light_replay"]
    light = read(light_path)
    require(light["pass_gate"] is True and light["scene_id"] == scene["id"] and light["analysis_sources_sha256"] == source,
            "Gate 2 needs the same local capacity profile for the five-order light reference")
    context = (root, output, scene, read(geometry), sha(geometry), profile, source)
    hurdles = {row["id"]: row["activation_hurdle"] for row in scene["actions"]}
    light_facts = light["reference_facts"]
    baseline = light_facts["u0"]
    nondominance = (set(light_facts) == set(hurdles) and baseline["violated_orders"] == baseline["unknown_orders"] == 0
                    and all(row["cost"] > baseline["cost"] for arm, row in light_facts.items() if arm != "u0"))
    inputs = {}
    positives, reversals, confirmations, transfers = {}, [], [], []
    panel_facts = {}
    for item in preset["prototype_panels"]:
        archive = (root / item["archive"]).resolve()
        enrollment, prior, _ = replay._sealed_panel(archive)
        require(archive.name not in panel_facts and enrollment["native_threads"] == THREADS and
                all(action["id"] in hurdles for action in enrollment["actions"]), f"Invalid current prototype {archive}")
        measured = replay._replay_panel(archive, context, item["worlds"])
        actuations = {}
        for name in measured:
            native = archive / "native" / name
            actuation = native / "actuation_verified.json"
            require(verify_pilot(native, enrollment["actions"]) == read(actuation), f"Changed physical actuation at {native}")
            actuations[name] = sha(actuation)
        found, comparisons, relocated = assess_panel(archive.name, prior, measured, hurdles)
        if item.get("seed_confirmation", False):
            confirmations.extend(comparisons)
        else:
            for positive in found:
                positives.setdefault(positive["roster_sha256"], positive)
            reversals.extend(comparisons)
            transfers.extend(relocated)
        inputs[item["archive"]] = {"panel_evidence_sha256": sha(archive / "route_construction_evidence.json"),
                                   "actuation_sha256": actuations}
        panel_facts[archive.name] = {world: {arm: {"space_safe": row["space_safe"], "J_person_s": row["cost_person_s"],
                                                 "peak_people_min": {route: peak(row, route) for route in row["sections"]},
                                                 "capacity_at_peak_people_min": {
                                                     route: section["peak_window"]["nominal_people_min"]
                                                     for route, section in row["sections"].items()},
                                                 "capacity_exceeded": {route: overload(row, route) for route in row["sections"]},
                                                 "worst_safety_event": row["safety"]["worst"], "source": row["source"]}
                                               for arm, row in rows.items()} for world, rows in measured.items()}
    safety = [row for row in reversals if row["safety_reversal"]]
    ranking = [row for row in reversals if row["safe_ranking_reversal"]]
    admitted = [*safety[:1], *ranking[:1]]
    prototype_worlds = {(row["panel"], world) for row in admitted for world in row["worlds"]}
    selected_positives = sorted(
        positives.values(),
        key=lambda row: (row["net_saving_person_s"] <= 0, (row["panel"], row["world"]) not in prototype_worlds,
                         -row["net_saving_person_s"]),
    )[:2]
    prototype_worlds.update((row["panel"], row["world"]) for row in selected_positives)
    admitted_transfers = [row for row in transfers if (row["panel"], row["world"]) in prototype_worlds]
    count = len(prototype_worlds)
    native_checks = historical["gate2_checks"]
    checks = {"physical_controls": native_checks["physical_controls"], "staffing_and_menu": native_checks["staffing_and_menu"],
              "non_dominance_and_light_load_penalty": nondominance, "two_positive_cases": len(positives) >= 2,
              "safety_reversal": bool(safety), "safe_ranking_reversal": bool(ranking),
              "paired_prototype_count": 4 <= count <= 6, "risk_transfer": bool(admitted_transfers)}
    return {"capacity_profile": profile["id"], "capacity_profile_sha256": source["capacity_profile"],
            "analysis_source_sha256": sha(Path(__file__)), "analysis_sources_sha256": source,
            "historical_review_sha256": sha(historical_path), "light_replay_sha256": sha(light_path),
            "registered_panel_inputs": inputs, "panel_facts": panel_facts, "gate2_checks": checks,
            "gate2_pass": all(checks.values()), "formal_benchmark_allowed": False,
            "positive_mechanisms": list(positives.values()), "reversals": {"safety_reversal": safety, "safe_ranking_reversal": ranking},
            "admitted_prototypes": admitted, "admitted_positive_cases": selected_positives, "prototype_worlds": count,
            "risk_transfer_examples": admitted_transfers,
            "seed_confirmation": confirmations,
            "confirmed_with_current_capacity": {"positive_mechanisms": len(positives), "safety_reversal": len(safety),
                                                "safe_ranking_reversal": len(ranking)}}
