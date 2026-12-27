"""Compact, time-resolved maps from verified native Track A trajectories."""

import csv
import gzip
from collections import Counter
from math import floor
from zipfile import ZIP_DEFLATED, ZipFile

from ..provenance import digest, read, sha


def bin_tracks(source, ledger, fps, cell_m, points):
    """One-second bins (s-1, s], full cells centred at (index + 1/2) * cell_m."""
    counts = Counter()
    live = Counter()
    for frame, person, x, y, z, speed, obj, activity, _ in source:
        f = int(frame)
        live[f] += 1
        counts[(f - 1) // fps + 1, floor(float(x) / cell_m), floor(float(y) / cell_m)] += 1
        if f % (5 * fps) == 0:
            points.writerow([f // fps, person, x, y, z, speed, obj, activity])
    if live != Counter({int(row["frame"]): int(row["live"]) for row in ledger}):
        raise ValueError("Frame counts differ from native ledger")
    return counts


def collect(folder, cell_m, preset):
    plan = read(folder / "plan.json")
    audit = read(folder / "verification.json")
    if plan["preset"] != preset or set(plan["cells"]) != set(audit):
        raise ValueError("Replay manifest mismatch")
    dest = folder / "heatmap.zip"
    with ZipFile(dest.with_suffix(".tmp"), "w", ZIP_DEFLATED, compresslevel=6) as z:
        for item in ("plan.json", "verification.json"):
            z.write(folder / item, item)
        for key, rec in audit.items():
            branch = folder / key
            if not (
                rec["score_match"]
                and rec["facilities_match"]
                and all(rec["matches"][f] for f in ("events.csv", "ledger.csv", "observations.json"))
            ):
                raise ValueError(f"Unverified replay {key}")
            job = read(branch / "gate1_job.json")
            if digest(job) != plan["cells"][key]["job_sha256"]:
                raise ValueError("Job changed")
            for name in ("ledger.csv", "trajectories.csv.gz", "events.csv", "gate1_receipt.json"):
                if sha(branch / name) != rec["products"][name]:
                    raise ValueError(f"Product changed: {key}/{name}")
            fps = job["fps"]
            with (
                (branch / "ledger.csv").open() as ledger,
                gzip.open(branch / "trajectories.csv.gz", "rt", newline="") as stream,
                (branch / "points_5s.csv").open("w", newline="") as pts,
            ):
                tracks = csv.reader(stream)
                next(tracks)
                points = csv.writer(pts)
                points.writerow(["time_s", "person", "x_m", "y_m", "z_m", "speed_m_s", "object", "activity"])
                bins = bin_tracks(tracks, csv.DictReader(ledger), fps, cell_m, points)
            with (branch / "grid_1s.csv").open("w", newline="") as g:
                rows = csv.writer(g)
                rows.writerow(["end_s", "x_center_m", "y_center_m", "person_frames", "mean_people_m2"])
                for (t, x, y), n in sorted(bins.items()):
                    rows.writerow([t, (x + 0.5) * cell_m, (y + 0.5) * cell_m, n, n / (fps * cell_m**2)])
            for name in (
                "grid_1s.csv",
                "points_5s.csv",
                "events.csv",
                "gate1_receipt.json",
                "gate1_process.json",
            ):
                z.write(branch / name, key + "/" + name)
    dest.with_suffix(".tmp").replace(dest)
    return dict(file=str(dest), sha256=sha(dest), size=dest.stat().st_size)
