"""Replay as-of-cutoff and delayed candidate field checks on archived native controls."""

from pathlib import Path

from ..analysis import urban_inspection
from ..config.experiment import identifier
from ..provenance import exclusive, freeze, read, sha
from ..simulation.urban_gate1 import verify_trial
from .urban_bank import require


def command(args, preset):
    require(args.stage in ("evaluate", "verify") and args.config is None and args.workers is None and args.bank_dir is None
            and not any(getattr(args, key) for key in ("initializer", "policy", "assessment")),
            "Use evaluate or verify with a development route panel release")
    root = args.workspace.resolve()
    source = args.reference.resolve()
    archive = source.parent
    report = archive/"route_construction_result.json"
    manifest = read(archive/"route_construction_evidence.json")
    require(source.name == "route_enrollment.json" and sha(source) == manifest[source.name]
            and sha(report) == manifest[report.name], "Changed route-panel evidence")
    pairs = [pair for pair in read(report)["paired_reversals"] if pair["different_public_observation_rows"] == 0
             and pair["same_microscopic_prefix"]]
    require(bool(pairs), "The replay needs a native same-observation pair")
    sensors = preset["sensors"]
    waits = preset["wait_s"]
    evidence = []
    for pair in pairs:
        streams = []
        seeds = set()
        for name in pair["worlds"]:
            branch = archive/"native"/name/"u0"
            receipt = verify_trial(branch)
            launch_hash = sha(branch/"gate1_launch.json")
            key = f"measurements/{name}/u0.json"
            measurement = archive/key
            require(sha(measurement) == manifest[key] and read(measurement)["source"]["branch_launch"] == launch_hash,
                    f"Native inspection source changed at {name}")
            seeds.add(receipt["seed"])
            job = read(branch/"gate1_job.json")
            issue = job["issue_frame"] // job["fps"]
            period = job["sample_period_s"]
            require((issue + max(waits)) * job["fps"] <= job["duration_frames"], "The native branch ends within the inspection window")
            recorded = set(range(issue - 10, issue + max(waits) + 1))
            streams.append(urban_inspection.counts_at_times(branch, job, sensors, recorded))
        require(len(seeds) == 1, "The field checks differ in native seed")
        checks = urban_inspection.compare_sites(*streams, sensors, waits, issue, period, preset["lag_s"])
        require(all(row["available_at"] is None or row["observed_at"] <= row["available_at"] <= issue + row["wait_s"]
                    for row in checks), "An unreleased inspection entered a verification time")
        evidence.append({"matched_worlds": pair["worlds"], "checks": checks,
                         "opposed_safety_reversal": pair["safety_reversal"]})
    folder = (args.out or root/"artifacts/unified").resolve() / identifier(preset["id"]) / identifier(archive.name)
    path = folder/"inspection_replay.json"
    result = {"development_only": True, "route_enrollment_sha256": sha(source), "route_report_sha256": sha(report),
              "source_sha256": sha(Path(urban_inspection.__file__)), "baseline_branch": "u0", "sensors": sensors,
              "pairs": evidence, "formal_benchmark_allowed": False}
    with exclusive(folder):
        if args.stage == "evaluate":
            freeze(path, result)
        require(read(path) == result, "Changed inspection replay")
    return {"report": str(path), "sha256": sha(path), "matched_pairs": len(pairs), "formal_benchmark_allowed": False}
