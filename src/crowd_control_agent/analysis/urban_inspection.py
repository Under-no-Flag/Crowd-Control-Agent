"""Replay delayed field-inspection counts from the uninterrupted baseline branches."""

import csv
import gzip
from collections import Counter
from itertools import product


def counts_at_times(folder, job, sensors, seconds):
    frame_times = {second * job["fps"]: second for second in seconds}
    values = Counter()
    surfaces = {name: set(objects) for name, objects in sensors.items()}
    last = max(frame_times)
    with gzip.open(folder/"trajectories.csv.gz", "rt", newline="", encoding="utf8") as stream:
        for row in csv.DictReader(stream):
            frame = int(row["frame"])
            if frame > last:
                break
            if frame not in frame_times:
                continue
            for name, objects in surfaces.items():
                if row["object"] in objects:
                    values[name, frame_times[frame]] += 1
    return values


def compare_sites(left, right, sensors, waits, issue, period, lags):
    variants = {"clean": (0, 0), "bounded_15pct_error": (0, .15), "late": (4, 0), "missing": (0, 0)}
    output = []
    for wait, name, (variant, (delay, error)) in product(waits, sensors, variants.items()):
        now = issue + wait
        last = (now - lags[name] - delay) // period * period
        available = last + lags[name] + delay
        if variant == "missing":
            row = {"observed_at": None, "available_at": None, "left": None, "right": None, "distinct": None}
        else:
            a, b = left[name, last], right[name, last]
            low, high = min(a, b), max(a, b)
            row = {"observed_at": last, "available_at": available, "left": a, "right": b,
                   "distinct": bool(high * (1 - error) > low * (1 + error))}
        output.append({"wait_s": wait, "sensor": name, "variant": variant, **row})
    return output
