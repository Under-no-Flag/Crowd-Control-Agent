"""Development oracle. A witness always refers to one registered native branch."""
import csv
from collections import Counter
from math import floor
import sqlite3

from .benchmark import comparison


def station_capacity(folder, config):
    start, end = config["evaluation_seconds"]
    width = 2 * (config["stair_rail_centre_m"] - config["stair_rail_half_thickness_m"])
    window = config["flow_window_s"]
    flow_limit = floor(config["one_way_stair_people_per_minute_m"] * width * window / 60)
    x, z = config["hall_x_absolute_m"], config["hall_z_m"]
    limit = floor((x[1]-x[0]) * (z[1]-z[0]) / config["queue_area_m2_per_person"])
    with (folder/"frames.csv").open(newline="") as stream:
        frames = {int(r["second"]): r for r in csv.DictReader(stream)}
    # The native SDK logs second t at archive frame t-1. Count the first hall
    # frame of each completed stair-to-hall traversal, never the permit issue.
    database = (folder/"station.mmdb").as_uri() + "?mode=ro"
    with sqlite3.connect(database, uri=True) as db:
        pairs = db.execute("""
          SELECT o.ObjectName, n.ObjectName, CAST(d.FirstFrame AS INT)+1
          FROM CurrentFloorStatesRTree s JOIN ObjectDB o ON o.ObjectID=s.CurrentFloor
          JOIN CurrentFloorStatesRTree d ON d.AgentID=s.AgentID AND d.FirstFrame=s.LastFrame+1
          JOIN ObjectDB n ON n.ObjectID=d.CurrentFloor
          WHERE o.ObjectName IN ('WestStair','EastStair')
        """).fetchall()
    arrivals = Counter()
    for stair, destination, second in pairs:
        if destination != stair.replace("Stair","TicketHall"):
            raise ValueError("Stair direction changed; one-way planning assumption requires review")
        arrivals[stair, second] += 1
    results = {}
    for side in ("West", "East"):
        streak = longest = peak = 0
        for t in range(start, end+1):
            count = int(frames[t][side.lower()])
            peak = max(peak,count)
            streak = streak+1 if count > limit else 0
            longest = max(longest,streak)
        flow = max(sum(arrivals[side+"Stair",s] for s in range(t-window+1,t+1))
                   for t in range(start+window-1,end+1))
        results[side] = dict(peak=peak, sustained_s=longest, max_completed_per_window=flow)
    return dict(hall_limit=limit, stair_limit=flow_limit, sides=results,
                passes=all(r["sustained_s"] < config["occupancy_duration_s"]
                           and r["max_completed_per_window"] <= flow_limit for r in results.values()))


def certificate(site, controls, count, rows, capacity):
    base, *actions = controls
    passed = {a: [] for a in actions}
    failed = {a: [] for a in actions}
    physical = {}
    for (w,a), row in sorted(rows.items()):
        if site == "station":
            ok = capacity[w,a]["passes"]
        elif site == "gorge":
            ok = max(row["streak"]) < 10
        else:
            ok = row["spatial_pass"]
        physical[w,a] = ok
        if a == base:
            continue
        if site != "bund_waterfront" and (w,base) not in rows:
            continue
        admissible = ok and (site == "bund_waterfront" or comparison(site,row,rows[w,base])["passes"])
        (passed if admissible else failed)[a].append(w)
    common = [a for a in actions if len(passed[a]) == count]
    reversal = {a: [passed[a][0], failed[a][0]] for a in actions if passed[a] and failed[a]}
    if common:
        label = "common_admissible_alternative"
    elif all(failed.values()) and reversal:
        label = "no_common_alternative_with_reversal"
    elif len(rows) == count * len(controls):
        label = "other_no_common_alternative" if any(physical.values()) else "all_controls_overloaded"
    else:
        label = "unresolved"
    return dict(category=label, common=common, reversals=reversal, passes=passed, failures=failed,
                physical_passes=sum(physical.values()), measured_cells=len(rows), full_cells=count*len(controls))


def next_cell(controls, count, rows, result, paired=True):
    base, *actions = controls
    # Probe the original two pilot extremes first, then balance the remaining index gaps.
    order = [0,count-1]
    gaps = [(0,count-1)]
    for lo,hi in gaps:
        if hi-lo > 1:
            mid = (lo+hi)//2
            order.append(mid)
            gaps.extend([(lo,mid),(mid,hi)])
    options = []
    for i,a in enumerate(actions):
        passes, fails = result["passes"][a],result["failures"][a]
        eligible = [w for w in order if (w,a) not in rows or paired and (w,base) not in rows]
        if not eligible:
            continue
        w = eligible[0]
        # Pursue a still-possible common control; after each has failed, seek any pass.
        priority = (bool(fails), -len(passes) if not fails else len(fails), i)
        options.append((priority, w, base if paired and (w,base) not in rows else a))
    if options:
        _,w,a = min(options)
        return w,a
    return next((w,base) for w in order if (w,base) not in rows)
