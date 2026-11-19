"""Freeze and run the two-zone native development matrix; check native and local evidence."""
import argparse
import csv
import hashlib
import json
import os
import shutil
import sqlite3
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INSTALL = Path("C:/Program Files/Oasys/MassMotion 11.0")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def validate(cfg):
    required = set(("status model seed threads frame_rate history_start_s cutoff_s evaluation_s grid_columns "
                    "grid_rows grid_spacing_m minimum_active_exclusive internal_request_window_s "
                    "external_arrival_window_s external_people_per_direction_per_s world_requests_per_s "
                    "admission_capacity_per_s queue_limit_per_direction_people receiver_strip_depth_m "
                    "receiver_cell_width_m observation primary secondary").split())
    optional = {"service_location", "queue_feedback_measure", "transferable_slots_per_s",
                "extra_service_interval_by_world","layout","history_requests_per_side_s","remaining_dwell_s",
                "postcutoff_order_seed","delayed_feedback","history_rates_per_side"}
    if required-cfg.keys() or cfg.keys()-required-optional:
        raise ValueError("Missing or unrecognized service experiment configuration fields")
    if "delayed_feedback" in cfg:
        from paper_b_queue_feedback import validate_feedback
        validate_feedback(cfg["delayed_feedback"],cfg)
    if cfg["frame_rate"] != 1 or cfg["history_start_s"] != 1 or cfg["cutoff_s"] < 2:
        raise ValueError("This runner records 1 Hz history beginning at second 1")
    n = cfg["grid_columns"]*cfg["grid_rows"]
    if n <= cfg["minimum_active_exclusive"] or min(cfg["grid_spacing_m"], cfg["evaluation_s"]) <= 0:
        raise ValueError("Invalid population, geometry or evaluation window")
    if cfg.get("service_location", "origin") not in ("origin", "receiver"):
        raise ValueError("Unknown service location")
    if max(cfg["internal_request_window_s"], cfg["external_arrival_window_s"]) > cfg["evaluation_s"]:
        raise ValueError("The entire release schedule must fit within the evaluation")
    demand, supply = cfg["world_requests_per_s"], cfg["admission_capacity_per_s"]
    if not demand or "baseline" not in supply:
        raise ValueError("Missing worlds or baseline capacity")
    for pair in list(demand.values())+list(supply.values()):
        if len(pair) != 2 or any(type(n) != int or n < 0 for n in pair):
            raise ValueError("Each pair must contain two nonnegative integer counts per second")
    warm = cfg.get("history_requests_per_side_s", 0)
    if type(warm) != int or warm < 0 or cfg.get("layout", "rectangle") not in ("rectangle","buffer_corridor_receivers"):
        raise ValueError("Invalid dynamic history or layout")
    history_requests = 2*warm*(cfg["cutoff_s"]-1)
    if "history_rates_per_side" in cfg:
        rates = cfg["history_rates_per_side"]
        if (warm or not isinstance(rates, list) or len(rates) != cfg["cutoff_s"]-1
                or any(type(rate) != int or rate < 0 for rate in rates)):
            raise ValueError("A history profile requires one nonnegative count per side per second and no scalar warmup")
        history_requests = 2*sum(rates)
    if "postcutoff_order_seed" in cfg and type(cfg["postcutoff_order_seed"]) != int:
        raise ValueError("postcutoff_order_seed must be an integer")
    delays = cfg.get("remaining_dwell_s", {})
    if delays and (set(delays) != set(demand) or any(type(d) != int or d < 0 or
                  d+cfg["internal_request_window_s"] > cfg["evaluation_s"] for d in delays.values())):
        raise ValueError("Residual dwell must be specified for every world and fit the evaluation")
    if any(history_requests+sum(v)*cfg["internal_request_window_s"] > n for v in demand.values()):
        raise ValueError("Scheduled initial requests exceed initial visitors")
    intervals = cfg.get("extra_service_interval_by_world", {})
    if intervals and (set(intervals) != set(demand) or any(type(v) != int or v < 1 for v in intervals.values())):
        raise ValueError("Supply delivery intervals must cover every world")
    if "queue_feedback_measure" in cfg or "transferable_slots_per_s" in cfg:
        rule = cfg.get("queue_feedback_measure")
        slots = cfg.get("transferable_slots_per_s")
        if (cfg.get("service_location") != "receiver" or rule not in supply or type(slots) != int
                or not 0 <= slots <= min(supply[rule])):
            raise ValueError("Feedback requires receiver queues and a valid capacity transfer")


def branch(exp, cfg, scenario):
    world, measure = scenario
    out = exp/world/measure
    out.mkdir(parents=True, exist_ok=False)
    env = dict(os.environ, PAPER_B_ALLOCATION_BRANCH=str(out))
    command = [str(INSTALL/"MassMotionConsole.exe"), "--project", str(INSTALL/"Examples/Journey_Simple.mm"),
               "--scriptfile", str(exp/"paper_b_service_allocation_sdk.py")]
    start = time.monotonic()
    with (out/"console.log").open("wb") as stream:
        process = subprocess.run(command, env=env, stdout=stream, stderr=subprocess.STDOUT,
                                 creationflags=subprocess.CREATE_NO_WINDOW)
    write(out/"process.json", dict(command=command, exit_code=process.returncode,
                                    elapsed_s=time.monotonic()-start))
    result = json.loads((out/"native.json").read_text())
    if process.returncode or not result["success"]:
        raise RuntimeError(str(out) + " " + str(result))
    db = out/"result.mmdb"
    with sqlite3.connect(db.as_uri()+"?mode=ro", uri=True) as conn:
        if conn.execute("PRAGMA quick_check").fetchone() != ("ok",):
            raise ValueError("Invalid .mmdb")
    with (out/"frames.csv").open() as stream:
        frames = [{key: int(value) for key, value in row.items()} for row in csv.DictReader(stream)]
    times = list(range(cfg["cutoff_s"], cfg["cutoff_s"]+cfg["evaluation_s"]+1))
    assert [r["second"] for r in frames] == times
    assert frames[0]["active"]+frames[0]["completed_a"]+frames[0]["completed_b"] == cfg["grid_columns"]*cfg["grid_rows"]
    assert min(r["active"] for r in frames) == result["min_active"] > cfg["minimum_active_exclusive"]
    peaks = [max(r["q_a"], r["q_b"]) for r in frames]
    limit = cfg["queue_limit_per_direction_people"]
    last = frames[-1]
    assert last["requests_a"]+last["requests_b"] == (
        2*sum(cfg.get("history_rates_per_side", [cfg.get("history_requests_per_side_s",0)]*(cfg["cutoff_s"]-1)))
        + cfg["internal_request_window_s"]*sum(cfg["world_requests_per_s"][world])
        + 2*cfg["external_people_per_direction_per_s"]*cfg["external_arrival_window_s"])
    extra = {}
    if cfg.get("service_location") == "receiver":
        assert all(r["requests_a"]+r["requests_b"] == r["approaching"]+r["q_a"]+r["q_b"]+
                   r["walking"]+r["completed_a"]+r["completed_b"] for r in frames)
        extra = dict(peak_any_strip=max(max(r["strip_a"], r["strip_b"]) for r in frames),
                     queued_outside_peak=max(r["queued_outside_strip"] for r in frames),
                     final_approaching=last["approaching"])
    return dict(world=world, measure=measure, **result, **extra, peak_queue=max(peaks),
                overflow_seconds=sum(p>limit for p in peaks[1:]),
                exposure_person_s=sum(max(r["q_a"]-limit, 0)+max(r["q_b"]-limit, 0) for r in frames[1:]),
                last_queue=last["q_a"]+last["q_b"], walking=last["walking"],
                peak_reception_cell=max(r["reception_cell_peak"] for r in frames),
                replay=str((out/"replay.mm").relative_to(exp)))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("experiment", type=Path)
    parser.add_argument("--config", type=Path, default=ROOT/"config/paper_b_service_allocation_native.json")
    args = parser.parse_args()
    cfg = json.loads(args.config.read_text(encoding="utf-8"))
    validate(cfg)
    exp = args.experiment.resolve()
    exp.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(args.config, exp/"effective_config.json")
    sources=[Path(__file__), ROOT/"scripts/paper_b_service_allocation_sdk.py"]
    if "delayed_feedback" in cfg:
        sources.extend(ROOT/"scripts"/name for name in ("paper_b_queue_feedback.py","paper_b_baseline_decisions.py"))
    for path in sources:
        shutil.copyfile(path, exp/path.name)
    if json.loads((exp/"effective_config.json").read_text()) != cfg:
        raise RuntimeError("Configuration changed during freeze")
    matrix = [(w, m) for w in cfg["world_requests_per_s"] for m in cfg["admission_capacity_per_s"]]
    write(exp/"manifest.json", dict(protocol="development", scenarios=matrix,
          version_output=subprocess.check_output(["powershell", "-NoProfile", "-Command",
          "(Get-Item '"+str(INSTALL/"MassMotionConsole.exe")+"').VersionInfo.ProductVersion"]).decode().strip(),
          frozen_sha256={p.name:sha(p) for p in exp.iterdir() if p.is_file()}))
    rows = [branch(exp, cfg, matrix[0])]
    print("completed", matrix[0], flush=True)
    with ThreadPoolExecutor(max_workers=2) as pool:
        for scenario, row in zip(matrix[1:], pool.map(lambda pair: branch(exp, cfg, pair), matrix[1:])):
            rows.append(row)
            print("completed", scenario, flush=True)
    for key in ("history_sha256", "full_history_sha256", "public_rows"):
        assert len({r[key] for r in rows}) == 1, key
    write(exp/"summary.json", rows)


if __name__ == "__main__":
    main()
