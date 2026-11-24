"""Match native crossings at the study connection to each visitor's earlier service-area permit."""
from collections import Counter, defaultdict
import csv

from run_paper_b_b5_network import OUT, cells, key, load, locations, save, sha


def scan(cell):
    folder, branch = locations(cell)
    cfg = load(folder / "effective_config.json")
    receipt = load(OUT / "receipts/evaluation" / (key(cell) + ".json"))
    for name in ("b5_crossings.csv", "b5_events.csv"):
        if sha(branch / name) != receipt["outputs"][name]:
            raise ValueError("Physical section inputs differ from the native receipt")
    start = cfg["cutoff_s"]
    end = start + cfg["control_s"]
    channel = cfg["study_channel"]
    with (branch / "b5_events.csv").open(newline="") as stream:
        permits = {
            int(row["agent"]): (int(row["second"]), int(row["target"]), int(row["side"]))
            for row in csv.DictReader(stream) if row["kind"] == "admit"
        }
    bins = Counter()
    timing = Counter()
    with (branch / "b5_crossings.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            t = int(row["second"])
            if not start < t <= end or row["target"] != str(channel) or row["origin"] not in ("lower", "upper"):
                continue
            side = int(row["origin"] == "upper")
            bins[t, side] += 1
            permit = permits.get(int(row["agent"]))
            if permit is None or permit[0] >= t:
                timing["no_earlier_first_trip_permit"] += 1
            elif (permit[1], permit[2]) != (channel, side):
                timing["different_first_trip_edge_or_direction"] += 1
            elif permit[0] < start:
                timing["same_direction_before_control"] += 1
            else:
                timing["same_direction_during_control"] += 1
    return dict(entries=sum(bins.values()), peak_per_direction_second=max(bins.values(), default=0),
                direction_seconds_above_one=sum(v > 1 for v in bins.values()), permit_timing=dict(timing))


def main():
    source = OUT / "results.json"
    native = load(source)["summary"]["bund"]["action_checks"]
    branches = defaultdict(list)
    for cell in cells("evaluation"):
        if cell[0] == "bund":
            branches[cell[-1]].append(scan(cell))
    totals = {}
    for action, group in branches.items():
        timing = Counter()
        for record in group:
            timing.update(record["permit_timing"])
        entries = sum(r["entries"] for r in group)
        if entries != sum(native[action]["native_entries"]) or entries != timing.total():
            raise ValueError("Physical crossings disagree with the independent native archive")
        totals[action] = dict(entries=entries, peak_per_direction_second=max(r["peak_per_direction_second"] for r in group),
            direction_seconds_above_one=sum(r["direction_seconds_above_one"] for r in group), permit_timing=dict(timing))
    target = OUT / "section/check.json"
    save(target, dict(native_results=sha(source), analysis=sha(__file__), summary=totals))
    print(target)


if __name__ == "__main__":
    main()
