"""Run experiments from a checkout containing its registered native models and protocols."""
import argparse
from dataclasses import asdict
import json
from pathlib import Path

from .config.experiment import resolve
from .config.registry import builtins
from .orchestration.experiment import Workflow
from .orchestration.panel import validate_plan
from .provenance import read


def main(argv=None):
    parser = argparse.ArgumentParser(prog="crowd-control", description=__doc__)
    parser.add_argument("stage", choices=["plan", "register", "collect", "build", "run", "evaluate", "bank", "diagnose", "report", "query", "inspect", "submit", "score", "qualify", "verify", "stratify", "strata-report"])
    parser.add_argument("--workspace", type=Path, default=Path.cwd())
    parser.add_argument("--preset", default="paper_b_quays")
    parser.add_argument("--config", type=Path, help="JSON settings overlay")
    parser.add_argument("--out", type=Path, help="Experiment storage root")
    parser.add_argument("--bank-dir", type=Path, help="Destination for the versioned scene bank")
    parser.add_argument("--workers", type=int)
    parser.add_argument("--frozen-workspace", type=Path, help="Code snapshot used to seal the source decisions")
    for role in ("initializer", "policy", "assessment"):
        parser.add_argument("--" + role)
    parser.add_argument("--reference", type=Path, help="Committed input for the offline evaluation stage")
    args = parser.parse_args(argv)
    if (args.stage in ("evaluate", "bank", "score", "verify")) != (args.reference is not None):
        parser.error("--reference is required for evaluate, verify, score and bank, and only applies to those stages")
    if args.bank_dir is not None and args.stage != "bank":
        parser.error("--bank-dir applies to the bank stage")
    try:
        from .config.experiment import identifier
        preset = read(args.workspace/"config/experiments/presets"/(identifier(args.preset)+".json"))
        if preset.get("benchmark") == "budget_reference":
            from .evaluation.budget_methods import evaluate
            from .orchestration.budget_methods import Campaign
            from .orchestration.budget_trials import execute
            from .orchestration.native_capacity import REFERENCE_WORKERS

            if (args.stage not in ("evaluate", "report") or args.frozen_workspace is None
                    or args.workers not in (None, REFERENCE_WORKERS) or args.out is None):
                raise ValueError("Use evaluate or report with the frozen workspace and archive root, and two reference workers")
            frozen=args.frozen_workspace.resolve()
            campaign=Campaign(frozen,args.out,read(frozen/preset["decisions"]))
            execute(argparse.Namespace(stage="register"),campaign)
            print(json.dumps(evaluate(args,campaign,native_workspace=args.workspace.resolve()),ensure_ascii=False,indent=2))
            return
        if args.frozen_workspace is not None:
            raise ValueError("The frozen workspace applies only to independent budget reference scoring")
        if preset.get("benchmark") == "massmotion_scene_candidate":
            from .simulation.candidate_scene import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
        if args.stage == "build":
            raise ValueError("Build requires a candidate-scene preset")
        if preset.get("benchmark") == "decision_metrics":
            from .analysis.decision_metrics import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "wes_replay":
            from .analysis.wes_replay import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "ivr_replay":
            from .analysis.ivr_replay import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "budget_methods":
            if args.stage=="report":
                from .analysis.budget_report import command
            else:
                from .orchestration.budget_methods import command
            print(json.dumps(command(args,preset),ensure_ascii=False,indent=2))
            return
        if preset.get("benchmark") == "inspection_timing":
            if args.stage=="inspect":
                from .orchestration.inspection_field import command
            elif args.stage=="verify":
                from .evaluation.inspection_native_verification import command
            else:
                from .experiments.inspection_timing import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
        if args.stage=="bank" and preset.get("benchmark") in ("station_platform_inspection","gorge_early_meter"):
            from .orchestration.supplement_playbacks import command
            print(json.dumps(command(args,preset),ensure_ascii=False,indent=2))
            return
        if args.stage=="verify" and preset.get("benchmark") in ("station_platform_inspection","gorge_early_meter"):
            from .evaluation.supplement_archives import command
            print(json.dumps(command(args,preset),ensure_ascii=False,indent=2))
            return
        if preset.get("benchmark") == "dense_development":
            from .orchestration.dense_development import command
            print(json.dumps(command(args,preset),ensure_ascii=False,indent=2))
            return
        if preset.get("benchmark") == "scene_sufficiency":
            from .evaluation.scene_sufficiency import command
            print(json.dumps(command(args,preset),ensure_ascii=False,indent=2))
            return
        if preset.get("benchmark") == "gorge_early_meter":
            if args.stage in ("report","strata-report"):
                from .evaluation.gorge_metering import command
            else:
                from .experiments.gorge_early_meter import command
            print(json.dumps(command(args,preset),ensure_ascii=False,indent=2))
            return
        if preset.get("benchmark") == "station_platform_inspection":
            from .experiments.station_platform_inspection import command
            print(json.dumps(command(args,preset),ensure_ascii=False,indent=2))
            return
        if preset.get("benchmark") == "gorge_selected_histories":
            from .experiments.gorge_selected_histories import command
            print(json.dumps(command(args,preset),ensure_ascii=False,indent=2))
            return
        if preset.get("benchmark") == "gorge_timetables":
            if args.stage=="strata-report":
                from .analysis.benchmark_supplement import coach_selection as command
            else:
                from .experiments.gorge_timetables import command
            print(json.dumps(command(args,preset),ensure_ascii=False,indent=2))
            return
        if preset.get("benchmark") == "trc_supplement_evidence":
            from .analysis.benchmark_supplement import command
            print(json.dumps(command(args,preset),ensure_ascii=False,indent=2))
            return
        if preset.get("benchmark") == "gorge_arrival_screen":
            from .experiments.gorge_arrivals import command
            print(json.dumps(command(args,preset),ensure_ascii=False,indent=2))
            return
        if preset.get("benchmark") == "trc_inspection_oracle":
            from .evaluation.inspection_oracle import command
            print(json.dumps(command(args,preset),ensure_ascii=False,indent=2))
            return
        if preset.get("benchmark") == "trc_holdout_disposition":
            from .evaluation.heldout_disposition import command
            print(json.dumps(command(args,preset),ensure_ascii=False,indent=2))
            return
        if preset.get("benchmark") == "bund_common_control":
            if args.stage == "score":
                from .evaluation.bund_common import score as command
            elif args.stage == "diagnose":
                from .analysis.bund_ramp_motion import command
            else:
                from .experiments.bund_common import command
            print(json.dumps(command(args,preset),ensure_ascii=False,indent=2))
            return
        if preset.get("benchmark") == "bund_repair_extension":
            from .orchestration.bund_repair_extension import command
            print(json.dumps(command(args,preset),ensure_ascii=False,indent=2))
            return
        if preset.get("benchmark") == "bund_lane_access":
            from .experiments.bund_lane_access import command
            print(json.dumps(command(args,preset),ensure_ascii=False,indent=2))
            return
        if preset.get("benchmark") == "bund_split_window":
            if args.stage == "score":
                from .evaluation.bund_window_summary import release as command
            elif args.stage == "report":
                from .evaluation.bund_window_summary import status as command
            else:
                from .orchestration.bund_window_registration import command
            print(json.dumps(command(args,preset),ensure_ascii=False,indent=2))
            return
        if preset.get("benchmark") == "trc_dwell_support":
            from .evaluation.bund_dwell_support import command
            print(json.dumps(command(args,preset),ensure_ascii=False,indent=2))
            return
        if preset.get("benchmark") == "trc_conditional":
            from .orchestration.conditional_benchmark import command
            print(json.dumps(command(args),ensure_ascii=False,indent=2))
            return
        if preset.get("benchmark") == "trc_sites":
            from .orchestration.benchmark import command
            print(json.dumps(command(args), ensure_ascii=False, indent=2))
            return
        if args.stage in ("query", "inspect", "submit", "score", "qualify", "verify", "stratify", "strata-report"):
            raise ValueError("This stage requires a benchmark preset")
        if preset.get("operating_panel")=="bund_operations":
            from .experiments.bund_controls import command
            print(json.dumps(command(args),ensure_ascii=False,indent=2))
            return
        if "comparison" in preset:
            if args.stage == "report":
                from .evaluation.site_summary import export
                from .orchestration.comparison import config
                root = args.workspace.resolve()
                spec = config(root,args.preset)
                storage = (args.out or root/"artifacts/unified").resolve()/spec["id"]
                print(json.dumps(export(root,storage,spec,root/"doc/record/assets"),ensure_ascii=False))
                return
            from .orchestration.comparison import command
            print(json.dumps(command(args),ensure_ascii=False,indent=2))
            return
        if args.stage in ("register","collect","report"):
            raise ValueError("This stage requires a multi-site comparison preset")
        cli = {"modules": {role: getattr(args, role) for role in ("initializer", "policy", "assessment")
                           if getattr(args, role) is not None}}
        if args.workers is not None:
            cli["workers"] = args.workers
        exp = resolve(args.workspace, args.preset, builtins(), read(args.config) if args.config else None, cli)
        workflow = Workflow(exp, args.out or exp.workspace / "artifacts/unified")
        if args.stage == "plan":
            proposal = workflow.proposal([])
            if proposal:
                validate_plan(exp.task, proposal, exp.task.design_seeds, exp.task.design_budget, partial=True)
            result = {"effective": exp.scientific_config(), "workers": exp.workers,
                      "initial": asdict(workflow.initial), "first_proposal": [asdict(b) for b in proposal]}
        elif args.stage == "diagnose":
            from .experiments.bund_diagnostics import diagnose
            result = diagnose(workflow)
        elif args.stage == "run":
            result = workflow.run()
        elif args.stage == "evaluate":
            from .evaluation.heldout import evaluate
            result = evaluate(workflow, args.reference)
        else:
            from .experiments.bund_bank import publish
            result = publish(workflow, args.bank_dir or exp.workspace/"artifacts/paper_b_scene_bank/v2", args.reference)
    except (ValueError, OSError, RuntimeError) as exc:
        parser.exit(2, f"crowd-control: {exc}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))
