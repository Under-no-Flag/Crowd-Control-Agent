"""Read-only checks on registered crossing waves, separate from official scoring.

A positive early_excess proves a violation from completed passages or grid samples
before the second wave. A negative value says nothing about queue length.
"""
from contextlib import closing
import csv
import hashlib
from pathlib import Path
import sqlite3

import numpy as np

from ..evaluation.waterfront.audit import intervals, require, roll
from ..evaluation.waterfront.crossing import classify
from ..evaluation.waterfront.measures import SAMPLES, grid_metrics, lookup
from ..provenance import digest, read, sha


def persistence_diagnostics(rows, members, cfg, seconds):
    """Reclassify the whole group, changing the two persistence tests together."""
    result = {}
    for value in seconds:
        if type(value) is not int or value <= 0 or value in result:
            raise ValueError("Expected distinct positive integer durations")
        test = classify(rows, members, dict(cfg, persistence_s=value))
        require(test["qualified"], "Unqualified group has no sensitivity classification")
        result[value] = test["diagnostic"]
    return result


def _before(samples, locations, ids, passages, job, stop, cfg):
    fps = job["fps"]
    cut = job["prefix"] * fps
    sec = (samples["frame"] - cut) // fps
    density = {name: grid_metrics(samples, locations == code, sec, cfg)["sustained"]
               for name, code in ids.items()}
    # An entry just before the cut must not rely on a completion after it.
    early = [r for r in passages if r[-1] < stop * fps]
    refs = cfg["service_reference_60s"]
    counts = {ch: roll(early, fps, stop, ch)["peak"] for ch in refs}
    best = max(counts, key=lambda ch: counts[ch] / refs[ch])
    face = max(density, key=density.get)
    exceeded = density[face] >= cfg["persistence_s"] or counts[best] > refs[best]
    points = samples[np.lexsort((samples["idx"], samples["frame"]))]
    return dict(samples_sha256=hashlib.sha256(points.tobytes()).hexdigest(),
                early_density_s=density[face], surface=face, early_peak=counts[best],
                facility=best, early_excess=exceeded)


def _branch(folder, row, job, cfg, split, tail):
    seal = read(folder / "gate1_files.json")
    require(sha(folder / "gate1_files.json") == row["seal_sha256"] and
            all(sha(folder / fn) == seal[fn] for fn in ("events.csv", "samples.bin", "people.mmdb"))
            and sha(folder / "passages.csv") == row["passages_sha256"],
            f"Changed inputs at {folder}")
    fps = job["fps"]
    cut = job["prefix"] * fps
    stop = tail[2]
    boundary = cut + stop * fps
    with (folder / "events.csv").open(encoding="utf8", newline="") as stream:
        events = list(csv.DictReader(stream))
    entries = {int(e["agent"]): (int(e["index"]), int(e["frame"]))
               for e in events if e["event"] == "in"}
    born = {i: frame for i, frame in entries.values() if i >= split}
    exits = [int(e["index"]) for e in events if e["event"] == "out" and int(e["index"]) >= split]
    require(set(born) == set(range(split, split + sum(tail[:2]))) and min(born.values()) >= boundary,
            f"Wrong arrival wave at {folder}")
    require(len(set(exits)) == len(exits) and set(exits) <= set(born) and
            (not row["clean"] or len(exits) == len(born)), f"Inconsistent exits at {folder}")
    data = np.memmap(folder / "samples.bin", mode="r", dtype=SAMPLES)
    samples = data[(data["frame"] >= cut) & (data["frame"] < boundary)]
    require((samples["idx"] < split).all(), f"Early appearance of second wave at {folder}")
    uri = (folder / "people.mmdb").resolve().as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as db:
        floors = intervals(db, "CurrentFloorStatesRTree", "CurrentFloor")
    ids = {n: i + 1 for i, n in enumerate(cfg["grid_surfaces"])}
    locations = lookup(samples, floors, entries, ids, cut + job["duration"] * fps + 2)
    with (folder / "passages.csv").open(encoding="utf8", newline="") as stream:
        passages = [(int(r["roster"]), r["link"], int(r["side"]),
                     int(r["entry_frame_relative"]), int(r["finish_frame_relative"]))
                    for r in csv.DictReader(stream)]
    metrics = _before(samples, locations, ids, passages, job, stop, cfg)
    return dict(**metrics, first_roster=digest(job["rows"][:split]),
                tail_count=len(born), tail_exits=len(exits),
                first_tail_s=(min(born.values()) - cut) / fps,
                last_tail_s=(max(born.values()) - cut) / fps)


def before_second_wave(folder):
    """Recompute early evidence from a full native output folder. No writes or runs."""
    folder = Path(folder)
    plan = read(folder / "probe_plan.json")
    result = read(folder / "results.json")
    cfg = plan["protocol"]
    require(cfg["itineraries"] == "paired_crossing_waves" and
            result["plan_sha256"] == digest(plan) and set(result["branches"]) == set(plan["jobs"]),
            "Expected a complete evaluated two-wave plan")
    branches = {}
    for key, row in result["branches"].items():
        if key == "checks/open":
            continue
        job = read(folder / key / "gate1_job.json")
        require(digest(job) == plan["jobs"][key], f"Changed job at {key}")
        head, tail = plan["preset"]["waves"][int(key.split("/")[0][1:])]
        split = plan["summary"]["initial"] + sum(head[:2])
        branches[key] = _branch(folder / key, row, job, cfg, split, tail)
    return dict(plan_sha256=result["plan_sha256"], result_sha256=sha(folder / "results.json"),
                branches=branches)
