"""Audit enrolled urban runs for upstream waiting and observed rolling passage rates."""

from pathlib import Path

from ..analysis import urban_passage_audit
from ..config.experiment import identifier
from ..provenance import exclusive, freeze, read, sha
from ..simulation.urban_gate1 import verify_trial
from .urban_bank import require


def command(args, preset):
    require(args.stage in ("evaluate", "verify") and args.config is None and args.workers is None and args.bank_dir is None
            and not any(getattr(args, key) for key in ("initializer", "policy", "assessment")),
            "Use evaluate or verify with one native panel's route_enrollment.json")
    root = args.workspace.resolve()
    source = args.reference.resolve()
    archive = source.parent
    enrolled = read(source)
    analysis_file = archive/"route_construction_result.json"
    result = read(analysis_file)
    sealed = read(archive/"route_construction_evidence.json")
    require(source.name == "route_enrollment.json" and sha(source) == sealed[source.name]
            and sha(analysis_file) == sealed[analysis_file.name], "The route panel or its scoring evidence changed")
    rows = {}
    for world in enrolled["worlds"]:
        name = world["id"]
        rows[name] = {}
        for action in enrolled["actions"]:
            arm = action["id"]
            branch = archive/"native"/name/arm
            receipt = verify_trial(branch)
            job = read(branch/"gate1_job.json")
            measure_key = f"measurements/{name}/{arm}.json"
            measure = archive/measure_key
            launch_hash = sha(branch/"gate1_launch.json")
            geometry = Path(job["geometry"])
            require(receipt["success"] and receipt["simulation_threads"] == enrolled["native_threads"]
                    and sha(measure) == sealed[measure_key] and read(measure)["source"]["branch_launch"] == launch_hash
                    and sha(geometry) == job["geometry_sha256"], f"Changed spatial replay evidence at {branch}")
            audited = urban_passage_audit.audit_branch(branch, job, receipt, read(geometry))
            audited["native_launch_sha256"] = launch_hash
            measured = result["worlds"][name]["actions"][arm]
            audited["existing_A_B_space_safe"] = measured["safe"]
            audited["nonstation_upstream_wait_person_s"] = measured["other_upstream_wait_person_s"]
            rows[name][arm] = audited
    evidence = {"enrollment_sha256": sha(source), "route_evaluation_sha256": sha(analysis_file), "rows": rows,
                "analysis_sha256": sha(Path(urban_passage_audit.__file__)),
                "status": "observed_rolling_flow_and_upstream_load", "capacity_threshold_calibrated": False,
                "formal_benchmark_allowed": False}
    folder = (args.out or root/"artifacts/unified").resolve() / identifier(preset["id"]) / identifier(archive.name)
    output = folder/"passage_audit.json"
    with exclusive(folder):
        if args.stage == "evaluate":
            freeze(output, evidence)
        require(read(output) == evidence, "Changed passage or upstream audit results")
    return {"report": str(output), "sha256": sha(output), "audited_branches": sum(len(arms) for arms in rows.values()),
            "capacity_threshold_calibrated": False, "formal_benchmark_allowed": False}
