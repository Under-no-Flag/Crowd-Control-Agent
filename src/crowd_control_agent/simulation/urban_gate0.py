"""Run reproducible, low-load route checks against a frozen urban project."""
import os
from pathlib import Path
import subprocess

from ..orchestration.native_capacity import THREADS
from ..provenance import exclusive, freeze, read, sha
from .massmotion import CONSOLE, run_native_job

SEED = 71423
ARCHIVE_FILES = ("gate0_job.json", "gate0.log", "gate0_files.json")


def _route_checks(data, compiled):
    from .urban_geometry import route as shortest_route, Street

    checks = list(compiled["checks"])
    defining_checks = tuple(checks)
    if not checks or any(len(check["nodes"]) != 2 for check in checks):
        raise ValueError("Gate 0 requires registered origin–destination probes")
    cases = {(tuple(check["nodes"]), tuple(check.get("closed", []))) for check in checks}
    for check in defining_checks:
        nodes = check["nodes"][::-1]
        if (tuple(nodes), tuple(check.get("closed", []))) not in cases:
            checks.append({**check, "id": check["id"] + "_reverse", "nodes": nodes,
                           "path": check["path"][::-1]})

    route = data["calibration"]["controllable_geometry"]["core_link"]
    usual = next(check for check in defining_checks if not check.get("closed") and route in check["must_use"])
    for alternate in defining_checks:
        closed = alternate.get("closed", [])
        if route not in closed or alternate["nodes"] != usual["nodes"]:
            continue
        for direction, reverse in (("uphill", False), ("downhill", True)):
            has_access = usual["nodes"][::-1] if reverse else usual["nodes"]
            for probe, nodes, kind in ((usual, has_access, "permitted"),
                                       (alternate, has_access[::-1], "diverted")):
                other_closed = [edge for edge in closed if edge != route]
                suffix = alternate["id"].removeprefix("station_to_food_")
                path = probe["path"] if nodes == probe["nodes"] else probe["path"][::-1]
                checks.append({**probe, "id": f"{direction}_{suffix}_{kind}", "nodes": nodes,
                               "closed": other_closed, "path": path,
                               "direction": {"route": route, "travel": direction},
                               "forbidden": [route] if kind == "diverted" else []})

    edges = [Street(row, data["nodes"]) for row in data["links"]]
    portals = {row["id"]: row["node"] for row in data["portals"]}
    for street in ("north", "south"):
        west, east = (portals[f"{street}_{side}"] for side in ("west", "east"))
        distance, path = shortest_route(edges, west, east, set())
        for direction, nodes, expected_path in (("eastbound", [west, east], path),
                                                ("westbound", [east, west], path[::-1])):
            checks.append({"id": f"{street}_street_{direction}", "nodes": nodes,
                           "length_m": round(distance, 3), "path": expected_path})

    ids = [check["id"] for check in checks]
    if len(ids) != len(set(ids)) or any(not name.replace("_", "").isalnum() for name in ids):
        raise ValueError("Gate 0 checks require unique, safe IDs")
    return checks


def run_gate0(root, folder, scene):
    """Verify frozen geometry hashes, and reopen the project for each native branch."""
    from .urban_geometry import compile_scene

    model, geometry = (root / scene[name] for name in ("model", "geometry"))
    if sha(model) != scene["model_sha256"] or sha(geometry) != scene["geometry_sha256"]:
        raise ValueError("Gate 0 frozen geometry SHA-256 mismatch")
    if (folder / "gate0_provenance.json").is_file():
        return verify_gate0(folder, scene)
    if not CONSOLE.is_file():
        raise ValueError(f"MassMotionConsole was not found at {CONSOLE}")
    version = subprocess.check_output(
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
         "(Get-Item -LiteralPath $env:CROWD_CONTROL_GATE0_CONSOLE).VersionInfo.FileVersion"],
        env={**os.environ, "CROWD_CONTROL_GATE0_CONSOLE": str(CONSOLE)}, text=True,
    ).strip()
    if version != scene["engine_version"]:
        raise ValueError(f"Gate 0 requires MassMotion {scene['engine_version']}; found {version}")

    data = read(geometry)
    compiled, _ = compile_scene(data)
    checks = _route_checks(data, compiled)
    worker = Path(__file__).with_name("urban_gate0_sdk.py")
    pieces = [{key: part[key] for key in ("id", "role", "geometry", "node") if key in part}
              for part in compiled["pieces"] if part["role"] in {"route", "floor", "test_portal", "portal"}]
    job = {"mode": "gate0", "folder": str(folder.resolve()), "model": str(model.resolve()),
           "geometry": str(geometry.resolve()), "model_sha256": scene["model_sha256"],
           "geometry_sha256": scene["geometry_sha256"], "engine_version": version,
           "engine_sha256": sha(CONSOLE), "simulation_threads": THREADS, "seed": SEED,
           "worker_sha256": sha(worker), "compiler_sha256": sha(Path(__file__).with_name("urban_geometry.py")),
           "orchestrator_sha256": sha(Path(__file__)), "pieces": pieces, "checks": checks}
    with exclusive(folder):
        run_native_job(folder, job, [check["id"] + ".mmdb" for check in checks],
                       worker, "CROWD_CONTROL_URBAN_GATE0")
        freeze(folder / "gate0_provenance.json", {name: sha(folder / name) for name in ARCHIVE_FILES})
        return verify_gate0(folder, scene)


def verify_gate0(folder, scene):
    """Verify a complete native archive without launching MassMotionConsole."""
    provenance = read(folder / "gate0_provenance.json")
    if set(provenance) != set(ARCHIVE_FILES) or any(sha(folder / name) != value for name, value in provenance.items()):
        raise ValueError("Gate 0 job, launch log or output seal changed")
    job = read(folder / "gate0_job.json")
    seal = read(folder / "gate0_files.json")
    checks = {check["id"]: check for check in job["checks"]}
    if (not checks or len(checks) != len(job["checks"])
            or any(not name.replace("_", "").isalnum() for name in checks)):
        raise ValueError("Gate 0 archived check IDs are invalid")
    receipt_name = "gate0_receipt.json"
    expected_files = {receipt_name, *(name + ".mmdb" for name in checks)}
    if set(seal) != expected_files or any(sha(folder / name) != value for name, value in seal.items()):
        raise ValueError("Gate 0 receipt or native database changed")

    receipt = read(folder / receipt_name)
    pins = {name: scene[name] for name in ("model_sha256", "geometry_sha256", "engine_version")}
    pins["simulation_threads"] = job["simulation_threads"]
    pins.update(seed=SEED, engine_sha256=job["engine_sha256"], worker_sha256=job["worker_sha256"])
    if (receipt["success"] is not True or pins["simulation_threads"] not in (scene["simulation_threads"], THREADS)
            or any(receipt[name] != value or job[name] != value for name, value in pins.items())
            or receipt["console_log"] != "gate0.log"):
        raise ValueError("Gate 0 receipt does not match frozen scene and engine pins")
    outcomes = {row["id"]: row for row in receipt["checks"]}
    if set(outcomes) != set(checks) or len(outcomes) != len(receipt["checks"]):
        raise ValueError("Gate 0 receipt is missing a registered route check")
    for name, check in checks.items():
        row = outcomes[name]
        denied = set(check.get("closed", []) + check.get("forbidden", []))
        if (row["pass"] is not True or row["sqlite_quick_check"] != "ok"
                or [row["origin"], row["destination"]] != check["nodes"]
                or row["spawned"] != 1 or row["arrived"] != 1 or row["seed"] != SEED
                or row["simulation_threads"] != pins["simulation_threads"] or row["direction"] != check.get("direction")
                or row["required_routes_missing"] or row["closed_or_forbidden_entries"] != dict.fromkeys(denied, 0)
                or row["database"] != name + ".mmdb" or row["database_sha256"] != seal[row["database"]]):
            raise ValueError(f"Gate 0 route check {name} did not meet the registered criteria")
    return receipt
