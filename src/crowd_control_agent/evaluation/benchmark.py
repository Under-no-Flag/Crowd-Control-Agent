"""Publish per-site development evidence and physically observed camera inputs."""
import csv
from collections import Counter
from datetime import datetime
from statistics import fmean, median, stdev

from crowd_control_agent.provenance import digest, exclusive, freeze, read, sha, write


def paired_crossings(usual, controlled, start, duration):
    """Compare first post-issue entry in each direction for the same exogenous visitor."""
    def entrances(folder):
        with (folder/"events.csv").open(newline="") as f:
            visitors = {r["id"]: int(r["visit"]) for r in csv.DictReader(f) if r["event"] == "birth"}
        first = {}
        with (folder/"crossings.csv").open(newline="") as f:
            for r in csv.DictReader(f):
                frame = int(r["second"]) - 1
                if frame >= start:
                    first.setdefault((visitors[r["id"]], r["side"]), (int(r["channel"]), frame))
        return first
    before, after = entrances(usual), entrances(controlled)
    counts = {"6_up": Counter(), "7_down": Counter()}
    for key, (channel, time) in before.items():
        group = f"{channel}_{key[1]}"
        if group not in counts or time >= start+duration:
            continue
        entry = after.get(key)
        dest = "no_entry_by_end" if not entry else f'{entry[0]}_{"during" if entry[1]<start+duration else "after"}'
        counts[group][dest] += 1
    return {k: dict(v) for k,v in counts.items()}


def load_envelope(directory, field_config):
    medians = []
    days = {}
    for day in field_config["days"]:
        folder = directory/day/"public"
        csv_file = folder/"observations.csv"
        contract = read(folder/"contract.json")
        cutoff = datetime.fromisoformat(contract["issue_time"])
        start = datetime.fromisoformat(contract["history_start"])
        samples = {name: [] for name in field_config["series"]}
        with csv_file.open(encoding="utf8", newline="") as stream:
            for row in csv.DictReader(stream):
                at, release = (datetime.fromisoformat(row[k]) for k in ("record_reference_time", "available_at_proxy"))
                if not start <= at <= release <= cutoff:
                    raise ValueError(f"Unexpected field clocks on {day}")
                samples[row["series"]].append(int(row["people"]))
        days[day] = {"csv_sha256": sha(csv_file), "contract_sha256": sha(folder/"contract.json"),
                     "counts": {k: {"n": len(v), "min": min(v), "median": median(v), "max": max(v)}
                                for k, v in samples.items()}}
        medians.append(days[day]["counts"]["lbs_region_2"]["median"])
    return {"days": days, "relative_waterfront_stock": [x/median(medians) for x in sorted(medians)]}


def comparison(site, row, base):
    if row["public"] != base["public"] or row["demand"] != base["demand"] or row["order"] != base["order"]:
        raise ValueError("Comparison changed the public history or visitor roster")
    if site == "station":
        passed = (all(x <= y+3 for x,y in zip(row["peak"],base["peak"],strict=True))
                  and row["exit"] >= base["exit"] and row["cost"] <= .95*base["cost"])
        return {"passes": passed, "approach_person_s_change": row["cost"]-base["cost"],
                "completed_change": row["exit"]-base["exit"]}
    if site == "gorge":
        return {"passes": max(row["streak"]) < 10 and row["exit"] >= base["exit"],
                "completed_change": row["exit"]-base["exit"], "max_streak_s": max(row["streak"])}
    delta = {w: cost-base["cost_by_terminal_weight"][w] for w,cost in row["cost_by_terminal_weight"].items()}
    return {"passes": row["spatial_pass"] and delta["60"] <= 0 and row["exits"] >= base["exits"], "service_cost_change_person_s": delta,
            "completed_change": row["exits"]-base["exits"]}


def report(args):
    if any(getattr(args, k) is not None for k in ("policy", "assessment", "initializer", "config", "workers")):
        raise ValueError("Report uses the registered cells and measurements")
    root = args.workspace.resolve()
    spec = read(root/"config/experiments/protocols/trc_sites.json")
    storage = (args.out or root/"artifacts/unified").resolve()/spec["id"]
    with exclusive(storage):
        if read(storage/"registration.json")["protocol"] != spec:
            raise ValueError("Current protocol differs from the acquired benchmark")
        pilots, history_rows = read(storage/"run.json"), read(storage/"collect.json")
        sites = {}
        for name, site in spec["sites"].items():
            items = [r for r in history_rows if r["site"] == name]
            if len(items) != site["histories"]:
                raise ValueError("Incomplete history library for "+name)
            cases = [r for r in pilots if r["site"] == name]
            for r in items+cases:
                folder = storage/name/f'h{r["history"]:02d}'/f'w{r["world"]:02d}'/r["control"]
                prefix = read(folder/"observations.json")
                if r != read(folder/"result.json") or digest(prefix) != r["public"]:
                    raise ValueError("History or verified result changed")
                if r in items:
                    for e, packet in prefix.items():
                        freeze(storage/"public"/name/e/(f'h{r["history"]:02d}.json'), packet)
            pairs = []
            for r in cases:
                if r["control"] == site["controls"][0]:
                    continue
                b, = [v for v in cases if v["history"] == r["history"] and v["world"] == r["world"]
                      and v["control"] == site["controls"][0]]
                pairs.append({"history": r["history"], "world": r["world"], "control": r["control"],
                              **comparison(name, r, b)})
                if name == "bund_waterfront":
                    folder = storage/name/f'h{r["history"]:02d}'/f'w{r["world"]:02d}'
                    cfg = read(folder/r["control"]/"run_job.json")["config"]
                    pairs[-1]["paired_entries"] = paired_crossings(folder/b["control"], folder/r["control"],
                                                                   cfg["issue_s"], cfg["control_s"])
                    pairs[-1]["control_window_counts"] = {
                        v["control"]: {"stair6": {k: v["stair6"][k] for k in ("up","down")},
                                       "ramp7": v["ramp7"], "entrance_peaks": v["entrance_peaks"]}
                        for v in (b,r)}
            def metric(r):
                if name == "bund_waterfront":
                    return r["cost_by_terminal_weight"]["60"]
                return r["cost"] if name == "station" else r["exit"]
            values = [metric(r) for r in items]
            sites[name] = {"n_histories": len(items), "unit": site["unit"], "baseline_world": 0,
                           "mean": fmean(values), "sample_sd": stdev(values),
                           "range": [min(values), max(values)], "pilot_comparisons": pairs,
                           "nonzero_readings": [min(r["nonzero"] for r in items), max(r["nonzero"] for r in items)]}
        bund = spec["sites"]["bund_waterfront"]
        field = load_envelope(root/"artifacts/paper_b_scene_bank/v1/L4", read(root/bund["field_source"]))
        levels = [round(bund["levels"][1]*k, 3) for k in field["relative_waterfront_stock"]]
        if levels != bund["levels"]:
            raise ValueError("Configured intensity multipliers differ from the registered L4 stock envelope")
        summary = {"protocol": spec["id"], "registration": sha(storage/"registration.json"), "sites": sites,
                   "field": field, "baseline_library": sha(storage/"collect.json"),
                   "qualification": sha(storage/"run.json")}
        write(storage/"summary.json", summary)
        return summary
