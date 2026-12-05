"""Assemble the Gate 2 decision from sealed native physical and trade-off results."""

from argparse import Namespace
from pathlib import Path
from statistics import mean

from ..config.experiment import identifier
from ..orchestration.native_capacity import THREADS
from ..provenance import exclusive, freeze, read, sha
from ..simulation.urban_gate1 import verify_trial
from .urban_bank import require
from .urban_native_controls import verify_pilot


def sealed_panel(folder):
    manifest = read(folder/"route_construction_evidence.json")
    for name, checksum in manifest.items():
        path = (folder/name).resolve()
        require(path.is_relative_to(folder) and sha(path) == checksum, f"Changed native panel evidence {path}")
    enrolled = read(folder/"route_enrollment.json")
    result = read(folder/"route_construction_result.json")
    require(enrolled["native_threads"] == result["native_threads"] == THREADS and result["formal_benchmark_allowed"] is False,
            f"Wrong resource or release status for {folder}")
    for name, world in result["worlds"].items():
        for arm, row in world["actions"].items():
            path = folder/"native"/name/arm
            receipt = verify_trial(path)
            frozen = read(folder/f"measurements/{name}/{arm}.json")
            require(receipt["success"] and receipt["simulation_threads"] == enrolled["native_threads"]
                    and sha(path/"gate1_launch.json") == frozen["source"]["branch_launch"] and
                    row["unserved_at_end"] == frozen["measurement"]["unserved_at_end"], f"Changed result evidence at {path}")
    return result


def positive_case(folder, history, name, actions):
    base = history["actions"]["u0"]
    roster = read(folder/"native"/name/"u0/gate1_receipt.json")["roster_sha256"]
    findings = []
    valid = not history["forecast_outside_band"] and not history["initial_residents_unplaced_at_issue"]
    for arm, row in history["actions"].items():
        if arm == "u0":
            continue
        net_saving = base["J_person_s"] - row["J_person_s"]
        slowdown = base["congestion_slowdown_person_s"] - row["congestion_slowdown_person_s"]
        hurdle = actions[arm]["activation_hurdle"]
        if (valid and row["effective"] and row["safe"] is True and row["unserved_at_end"] == 0
                and (base["A_exceeded"] or (net_saving > hurdle and slowdown > hurdle))):
            findings.append({"panel": folder.name, "world": name, "arm": arm, "roster_sha256": roster,
                             "clears_baseline_A_event": base["A_exceeded"], "net_saving_person_s": net_saving,
                             "slowdown_reduction_person_s": slowdown,
                             "other_upstream_wait_change_person_s": row["other_upstream_wait_person_s"] - base["other_upstream_wait_person_s"]})
    return findings


def capacity_signoff(args, root, out, preset):
    from ..evaluation.urban_gate2_qualification import evaluate_capacity_signoff

    historical = preset["historical_signoff"]
    reference = root / historical["preset"]
    archive = root / historical["archive"]
    previous = read(reference)
    require("capacity_profile" not in previous and previous["scene"] == preset["scene"] and previous["id"] == archive.name,
            "Expected the original physical actuation signoff for the same scene")
    checked = command(Namespace(**{**vars(args), "stage": "verify", "reference": reference, "out": archive.parent}), previous)
    require(checked["gate2_checks"]["physical_controls"], "Physical control probes are incomplete")

    report = out / "gate2_review.json"
    with exclusive(out):
        evidence = evaluate_capacity_signoff(root, out, preset, checked, archive / "gate2_review.json")
        if args.stage == "evaluate":
            freeze(report, evidence)
        require(read(report) == evidence, "The current-capacity Gate 2 decision differs from the sealed evidence")
    return {"report": str(report), "gate2_checks": evidence["gate2_checks"], "gate2_pass": evidence["gate2_pass"],
            "capacity_profile_sha256": evidence["capacity_profile_sha256"],
            "confirmed_with_current_capacity": evidence["confirmed_with_current_capacity"],
            "formal_benchmark_allowed": False}


def command(args, preset):
    require(args.stage in ("evaluate", "verify") and args.config is None and args.workers is None and args.bank_dir is None
            and not any(getattr(args, key) for key in ("initializer", "policy", "assessment")),
            "Use evaluate or verify with the registered Gate 2 appraisal preset")
    root = args.workspace.resolve()
    require(args.reference.resolve() == root/"config/experiments/presets"/(identifier(preset["id"]) + ".json"),
            "Gate 2 appraisal requires this registered evidence preset as its reference")
    out = (args.out or root/"artifacts/unified").resolve() / identifier(preset["id"])
    if preset.get("capacity_profile"):
        return capacity_signoff(args, root, out, preset)
    scene = read(root/preset["scene"])
    actions = {a["id"]: a for a in scene["actions"]}
    probe = root/preset["native_probe"]
    physical = verify_pilot(probe, scene["actions"])
    require(physical == read(probe/"actuation_verified.json"), "The native action audit changed")

    reference = root/preset["reference_extremes"]
    past = read(reference/"gate2_reversal.json")
    require(sha(reference/"gate2_reversal.json") == read(reference/"gate2_evidence.json")["gate2_reversal.json"],
            "The recorded risk-transfer analysis changed")
    transfers = past["risk_transfers"]

    light_dir = root/preset["light_panel"]
    light = read(light_dir/"five_order_evidence.json")
    for key, checksum in light["native_reports"].items():
        path = (light_dir/key).resolve()
        require(path.is_relative_to(light_dir) and sha(path) == checksum, "The repeated light-load evidence changed")
        sealed_panel(path.parent)
    light_arms, = light["scored_orders"].values()
    base = light_arms["u0"]
    require(len(base) == 5 and len({r["seed"] for r in base}) == 5 and set(light_arms) == set(actions)
            and all(len(rows) == 5 and [r["roster_sha256"] for r in rows] == [r["roster_sha256"] for r in base]
                    for rows in light_arms.values()), "Incomplete matched light-load reference")
    costs = {arm: mean(r["J_person_s"] for r in rows) for arm, rows in light_arms.items()}
    non_dominance = all(r["space_safe"] is True for r in base) and all(value > costs["u0"] for a, value in costs.items() if a != "u0")

    panels = {}
    for label in ("safety_reversal", "safe_ranking_reversal", "positive_candidates", "seed_confirmation"):
        panels[label] = {(root/path).resolve(): sealed_panel((root/path).resolve()) for path in preset[label]}
    reversals = {label: [{"panel": path.name, **pair} for path, report in panels[label].items()
                         for pair in report["paired_reversals"] if pair[label]]
                 for label in ("safety_reversal", "safe_ranking_reversal")}
    confirmation = [{"panel": path.name, "seed": report["seed"], "pairs": report["paired_reversals"]}
                    for path, report in panels["seed_confirmation"].items()]
    prototypes = [*reversals["safety_reversal"][:2], *reversals["safe_ranking_reversal"][:1]]
    prototype_count = sum(len(row["worlds"]) for row in prototypes)
    positives = {}
    for path, report in panels["positive_candidates"].items():
        for name, history in report["worlds"].items():
            for row in positive_case(path, history, name, actions):
                positives.setdefault(row["roster_sha256"], row)
    menu_ok = all(0 <= a["staff_posts"] <= scene["staff_posts_max"] for a in actions.values()) and len(actions) == 6
    checks = {"physical_controls": physical["all_physical_probes_passed"], "staffing_and_menu": menu_ok,
              "paired_prototype_count": 4 <= prototype_count <= 6,
              "non_dominance_and_light_load_penalty": non_dominance, "two_positive_cases": len(positives) >= 2,
              "safety_reversal": bool(reversals["safety_reversal"]), "safe_ranking_reversal": bool(reversals["safe_ranking_reversal"]),
              "risk_transfer": bool(transfers)}
    assets = [probe/"actuation_verified.json", reference/"gate2_reversal.json", light_dir/"five_order_evidence.json",
              *(folder/"route_construction_evidence.json" for group in panels.values() for folder in group)]
    evidence = {"gate2_checks": checks, "gate2_pass": all(checks.values()), "formal_benchmark_allowed": False,
                "evidence_sha256": {path.relative_to(root).as_posix(): sha(path) for path in assets},
                "light_load_costs_person_s": costs, "positive_mechanisms": list(positives.values()),
                "reversals": reversals, "prototype_worlds": prototype_count,
                "seed_confirmation": confirmation, "risk_transfer_examples": transfers}
    report = out/"gate2_review.json"
    with exclusive(out):
        if args.stage == "evaluate":
            freeze(report, evidence)
        require(read(report) == evidence, "The Gate 2 decision differs from the sealed evidence")
    return {"report": str(report), "gate2_checks": checks, "gate2_pass": evidence["gate2_pass"],
            "formal_benchmark_allowed": False}
