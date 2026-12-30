"""Compile and verify the isolated Bund v4 geometry with the existing SDK worker."""
import os
from pathlib import Path
import subprocess

from ...orchestration import native_capacity as capacity
from ...provenance import digest, exclusive, freeze, read, sha, write
from ...simulation import massmotion
from ...simulation.waterfront.geometry_v4 import compile_network_v4, targets_v4

SIM = Path(__file__).resolve().parents[2] / "simulation/waterfront"
MODEL = "bund_v2041_v4.mm"


def reserve_workers(workers, threads):
    """Reserve a full shared worker slot even for a four-thread geometry build."""
    if (workers, threads) != (1, 4):
        raise ValueError("Bund v4 geometry requires one four-thread compiler")
    return capacity.reserve_workers(workers, capacity.THREADS)


def _launch(args, **options):
    try:
        return capacity.launch_console(args, **options)
    except subprocess.CalledProcessError as exc:
        # Restricted Windows sessions may deny tasklist. Count processes under
        # the same host launch lock before starting the compiler.
        if exc.cmd[0] != "tasklist":
            raise
    with capacity.single_console():
        with exclusive(capacity.capacity_directory() / "console"):
            live = subprocess.check_output([
                "powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
                "$ErrorActionPreference='Stop'; Get-Process | Where-Object ProcessName -eq "
                "MassMotionConsole | Select-Object -ExpandProperty Id",
            ])
            if len(live.split()) >= capacity.MAX_WORKERS:
                raise RuntimeError(capacity.BUSY)
            process = subprocess.Popen(args, **options)
        with process:
            return process.wait()


def _make(out, job, preset):
    if os.name != "nt" or sha(massmotion.CONSOLE) != preset["engine_sha256"]:
        raise ValueError("Bund v4 requires the registered Windows MassMotion engine")
    job_path = out / "make_job.json"
    freeze(job_path, job)
    args = [str(massmotion.CONSOLE), "--project", str(massmotion.INSTALL / "Examples/Journey_Simple.mm"),
            "--scriptfile", str(SIM / "model_sdk.py"), "--threads", "4"]
    with reserve_workers(1, 4), (out / "make.log").open("wb") as log:
        code = _launch(args, env={**os.environ, "WATERFRONT_JOB": str(job_path)},
                       stdout=log, stderr=subprocess.STDOUT)
    receipt = out / "make_receipt.json"
    if code or not receipt.exists() or not read(receipt).get("success"):
        raise RuntimeError(f"MassMotion build failed ({code}), see {out}/make.log and {receipt}")
    with (out / MODEL).open("xb") as stream:
        stream.write((out / "bund.mm").read_bytes())
    freeze(out / "make_files.json", {k: sha(out / k) for k in ("bund.mm", "make_receipt.json")})


def command(args, preset):
    root = args.workspace.resolve()
    out = (args.out or root / "native_banks" / preset["id"]).resolve()
    if (args.stage not in ("plan", "run", "verify") or args.preset != preset["id"]
            or preset["stage"] != "geometry" or preset["revision"] != "v4" or preset["track"] != "B"
            or preset.get("formal_benchmark_allowed") is not False
            or preset.get("included_in_main_denominator") is not False
            or args.workers not in (None, 1) or args.config or args.reference or args.dispatch_config
            or args.initializer or args.policy or args.assessment):
        raise ValueError("Expected isolated Bund v4 geometry plan, run or verify")
    sources = [root / "config/geometry" / name for name in
               ("bund_behavior_layout.json", "bund_v2041_surfaces.json", "bund_v2041_v4_overlay.json")]
    layout, surfaces, overlay = map(read, sources)
    network, polys = compile_network_v4(layout, surfaces, overlay)
    targets = targets_v4(polys, overlay)
    files = sources + [Path(__file__).resolve()] + [
        SIM / name for name in ("geometry.py", "geometry_v4.py", "demand.py", "model_sdk.py")]
    config = dict(inputs={p.relative_to(root).as_posix(): sha(p) for p in files},
                  preset=preset, targets=targets, network_digest=digest(network), threads=4,
                  surface_resolutions=network["surface_resolutions"])
    report = dict(**preset, **network["metrics"], model=str(out / MODEL), threads=4,
                  floors=len(network["floors"]), connectors=len(network["edges"]), targets=len(targets))
    if args.stage == "plan":
        return report

    job = dict(mode="make", network=str(out / "network.json"), seed=preset["seed"], targets=targets)
    records = {"compile_plan.json": config, "network.json": network, "make_job.json": job}
    if args.stage == "run":
        with exclusive(out):
            if not (out / "make_files.json").exists():
                if (out / MODEL).exists() or (out / "make_receipt.json").exists():
                    raise ValueError("Unsealed build present. Choose a fresh output directory.")
                freeze(out / "compile_plan.json", config)
                freeze(out / "network.json", network)
                _make(out, job, preset)
    for name, expected in records.items():
        if digest(read(out / name)) != digest(expected):
            raise ValueError(f"Changed build input: {name}")
    hashes = {k: sha(out / k) for k in ("bund.mm", "make_receipt.json")}
    receipt = read(out / "make_receipt.json")
    if (read(out / "make_files.json") != hashes or sha(out / MODEL) != hashes["bund.mm"]
            or not receipt.get("success") or receipt["floors"] != report["floors"]
            or receipt["stairs"] + receipt["ramps"] != report["connectors"]
            or receipt["portals"] != report["targets"]):
        raise ValueError("Bund v4 model or SDK receipt mismatch")
    report["model_sha256"] = hashes["bund.mm"]
    if args.stage == "run":
        freeze(out / "geometry_report.json", report)
    elif read(out / "geometry_report.json") != report:
        raise ValueError("Bund v4 geometry report mismatch")
    return report
