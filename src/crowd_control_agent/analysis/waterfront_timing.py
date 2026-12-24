"""Export per-cell and per-seed diagnostics after revalidating a timing release."""
from copy import copy
import csv

from ..experiments.waterfront import timing
from ..provenance import read, sha


def tables(out, cfg, summary):
    branches, cells = [], []
    for hid, h in timing.design(cfg).items():
        cell = summary["cells"][hid]
        east, west = h["state"]["eastbound_people"], h["state"]["westbound_people"]
        window = h["demand"]["crossing_window_s"]
        common = dict(preset=cfg["id"], east=east, west=west, window_s=window,
                      crossing_people_per_min=round((east + west) * 60 / window, 2))
        pooled = cell["pooled"]
        feasible = cell["feasible"]
        best = min(feasible, key=lambda a: pooled[a]["cost"]) if feasible else ""
        row = dict(common, feasible="|".join(feasible), min_cost_feasible=best)
        for a in cfg["actions"]:
            v = pooled[a]
            row[a + "_grade"] = v["grade"]
            row[a + "_hard"] = "|".join(v["hard"])
            row[a + "_events"] = "|".join(v["events"])
            row[a + "_reasons"] = "|".join(v["reasons"])
            row[a + "_mean_cost_s"] = round(v["cost"], 2)
            row[a + "_mean_saved_s"] = round(-v["delta"], 2)
            seed_rows = []
            for seed in cfg["seeds"]:
                key = f"{hid}/{seed}/{a}"
                rec = read(out / "scores" / key / "result.json")
                view = cell["by_seed"][str(seed)][a]
                native = rec["receipt"]["receipt"]
                queues = rec["stats"]["queues"]
                grid = rec["stats"]["surface"]
                spill = max(queues, key=lambda q: queues[q]["spill_s"])
                dense = max(grid, key=lambda g: grid[g]["sustained"])
                seed_rows.append(dict(
                    common, seed=seed, action=a, effective=rec["score"]["effective"],
                    grade=view["grade"], reasons="|".join(view["reasons"]),
                    hard="|".join(view["hard"]), events="|".join(view["events"]),
                    cost_s=view["cost"], saved_s=round(-view["delta"], 2),
                    north_peak_60s=rec["flows"]["N"]["peak"], south_peak_60s=rec["flows"]["S"]["peak"],
                    north_post_peak_60s=rec["flows"]["N"]["post"], south_post_peak_60s=rec["flows"]["S"]["post"],
                    max_tail_m=max(q["peak_tail"] for q in queues.values()),
                    longest_spill_s=queues[spill]["spill_s"], spill_location=spill if queues[spill]["spill_s"] else "",
                    longest_dense_s=grid[dense]["sustained"], dense_location=dense if grid[dense]["sustained"] else "",
                    bidirectional_120s_blocks=sum(all(x) for x in rec["cycles"]),
                    born=native["born"], exits=native["exits"], remaining=native["remaining"],
                    outside=native["outside"], residual=native["max_mass_residual"],
                    reversals=native["anomalies"].get("reversals", 0),
                    prefix_sha256=native["prefix_sha256"], packet_sha256=rec["packet_sha256"],
                    roster_sha256=native["population_sha256"], mmdb_sha256=native["native_database_sha256"]))
            row[a + "_hard_seeds"] = sum(bool(x["hard"]) for x in seed_rows)
            row[a + "_feasible_seeds"] = sum(x["grade"] in ("C1", "C2") for x in seed_rows)
            for metric in ("north_peak_60s", "south_peak_60s", "longest_spill_s", "longest_dense_s"):
                row[a + "_" + metric] = max(x[metric] for x in seed_rows)
            branches.extend(seed_rows)
        cells.append(row)
    return cells, branches


def crossings(out, cfg):
    """Retain timing inside a crossing separately from entry flux and approach queues."""
    rows = []
    for hid in timing.design(cfg):
        for seed in cfg["seeds"]:
            for a in cfg["actions"]:
                key = f"{hid}/{seed}/{a}"
                rec = read(out / "scores" / key / "result.json")
                path = out / "t" / key
                ledger = path / "frames.csv"
                if sha(ledger) != rec["receipt"]["products"]["frames.csv"]:
                    raise ValueError("Changed frame ledger")
                with ledger.open() as stream:
                    frames = list(csv.DictReader(stream))
                with (path / "passages.csv").open() as stream:
                    events = [(int(i), ch, int(side), int(t), int(f))
                              for i, ch, side, t, f in list(csv.reader(stream))[1:]]
                for ch in ("N", "S"):
                    if timing.b.audit.roll(events, 5, 1500, ch) != rec["flows"][ch]:
                        raise ValueError("Changed crossing throughput")
                    intervals = [(t, f) for _, name, _, t, f in events if name == ch]
                    # Entry uses lo-1 and finish uses hi, both relative to the issue frame.
                    times = sorted(f - t for t, f in intervals)
                    count = len(times)
                    rows.append(dict(
                        cell=hid, seed=seed, action=a, crossing=ch, completed_passages=count,
                        mean_s=round(sum(times) / (5 * count), 2) if count else None,
                        max_s=max(times, default=0) / 5, longer_than_60s=sum(t > 300 for t in times),
                        inside_at_300s=sum(t <= 1500 < f for t, f in intervals),
                        inside_at_600s=sum(t <= 3000 < f for t, f in intervals),
                        last_finish_s=max((f for _, f in intervals), default=0) / 5,
                        domain_live_before_reopen=int(frames[3899]["live"]),
                        max_outside=max(int(r["outside"]) for r in frames),
                        passages_sha256=sha(path / "passages.csv")))
    return rows


def command(args, cfg):
    verify = copy(args)
    verify.stage = "verify"
    result = timing.command(verify, cfg)
    out = args.out.resolve()
    summary = read(out / "release.json")["summary"]
    exports = dict(zip(("cells", "branches"), tables(out, cfg, summary), strict=True))
    if (out / "t").is_dir():
        exports["crossings"] = crossings(out, cfg)
    for name, rows in exports.items():
        with (out / (name + ".csv")).open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    return result
