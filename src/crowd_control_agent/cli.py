"""Run experiments from a checkout containing its registered native models and protocols."""
import argparse
from dataclasses import asdict
import json
import sys
from pathlib import Path

from .config.experiment import resolve
from .config.registry import STEP0_PRESETS, builtins
from .orchestration.experiment import Workflow
from .orchestration.panel import validate_plan
from .provenance import read


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "dispatch":
        from .orchestration.dispatch.cli import main as dispatch_main
        return dispatch_main(argv[1:])
    parser = argparse.ArgumentParser(prog="crowd-control", description=__doc__)
    parser.add_argument("stage", choices=["plan", "register", "collect", "build", "run", "evaluate", "bank", "diagnose", "report", "query", "inspect", "submit", "score", "qualify", "verify", "stratify", "strata-report"])
    parser.add_argument("--workspace", type=Path, default=Path.cwd())
    parser.add_argument("--preset", default="paper_b_quays")
    parser.add_argument("--config", type=Path, help="JSON settings overlay")
    parser.add_argument("--out", type=Path, help="Experiment storage root")
    parser.add_argument("--bank-dir", type=Path, help="Destination for the versioned scene bank")
    parser.add_argument("--workers", type=int)
    parser.add_argument("--frozen-workspace", type=Path, help=argparse.SUPPRESS)
    for role in ("initializer", "policy", "assessment"):
        parser.add_argument("--" + role)
    parser.add_argument("--reference", type=Path, help="Committed input for the offline evaluation stage")
    parser.add_argument("--dispatch-config", type=Path, help="MassMotion dispatch center config JSON for distributed native runs")
    args = parser.parse_args(argv)
    if (args.reference is not None and args.stage not in ("evaluate", "bank", "score", "verify", "collect")
            and not (args.preset == "paper_b_gate5_bund_v4" and args.stage in ("plan", "report"))):
        parser.error("--reference is required for evaluate, verify, score and bank, and only applies to those stages")
    if args.bank_dir is not None and args.stage != "bank":
        parser.error("--bank-dir applies to the bank stage")
    if args.dispatch_config is not None and args.stage not in ("collect", "run"):
        parser.error("--dispatch-config applies only to supported collect and run stages")
    try:
        from .config.experiment import identifier
        preset = read(args.workspace/"config/experiments/presets"/(identifier(args.preset)+".json"))
        if preset.get("benchmark") == "paper_b_bund_v4_geometry":
            from .experiments.waterfront.compile_v4 import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2, allow_nan=False))
            return
        if preset.get("benchmark") == "paper_b_bund_real_v4_probe":
            from .experiments.waterfront.real_v4 import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2, allow_nan=False))
            return
        if preset.get("benchmark") == "paper_b_bund_real_v3_probe":
            from .experiments.waterfront.real_v3 import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2, allow_nan=False))
            return
        if preset.get("benchmark") == "paper_b_bund_v2_pilot_draft":
            from .experiments.waterfront.pilot_v2 import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2, allow_nan=False))
            return
        if preset.get("benchmark") == "paper_b_bund_timing":
            if args.stage == "report":
                from .analysis.waterfront_timing import command
            else:
                from .experiments.waterfront.timing import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2, allow_nan=False))
            return
        if args.preset in STEP0_PRESETS or preset.get("benchmark") == "paper_b_step0":
            from .evaluation.paper_b_step0 import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2, allow_nan=False))
            return
        if preset.get("benchmark") == "paper_b_gate5_bund_v4":
            from .evaluation.paper_b_gate5_bund_v4 import command
            return print(json.dumps(command(args, preset), ensure_ascii=False, indent=2, allow_nan=False))
        if preset.get("benchmark") == "paper_b_gate5":
            from .evaluation.paper_b_gate5 import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2, allow_nan=False))
            return
        if preset.get("benchmark") == "paper_b_transfer":
            from .experiments.transfer_study import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2, allow_nan=False))
            return
        if preset.get("benchmark") == "paper_b_relaxation":
            from .experiments.relaxation import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2, allow_nan=False))
            return
        if preset.get("benchmark") == "paper_b_fixed_failure":
            from .experiments.fixed_failure import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2, allow_nan=False))
            return
        if preset.get("benchmark") == "paper_b_opportunity":
            if args.stage == "report":
                from .analysis.opportunity_figures import command
            else:
                from .experiments.opportunity_replay import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2, allow_nan=False))
            return
        if preset.get("benchmark") == "paper_b_selective":
            from .experiments.selective_replay import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2, allow_nan=False))
            return
        if preset.get("benchmark") == "paper_b_constrained":
            from .experiments.constrained_replay import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2, allow_nan=False))
            return
        if preset.get("benchmark") == "paper_b_time_weight":
            from .experiments.time_weight_scan import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2, allow_nan=False))
            return
        if preset.get("benchmark") == "paper_b_p0":
            from .experiments.paper_b_p0 import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2, allow_nan=False))
            return
        if preset.get("benchmark") == "paper_b_v4_blind_search":
            from .experiments.track_a_v4_blind import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2, allow_nan=False))
            return
        if preset.get("benchmark") == "paper_b_v5_blind_bund_v4":
            from .experiments.track_a_v5_blind_bund_v4 import command
            return print(json.dumps(command(args, preset), ensure_ascii=False, indent=2, allow_nan=False))
        if preset.get("benchmark") == "paper_b_v4_blind_bund_v4":
            from .experiments.track_a_v4_blind_bund_v4 import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2, allow_nan=False))
            return
        if preset.get("benchmark") == "paper_b_v4_blind_bund":
            from .experiments.track_a_v4_blind_bund import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2, allow_nan=False))
            return
        if preset.get("benchmark") == "paper_b_v4_campaign":
            from .experiments.track_a_v4_campaign import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2, allow_nan=False))
            return
        if preset.get("benchmark") == "paper_b_stage25_selection":
            from .experiments.stage25_selection import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2, allow_nan=False))
            return
        if args.stage == "collect" and args.reference is not None:
            parser.error("--reference on collect applies only to Stage 2.5 and V4 blind search")
        if preset.get("benchmark") in ("budget_reference", "budget_methods") or (
            "comparison" in preset and args.stage != "report"
        ):
            raise ValueError("The legacy Paper B comparison is retired; use its original code snapshot for reproduction")
        if args.frozen_workspace is not None:
            raise ValueError("--frozen-workspace was retired with the legacy Paper B comparison")
        if args.dispatch_config is not None and preset.get("benchmark") not in {
            "collect": ("paper_b_urban_prefix_calibration",),
            "run": ("paper_b_native_dual_track_bank_v2", "paper_b_track_b_regime_probe"),
        }[args.stage]:
            raise ValueError("--dispatch-config is supported on collect for paper_b_urban_prefix_calibration "
                             "and on run for paper_b_native_dual_track_bank_v2 and paper_b_track_b_regime_probe")
        if preset.get("benchmark") == "wine_native_throughput":
            from .orchestration.wine_throughput import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "paper_b_native_dual_track_bank_v2":
            from .experiments.native_dual_track_bank import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "paper_b_itaewon_special_v2_1":
            from .experiments.itaewon_special import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "paper_b_v4_replay":
            from .experiments.v4_replay import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "paper_b_qualification_replay":
            from .experiments.qualification_replay import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "paper_b_multiscene_track_a":
            from .experiments.track_a import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "paper_b_v2_baselines":
            from .experiments.paper_b_v2_baselines import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "paper_b_track_b_regime_probe":
            from .experiments.track_b_regime_probe import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
        if args.stage in ("evaluate", "bank", "score", "verify") and args.reference is None:
            parser.error("--reference is required for evaluate, verify, score and bank, and only applies to those stages")
        if preset.get("benchmark") == "native_archive_replay":
            from .experiments.native_archive_replay import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "massmotion_scene_candidate":
            from .simulation.candidate_scene import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "paper_b_urban_native_controls":
            from .experiments.urban_native_controls import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "paper_b_urban_gate2_reversal":
            from .experiments.urban_gate2_reversal import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "paper_b_urban_route_construction":
            from .experiments.urban_route_construction import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "paper_b_calibration_v2_probe":
            from .experiments.calibration_v2_probe import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "paper_b_urban_prefix_calibration":
            from .experiments.urban_prefix_calibration import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "paper_b_urban_admission_panel":
            from .experiments.urban_admission_panel import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "frozen_native_order_scores":
            from .experiments.frozen_native_panel import command
            from .orchestration import native_score_logs
            archive = (args.out or args.workspace/"artifacts/unified").resolve()/identifier(preset["id"])
            if args.stage in ("inspect", "score") and any(getattr(args, option) is not None for option in
                    ("workers", "config", "initializer", "assessment", "policy", "bank_dir")):
                parser.error("Inspect and score use the enrolled native options")
            if args.stage == "inspect":
                result = native_score_logs.attach(archive)
            elif args.stage == "score":
                result = native_score_logs.audit_snapshot(archive, args.reference)
            elif args.stage in ("run", "collect"):
                with native_score_logs.retaining(archive):
                    result = command(args, preset)
            elif args.stage == "verify":
                result = {**command(args, preset), **native_score_logs.verify(archive, args.reference)}
            else:
                result = command(args, preset)
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "single_scene_blind_order_review":
            from .experiments.blind_order_review import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "single_scene_reference_intake":
            from .experiments.single_scene_reference_intake import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "paper_b_prefix_noise_calibration":
            from .experiments.prefix_noise_calibration import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "paper_b_urban_compatibility_projection":
            from .experiments.urban_compatibility_projection import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "paper_b_urban_repeated_panel":
            from .experiments.urban_repeated_panel import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "paper_b_urban_frontage_panel":
            from .experiments.urban_frontage_panel import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "paper_b_urban_flow_audit":
            from .experiments.urban_flow_audit import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "paper_b_urban_inspection_replay":
            from .experiments.urban_inspection_replay import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "paper_b_urban_gate2_signoff":
            from .experiments.urban_gate2_signoff import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "paper_b_urban_heldout_truth":
            from .experiments.urban_heldout_truth import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
        if args.stage == "build":
            raise ValueError("Build requires a candidate-scene preset")
        if preset.get("benchmark") == "paper_b_urban_bank":
            from .experiments.urban_bank import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "paper_b_single_scene_bank_preflight":
            from .experiments.single_scene_bank import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "paper_b_dual_track_bank_v2":
            from .experiments.dual_track_bank import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "paper_b_single_scene_gate4_audit":
            from .experiments.single_scene_gate4_audit import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "paper_b_urban_acceptance":
            from .experiments.urban_acceptance import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "paper_b_urban_acceptance":
            from .experiments.urban_acceptance import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "finite_qualification_report":
            from .evaluation.qualification_report import command
            print(json.dumps(command(args,preset), ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "gorge_qualification":
            from .evaluation.qualification_gorge import command
            print(json.dumps(command(args,preset), ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "bund_qualification":
            from .evaluation.qualification_bund import command
            print(json.dumps(command(args,preset), ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "scenario_qualification":
            from .evaluation.scenario_qualification import command
            print(json.dumps(command(args,preset), ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "scenario_supplement":
            from .experiments.scenario_supplement import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
        if preset.get("benchmark") == "revised_metrics":
            from .analysis.revised_metrics import command
            print(json.dumps(command(args, preset), ensure_ascii=False, indent=2))
            return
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
        if "comparison" in preset and args.stage == "report":
            from .evaluation.site_summary import archive_protocol, export
            root = args.workspace.resolve()
            spec = archive_protocol(root, preset)
            storage = (args.out or root / "artifacts/unified").resolve() / spec["id"]
            print(json.dumps(export(root, storage, spec, root / "doc/record/assets"), ensure_ascii=False))
            return
        if args.stage in ("register", "collect", "report"):
            raise ValueError("This stage requires a supported benchmark preset")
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


if __name__ == "__main__":
    main()
