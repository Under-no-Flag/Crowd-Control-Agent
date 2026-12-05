"""Replay a fixed urban development roster across five independent native orders."""

from argparse import Namespace
from pathlib import Path
from statistics import mean
import sys

from ..config.experiment import identifier
from ..orchestration.native_capacity import THREADS
from ..provenance import exclusive, freeze, read, sha
from . import urban_admission_panel
from .urban_bank import require


def command(args, preset):
    require(args.stage in ("plan", "register", "qualify", "evaluate", "verify") and args.config is None
            and args.bank_dir is None and not any(getattr(args, key) for key in ("initializer", "policy", "assessment")),
            "Use the repeated development panel's plan, register, qualify, evaluate or verify stage")
    root = args.workspace.resolve()
    out = (args.out or root/"artifacts/unified").resolve() / identifier(preset["id"])
    orders = preset["seeds"]
    require(len(orders) == 5 and len(set(orders)) == 5 and all(type(seed) is int and seed > 0 for seed in orders),
            "The repeated panel requires five independent micro-orders")
    panel = preset["panel"]
    if args.stage in ("evaluate", "verify"):
        require(args.reference.resolve() == out/"release.json", "Use the repeated panel's release.json")
    contract = {"design": preset, "repetition_code_sha256": sha(Path(__file__)),
                "native_planner_sha256": sha(Path(urban_admission_panel.__file__)), "development_only": True,
                "formal_benchmark_allowed": False}
    with exclusive(out):
        if args.stage == "register":
            freeze(out/"release.json", contract)
        if args.stage != "plan":
            require(read(out/"release.json") == contract, "The repeated development panel was changed")
        rows, seals = {}, {}
        threads = set()
        for seed in orders:
            name = f"order-{seed}"
            branch = out/"orders"/name
            reference = branch/"route_enrollment.json" if args.stage in ("evaluate", "verify") else None
            options = Namespace(**{**vars(args), "out": out/"orders", "reference": reference})
            result = urban_admission_panel.command(options, {**panel, "id": name, "seed": seed})
            if args.stage == "plan":
                continue
            print(name, args.stage, file=sys.stderr, flush=True)
            if args.stage in ("evaluate", "verify"):
                path = Path(result["report"])
                report = read(path)
                require(report["seed"] == seed, "Repeated panel returned another micro-order")
                seals[path.relative_to(out).as_posix()] = sha(path)
                for world, data in report["worlds"].items():
                    for arm, action in data["actions"].items():
                        receipt = read(branch/"native"/world/arm/"gate1_receipt.json")
                        roster = receipt["roster_sha256"]
                        row = {"seed": seed, "roster_sha256": roster, "space_safe": action["safe"],
                               "J_person_s": action["J_person_s"], "unserved_at_end": action["unserved_at_end"],
                               "effective": action["effective"]}
                        rows.setdefault(world, {}).setdefault(arm, []).append(row)
                threads.add(report["native_threads"])
        summary = {"release": str(out/"release.json"), "micro_orders": orders, "formal_benchmark_allowed": False}
        if args.stage not in ("evaluate", "verify"):
            return summary
        require(threads == {THREADS}, "The repeated panel mixed native threads")
        for world, arms in rows.items():
            require(len({r["roster_sha256"] for sample in arms.values() for r in sample}) == 1,
                    f"The realized roster changed between micro-orders at {world}")
        facts = {world: {arm: {"violated_orders": sum(r["space_safe"] is False for r in sample),
                               "unknown_orders": sum(r["space_safe"] is None for r in sample),
                               "all_orders_cleared": all(r["unserved_at_end"] == 0 for r in sample),
                               "mean_J_person_s": mean(r["J_person_s"] for r in sample)}
                         for arm, sample in arms.items()} for world, arms in rows.items()}
        output = out/"five_order_evidence.json"
        evidence = {**summary, "scored_orders": rows, "aggregated_facts": facts, "native_reports": seals}
        if args.stage == "evaluate":
            freeze(output, evidence)
        require(read(output) == evidence, "Changed five-order assessment")
        return {**summary, "evidence": str(output), "aggregated_facts": facts}
