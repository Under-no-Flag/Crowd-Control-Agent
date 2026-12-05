"""Replay one sealed native job under Wine and compare its original evidence."""

import gzip
import hashlib
import os
from pathlib import Path
import sqlite3
import subprocess

from ..orchestration.native_capacity import launch_console, THREADS
from ..provenance import digest, exclusive, freeze, read, sha, write


def windows_path(path):
    path = Path(path).resolve()
    if os.name == "nt":
        return str(path)
    return "Z:" + str(path).replace("/", "\\")


def inputs(root, preset):
    bundle = root / preset["input_root"]
    manifest = read(bundle / "manifest.json")
    for name, expected in manifest["files"].items():
        path = (bundle / name).resolve()
        if not path.is_relative_to(bundle.resolve()) or sha(path) != expected:
            raise ValueError("Changed or invalid replay input: " + name)
    job = read(bundle / "job.json")
    if job["simulation_threads"] != THREADS or digest(job["roster"]) != job["roster_sha256"]:
        raise ValueError("Replay must preserve the registered roster and eight-thread setting")
    for name in ("model", "geometry"):
        if sha(bundle / manifest["assets"][name]) != job[name + "_sha256"]:
            raise ValueError("Replay asset differs from original job: " + name)
    worker = bundle / manifest["worker"]
    if sha(worker) != job["worker_sha256"]:
        raise ValueError("Replay worker differs from original job")
    for name, expected in job.get("actuator_sources", {}).items():
        if sha(worker.parent / name) != expected:
            raise ValueError("Replay actuator differs from original job: " + name)
    return bundle, manifest, job, worker


def uncompressed_sha(path):
    with gzip.open(path, "rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def inspect(output, bundle, manifest, job):
    process = read(output / "process.json")
    receipt = read(output / "gate1_receipt.json")
    if process["exit_code"] or not receipt.get("success"):
        raise ValueError("Native replay did not complete successfully")
    database = output / "people.mmdb"
    with sqlite3.connect(database.as_uri() + "?mode=ro", uri=True) as connection:
        integrity = connection.execute("pragma integrity_check").fetchone()[0]
        counts = {table: connection.execute('select count(*) from "' + table + '"').fetchone()[0]
                  for table in ("Frames", "AgentInfo", "AgentEndpoints")}
    if integrity != "ok" or sha(database) != receipt["native_database_sha256"]:
        raise ValueError("Native result database failed integrity/hash validation")
    checks = {
        "all_scheduled_people_completed": receipt["desired_arrivals"] == receipt["born"] == receipt["departed"] == len(job["roster"]),
        "no_error_exits": receipt["exit_errors"] == 0,
        "no_outside_backlog_at_end": receipt["pending_outside"] == 0,
        "mass_conservation": receipt["max_mass_residual"] == 0,
        "threads_preserved": receipt["simulation_threads"] == job["simulation_threads"],
        "seed_preserved": receipt["seed"] == job["seed"],
        "roster_preserved": receipt["roster_sha256"] == job["roster_sha256"],
    }
    reference = read(bundle / "reference/gate1_receipt.json")
    ignored = {"native_database_sha256"}
    differences = {key: {"windows": reference.get(key), "wine": receipt.get(key)}
                   for key in set(reference) | set(receipt)
                   if key not in ignored and reference.get(key) != receipt.get(key)}
    comparisons = {}
    for name in ("ledger.csv", "events.csv", "observations.json", "trajectories.csv.gz"):
        source, target = bundle / "reference" / name, output / name
        hasher = uncompressed_sha if name.endswith(".gz") else sha
        old, new = hasher(source), hasher(target)
        comparisons[name] = {"windows_sha256": old, "wine_sha256": new, "identical": old == new,
                             "comparison": "uncompressed bytes" if name.endswith(".gz") else "file bytes"}
    result = {"success": all(checks.values()), "scope": "one archived native branch; platform replay only",
              "history": job["history_id"], "action": job["action"]["id"], "seed": job["seed"],
              "threads": job["simulation_threads"], "people": len(job["roster"]),
              "duration_s": job["duration_frames"] / job["fps"], "integrity": integrity,
              "database_rows": counts, "checks": checks,
              "initial_pending": {"windows": reference["pending_at_initial_frame"],
                                  "wine": receipt["pending_at_initial_frame"]},
              "process": process, "semantic_receipt_differences": differences,
              "output_comparisons": comparisons,
              "exact_comparison_passed": not differences and all(c["identical"] for c in comparisons.values()),
              "outputs": {name: sha(output / name) for name in (
                  "people.mmdb", "gate1_receipt.json", "ledger.csv", "events.csv",
                  "observations.json", "trajectories.csv.gz")}}
    write(output / "verification.json", result)
    return result


def command(args, preset):
    if args.stage not in ("plan", "run", "inspect") or args.workers not in (None, 1):
        raise ValueError("Use plan/run/inspect for one archived branch with --workers 1")
    if any(getattr(args, key) is not None for key in (
            "initializer", "policy", "assessment", "bank_dir", "frozen_workspace")):
        raise ValueError("A platform replay cannot override scientific modules")
    root = args.workspace.resolve()
    bundle, manifest, source_job, worker = inputs(root, preset)
    runtime = read(args.config) if args.config else {}
    if set(runtime) != {"wine", "wineprefix", "massmotion_home", "timeout_s"}:
        raise ValueError("Specify wine, wineprefix, massmotion_home and timeout_s in --config")
    if os.name == "nt" or not isinstance(runtime["timeout_s"], int) or not 1 <= runtime["timeout_s"] <= 3600:
        raise ValueError("This Wine replay entry requires Linux and a timeout of at most 3600 seconds")
    output = (args.out or root / "artifacts/native_replay").resolve() / preset["id"]
    if output.is_relative_to(bundle.resolve()) or bundle.resolve().is_relative_to(output):
        raise ValueError("Replay output must be isolated from input")
    console = Path(runtime["massmotion_home"]) / "MassMotionConsole.exe"
    if sha(console) != manifest["engine_sha256"]:
        raise ValueError("MassMotion executable differs from the Windows source engine")
    plan = {"input_manifest_sha256": sha(bundle / "manifest.json"), "runtime": runtime,
            "engine_sha256": sha(console), "worker_sha256": sha(worker),
            "orchestrator_sha256": sha(Path(__file__)), "output": str(output),
            "history": source_job["history_id"], "action": source_job["action"]["id"],
            "people": len(source_job["roster"]), "seed": source_job["seed"],
            "threads": source_job["simulation_threads"], "roster_sha256": source_job["roster_sha256"],
            "wine_version": subprocess.check_output([runtime["wine"], "--version"], text=True).strip()}
    if args.stage == "plan":
        return plan
    with exclusive(output):
        freeze(output / "execution.json", plan)
        if args.stage == "inspect" or (output / "verification.json").exists():
            return inspect(output, bundle, manifest, source_job)
        if (output / "job.json").exists():
            raise ValueError("An earlier attempt exists; retain it and choose a new output directory")
        job = dict(source_job)
        for key in ("model", "geometry"):
            job[key] = windows_path(bundle / manifest["assets"][key])
        job.update(source_dir=windows_path(worker.parent), folder=windows_path(output))
        paths = {"model", "geometry", "source_dir", "folder"}
        if {k: v for k, v in job.items() if k not in paths} != {k: v for k, v in source_job.items() if k not in paths}:
            raise ValueError("Scientific input changed while relocating paths")
        write(output / "job.json", job)
        environment = {**os.environ, "WINEPREFIX": str(Path(runtime["wineprefix"]).resolve()),
                       "WINEARCH": "win64", "WINEDEBUG": "-all", "WINEDLLOVERRIDES": "mscoree,mshtml=",
                       manifest["environment_key"]: windows_path(output / "job.json")}
        argv = ["/usr/bin/time", "-v", "-o", str(output / "resources.txt"), "timeout", "-k", "10s",
                str(runtime["timeout_s"]) + "s", "nice", "-n", "10", "xvfb-run", "-a",
                runtime["wine"], str(console), "--project", job["model"], "--scriptfile", windows_path(worker),
                "--threads", str(THREADS)]
        write(output / "invocation.json", {"argv": argv, "environment": {key: environment[key] for key in (
            "WINEPREFIX", "WINEARCH", "WINEDEBUG", "WINEDLLOVERRIDES", manifest["environment_key"])}})
        def available():
            for path in Path("/proc").glob("[0-9]*/comm"):
                try:
                    if "massmotion" in path.read_text().lower():
                        raise RuntimeError("A native MassMotion process is already active on this Linux host")
                except (FileNotFoundError, PermissionError, ProcessLookupError):
                    continue
        with (output / "console.log").open("wb") as log:
            code = launch_console(argv, env=environment, stdout=log, stderr=subprocess.STDOUT,
                                  before_launch=available,
                                  on_exit=lambda value: write(output / "process.json", value))
        if code:
            raise RuntimeError("Native replay exited with code " + str(code) + "; inspect " + str(output / "console.log"))
        return inspect(output, bundle, manifest, source_job)
