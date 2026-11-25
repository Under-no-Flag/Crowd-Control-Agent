"""Publish only spatially visible counts received by the issue clock."""
import csv

from crowd_control_agent.contracts import Count, ObservationBundle


def publish(samples, task):
    available = {}
    for value in samples:
        if value.sensor not in task.visible:
            continue
        numbers = (value.people, value.observed_at_s, value.available_at_s)
        if any(type(n) is not int or n < 0 for n in numbers) or value.available_at_s < value.observed_at_s:
            raise ValueError("Invalid camera count or acquisition time")
        if value.observed_at_s > task.cutoff_s or value.available_at_s > task.issue_s:
            continue
        key = (value.sensor, value.observed_at_s)
        if key in available and available[key] != value:
            raise ValueError(f"Conflicting observations for {key}")
        available[key] = value
    if not available:
        raise ValueError("No visible counts available at this issue time")
    return ObservationBundle(tuple(sorted(available.values())))


def read_public(path, task):
    with path.open(encoding="utf8", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != ["sensor", "observed_at_s", "available_at_s", "people"]:
            raise ValueError("Unexpected columns in public camera input")
        return publish((Count(int(r["observed_at_s"]), int(r["available_at_s"]), r["sensor"], int(r["people"]))
                        for r in reader), task)
