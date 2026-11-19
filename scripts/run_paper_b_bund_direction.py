"""Freeze a paired directional guidance experiment on the existing Bund reference network."""
import argparse
import hashlib
import json
import os
import random
import shutil
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from shapely import contains_xy
from shapely.geometry import box, shape

from paper_b_pilot import ROOT, CONSOLE, dump
from paper_b_subset_layout import derive


def read(path):
    return Path(path).read_text(encoding="utf-8")


def load(path):
    return json.loads(read(path))


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def seed_floor(floor, bounds, cfg, rng):
    region = shape(floor["polygon"]).intersection(bounds).buffer(-cfg["edge_margin_m"])
    x0, z0, x1, z1 = region.bounds
    x, z = np.meshgrid(np.arange(x0, x1, cfg["grid_spacing_m"]), np.arange(z0, z1, cfg["grid_spacing_m"]))
    inside = contains_xy(region, x, z)
    points = list(zip(x[inside], z[inside]))
    rng.shuffle(points)
    if len(points) < cfg["initial_per_level"]:
        raise ValueError("Not enough valid positions on " + floor["name"])
    points = np.asarray(points[:cfg["initial_per_level"]])
    heights = np.full(len(points), np.inf)
    vertices = np.asarray(floor["vertices"])
    for face in floor["faces"]:
        a, b, c = vertices[face]
        u, w = b-a, c-a
        det = u[0]*w[2]-u[2]*w[0]
        if abs(det) < 1e-10:
            continue
        dx, dz = points[:, 0]-a[0], points[:, 1]-a[2]
        s, t = (dx*w[2]-dz*w[0])/det, (u[0]*dz-u[2]*dx)/det
        valid = (s >= -1e-8) & (t >= -1e-8) & (s+t <= 1+1e-8)
        heights[valid] = np.minimum(heights[valid], a[1]+s[valid]*u[1]+t[valid]*w[1])
    if not np.isfinite(heights).all():
        raise ValueError("Sampling escaped the native floor mesh")
    return np.column_stack((points[:, 0], heights, points[:, 1])).tolist()


def prepare(exp, cfg_path):
    cfg = load(cfg_path)
    fields = set(("status source_project behavior_config camera_config channels study_channel controls cutoff_s "
                  "history_s control_s horizon_s initial_per_level request_block_s world_first_rates_up_down "
                  "minimum_active_exclusive grid_spacing_m edge_margin_m seed threads native_hz response outcomes").split())
    dynamic = "warmup_requests" in cfg
    possible_fields = fields | ({"warmup_requests"} if dynamic else set())
    if "history_only" in cfg:
        if cfg["history_only"] is not True or not dynamic or cfg["controls"]!=["two_way"] or len(cfg["world_first_rates_up_down"])!=1:
            raise ValueError("History-only calibration needs one unchanged dynamic reference")
        possible_fields.add("history_only")
    if "remaining_dwell_at_cutoff_s" in cfg:
        possible_fields.add("remaining_dwell_at_cutoff_s")
        dwell = cfg["remaining_dwell_at_cutoff_s"]
        if (not dynamic or cfg["controls"] != ["two_way"] or
                set(dwell) != set(cfg["world_first_rates_up_down"]) or
                any(type(v) != int or not 0 <= v < cfg["horizon_s"] for v in dwell.values())):
            raise ValueError("Fixed-policy dwell experiment needs one registered latent duration per world")
    if set(cfg) != possible_fields or cfg["status"] != "development" or cfg["channels"] != [4,5,6,7,8]:
        raise ValueError("Unsupported protocol fields, status or channel set")
    for key in ("cutoff_s","history_s","control_s","horizon_s","initial_per_level","request_block_s",
                "minimum_active_exclusive","threads","seed","native_hz"):
        if type(cfg[key]) != int or cfg[key] <= 0:
            raise ValueError(key+" must be a positive integer")
    if (cfg["grid_spacing_m"] <= 0 or cfg["edge_margin_m"] <= 0
            or 2*cfg["initial_per_level"] <= cfg["minimum_active_exclusive"]):
        raise ValueError("Invalid sampling geometry or initial population")
    if cfg["native_hz"] != 1 or not 0 < cfg["control_s"] < cfg["horizon_s"]:
        raise ValueError("Unsupported timing")
    warm = cfg.get("warmup_requests", {"duration_s": 0, "per_level_per_s": 0})
    if dynamic and (set(warm) != {"duration_s","per_level_per_s"} or
                    any(type(v) != int or v <= 0 for v in warm.values()) or warm["duration_s"] >= cfg["cutoff_s"]):
        raise ValueError("Warmup must be shared, after birth and before the decision")
    reserved = warm["duration_s"] * warm["per_level_per_s"]
    for rates in cfg["world_first_rates_up_down"].values():
        if len(rates)!=2 or any(type(n)!=int or n<=0 for n in rates) or reserved+sum(rates)*cfg["request_block_s"] != cfg["initial_per_level"]:
            raise ValueError("Release schedule must include every initial visitor")
    if 2*cfg["request_block_s"] > cfg["horizon_s"] or cfg["history_s"]+1 >= cfg["cutoff_s"]:
        raise ValueError("Incomplete request/history windows")
    if cfg["controls"] not in ([["two_way"], ["two_way", "up_only", "down_only"]] if dynamic else [["two_way", "up_only", "down_only"]]) or cfg["study_channel"] not in cfg["channels"]:
        raise ValueError("Unsupported guidance matrix")
    exp.mkdir(parents=True, exist_ok=False)
    layout_file = derive(ROOT, exp, {"base_behavior_config": cfg["behavior_config"]})
    layout = load(ROOT/layout_file)
    areas = load(exp/"geometry/research_areas.json")
    x0, z0, x1, z1 = shape(areas["areas"][0]["geometry"]).bounds
    bounds = box(-1e5, z0, 1e5, z1)
    rng = random.Random(cfg["seed"])
    seeds = []
    for floor_name, end in [("LowerPromenade", "low"), ("MainPlatform", "high")]:
        floor = next(f for f in layout["network"]["floors"] if f["name"] == floor_name)
        pos = seed_floor(floor, bounds, cfg, rng)
        approaches = {ch: layout["portals"][layout["events"]["channel_"+str(ch)][end]]["position"]
                      for ch in cfg["channels"]}
        for x, y, z in pos:
            ranked = sorted(approaches, key=lambda ch: (x-approaches[ch][0])**2+(z-approaches[ch][2])**2)
            seeds.append([floor_name, [x,y,z], ranked, rng.choice(["exit_west","exit_henan"])])
    dump(exp/"geometry/visitors.json", seeds)
    dump(exp/"effective_config.json", cfg)
    snapshot = exp/"source_snapshot"
    snapshot.mkdir()
    for name in ["paper_b_bund_direction_sdk.py", "run_paper_b_bund_direction.py",
                 "paper_b_observations.py", "paper_b_visibility_blender.py", "verify_paper_b_replays_sdk.py",
                 "verify_paper_b_observation_contract.py", "paper_b_subset_layout.py"]:
        shutil.copy2(ROOT/"scripts"/name, snapshot/name)
    files = [ROOT/cfg["source_project"], ROOT/cfg["camera_config"], ROOT/"config/reference_camera_overrides.json",
             ROOT/"artifacts/bund_behavior/build_report.json", exp/"geometry/visitors.json", ROOT/layout_file,
             exp/"effective_config.json", *snapshot.iterdir()]
    branches = []
    for world in cfg["world_first_rates_up_down"]:
        for control in cfg["controls"]:
            branch = exp/world/control
            path = branch/"run_config.json"
            dump(path, dict(output_dir=str(branch), t0_s=cfg["cutoff_s"], history_s=cfg["history_s"],
                            world=world, control=control))
            branches.append(str(path))
            files.append(path)
    hashes = {str(p.relative_to(ROOT)):sha(p) for p in files}
    dump(exp/"manifest.json", dict(branches=branches, effective_protocol=cfg, input_hashes=hashes,
                                   native_budget=len(branches), independent_validation=False))
    return branches


def run_one(exp, path):
    cfg = load(exp/"effective_config.json")
    branch = Path(path).parent
    args = [str(CONSOLE), "--project", str(ROOT/cfg["source_project"]),
            "--scriptfile", str(exp/"source_snapshot/paper_b_bund_direction_sdk.py")]
    env = dict(os.environ, BUND_EXPERIMENT=str(exp), BUND_BRANCH=str(branch), BUND_REPO=str(ROOT))
    started = time.time()
    with (branch/"console.log").open("xb") as log:
        run = subprocess.run(args, env=env, stdout=log, stderr=subprocess.STDOUT,
                             creationflags=subprocess.CREATE_NO_WINDOW)
    dump(branch/"process_report.json", dict(exit_code=run.returncode, elapsed_s=time.time()-started, command=args))
    result = load(branch/"run_report.json")
    if run.returncode or not result["success"]:
        raise RuntimeError(str(branch)+" "+str(result))
    print(branch.parent.name, branch.name, result["minimum_active"], flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("experiment", type=Path)
    parser.add_argument("--config", type=Path, default=ROOT/"config/paper_b_bund_direction_pair.json")
    args = parser.parse_args()
    exp = args.experiment.resolve()
    branches = prepare(exp, args.config)
    run_one(exp, branches[0])
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(lambda p: run_one(exp, p), branches[1:]))
    manifest = load(exp/"manifest.json")
    if any(sha(ROOT/name) != h for name,h in manifest["input_hashes"].items()):
        raise ValueError("Frozen input changed during simulation")
    dump(exp/"native_closeout.json", dict(success=True, branches=len(branches), source_verified=True))


if __name__ == "__main__":
    main()
