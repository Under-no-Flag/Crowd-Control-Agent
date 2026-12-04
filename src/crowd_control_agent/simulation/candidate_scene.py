"""Plan, build and inspect a native pedestrian scene supplied by a candidate preset."""
import math
import os
from pathlib import Path
import subprocess

from crowd_control_agent.orchestration.native_capacity import THREADS
from crowd_control_agent.provenance import read, sha, write
from crowd_control_agent.simulation.massmotion import INSTALL, run_native_job

ENV = "CROWD_CONTROL_CANDIDATE_JOB"


def load(workspace, preset):
    config = read(workspace / preset["config"])
    if config["id"] != preset["scene"]:
        raise ValueError("Scene name differs from the candidate configuration")
    stations = config["alley_width_stations_m"]
    if len(stations) < 2 or stations[0][0] != 0 or any(a[0] >= b[0] for a, b in zip(stations, stations[1:])):
        raise ValueError("Alley chainage must increase from zero")
    if not 0 < config["nominal_slope_deg"] < 20 or any(width <= 0 for _, width in stations):
        raise ValueError("The corridor needs positive widths and a valid uphill slope")
    span = config["street_span_m"] / 2
    length = stations[-1][0]
    limits = {"south": (-config["south_street_depth_m"], 0),
              "north": (length, length + config["north_street_depth_m"])}
    for name, (x, z, street) in config["portals"].items():
        if (street not in limits or abs(x) >= span - 1.6
                or not limits[street][0] + 1.45 < z < limits[street][1] - 1.45):
            raise ValueError(f"Portal {name} must lie inside its street floor")
    names = set()
    for name, origin, destination, population in config["journeys"]:
        if (name in names or origin == destination or origin not in config["portals"]
                or destination not in config["portals"] or population < 1):
            raise ValueError(f"Invalid candidate journey {name}")
        names.add(name)
    return config


def slope_summary(config):
    stations = config["alley_width_stations_m"]
    length = stations[-1][0]
    degrees = config["nominal_slope_deg"]
    grade = math.tan(math.radians(degrees))
    return {"horizontal_m": length, "rise_m": length * grade, "grade_pct": 100 * grade,
            "narrowest_m": min(width for _, width in stations), "slope_deg": degrees}


def command(args, preset):
    workspace = args.workspace.resolve()
    config = load(workspace, preset)
    worker = Path(__file__).with_name("candidate_scene_sdk.py").resolve()
    plan = {"scene": config["id"], "geometry": slope_summary(config),
            "config": config, "native_source_sha256": sha(worker), "simulation_threads": THREADS}
    if args.stage == "plan":
        return plan
    if args.stage not in ("build", "inspect", "run"):
        raise ValueError("Use plan, build, inspect or run for a candidate scene")
    if args.workers not in (None, 1) or args.config or any(
        getattr(args, role) for role in ("initializer", "assessment", "policy")
    ):
        raise ValueError("Use a single worker and edit the registered candidate configuration")
    folder = (args.out or workspace / "artifacts" / config["id"]).resolve()
    folder.mkdir(parents=True, exist_ok=True)
    model = folder / "itaewon_2022.mm"
    job = {"mode": args.stage, "folder": str(folder), "model": str(model),
           "scripts": str(workspace / "scripts"), **plan}
    if args.stage == "run":
        job["model_sha256"] = sha(model)
        return run_native_job(folder, job, ["itaewon_2022.mmdb", "playback.mm", "trajectories.csv"], worker, ENV)
    # Model authoring and image capture do not create a simulator. Windows can
    # use an alternate executable with a software OpenGL renderer for inspection.
    jobfile = folder / f"{args.stage}_job.json"
    receipt = folder / f"{args.stage}_receipt.json"
    if model.exists():
        job["model_sha256"] = sha(model)
    if args.stage == "build" and model.exists():
        raise ValueError(f"Model already exists: {model}")
    if receipt.exists():
        receipt.unlink()
    write(jobfile, job)
    console = os.environ.get("CANDIDATE_VIEW_CONSOLE", str(INSTALL / "MassMotionConsole.exe"))
    with (folder / f"{args.stage}.log").open("wb") as log:
        code = subprocess.run(
            [console, "--project", str(INSTALL / "Examples" / "Journey_Simple.mm"),
             "--scriptfile", str(worker)],
            env={**os.environ, ENV: str(jobfile)}, stdout=log, stderr=subprocess.STDOUT,
        ).returncode
    result = read(receipt) if receipt.is_file() else {}
    if code or not result.get("success"):
        raise RuntimeError(f"{args.stage} failed ({code}) in {folder}: {result}")
    return result
