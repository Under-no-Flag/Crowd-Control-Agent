"""Measure local occupancy, queuing and passage directly from a reopened Bund database."""
import csv
from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path
import struct

from crowd_control_agent.simulation.bund_visits import SENSORS, gate_access, in_zone, visits
from crowd_control_agent.analysis.bund_queue import entrance_queue


def changes(rows):
    frames = defaultdict(list)
    for aid, frame, name in rows:
        frames[frame].append((aid, name))
    return frames


def measure(job, out, mm):
    cfg = job["config"]
    cut, end = cfg["issue_s"], cfg["end_s"]
    layout = json.loads(Path(job["layout"]).read_bytes())
    ports = {**layout["portals"], **cfg.get("activity_portals", {})}
    channels = {name: int(n) for n, row in layout["network"]["channel_passages"].items()
                for name in row["connections"]}
    endpoints = {}
    for row in layout["network"]["connections"]:
        if row["name"] in channels and row.get("explicit_goal_lines"):
            lines = sorted(row["explicit_goal_lines"], key=lambda line:sum(p[1] for p in line)/len(line))
            endpoints[row["name"]] = [[(p[0],p[2]) for p in line] for line in lines]
    deck, lower = "MainPlatform", "LowerPromenade"
    schedule = job.get("visitors")
    if schedule is None:
        schedule = visits(cfg, job["world"], job["seed"])
    created, departed, begun, left, identities = {}, {}, {}, {}, {}
    with (out / "events.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            aid, ix, t = [int(row[n]) for n in ("id", "visit", "second")]
            if identities.setdefault(aid, ix) != ix:
                raise ValueError("Visitor identity changed")
            destination = {"birth": created, "exit": departed, "view": begun, "leave_view": left}[row["event"]]
            if aid in destination:
                raise ValueError("Duplicate visit event")
            destination[aid] = t
    if set(identities.values()) != set(range(len(schedule))) or len(created) != len(schedule):
        raise ValueError("Incomplete boundary roster")
    for aid, ix in identities.items():
        row = schedule[ix]
        if (created[aid] != row["at"]+1 or (aid in begun and not row["view"])
                or (aid in left and not begun[aid] < left[aid])
                or (aid in departed and row["view"] and not left.get(aid, end+1) <= departed[aid])):
            raise ValueError("Inconsistent visit clocks")
    database = out / "waterfront.mmdb"
    data = (out/"archive_states.json").read_bytes()
    if hashlib.sha256(data).hexdigest() != job["archive_states_sha256"]:
        raise ValueError("Native interval input changed")
    states = json.loads(data)
    floors, targets = changes(states["floors"]), changes(states["targets"])
    population = {int(k):n for k,n in states["population"].items()}
    if set(states["identities"]) != set(created):
        raise ValueError("Native population and visitor roster differ")
    ends = json.loads((out/"run_receipt.json").read_bytes())["gate_ends"]
    for side, (name, gate_end) in enumerate(zip(("BC_Ramp07_1","BC_Ramp07_3"), ends)):
        observed = {k:state for obj, start, stop, state in states["gates"][gate_end] if obj == name
                    for k in range(start, stop+1) if k < end}
        if any(observed.get(k) != (2 if gate_access(cfg, job["control"], k)[side] else 0) for k in range(end)):
            raise ValueError("Native gate history differs from the command at "+name)
    counts = Counter()
    decisions, active_target, detours = {}, {}, {}
    region_streak, longest = {}, Counter()
    physical_entries, channel_counts = Counter(), Counter()
    runtime_entries = defaultdict(list)
    archive_entries = defaultdict(list)
    with (out/"crossings.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            t, aid, ch, side = int(row["second"]), int(row["id"]), int(row["channel"]), row["side"]
            runtime_entries[aid,ch,side].append(t)
            if cfg.get("control_at_s",cut) <= t-1 < cfg.get("control_at_s",cut)+cfg["control_s"] and ch == 7:
                physical_entries[side] += 1
                if not gate_access(cfg, job["control"], t-1)[side == "down"]:
                    counts["closed_entries"] += 1
    peak = tail_m = max_inflight = 0
    queue_peaks = Counter()
    prehash = hashlib.sha256()
    per_person = defaultdict(Counter)
    db = mm.Database.open(str(database))
    if db.get_frame_rate() != 1 or db.get_last_frame()+1 < end:
        raise ValueError("Invalid native clock")
    surface, target = {}, {}
    exits_by_t, births_by_t, view_exits = Counter(departed.values()), Counter(created.values()), Counter(left.values())
    totals = Counter()
    with (out/"archive_counts.csv").open("w", newline="") as fh, (out/"routes.csv").open("w", newline="") as rh:
        frames, routes = csv.writer(fh), csv.writer(rh)
        frames.writerow(["second", *SENSORS, "live", "viewing", "blocked", "other_travel", "in_detour",
                         "waiting_tail_m", "peak_cell", "exits", "starts_after_view"])
        routes.writerow(["second", "id", "event", "origin_channel", "target_channel", "side"])
        for k in range(end):
            t = k+1
            old_surface = {aid: surface.get(aid) for aid, _ in floors[k]}
            surface.update(floors[k])
            target.update(targets[k])
            obs, bins, approaches = Counter(), Counter(), defaultdict(list)
            frame_tail = 0.0
            for a in db.get_frame_data(k):
                aid = a.get_agent_id()
                p = a.get_position()
                xyz = p.get_x(), p.get_y(), p.get_z()
                floor, waypoint = surface.get(aid), target.get(aid)
                if not floor or aid not in identities:
                    raise ValueError("Missing native surface or visitor")
                for sensor, spot in SENSORS.items():
                    obs[sensor] += int(in_zone(xyz, floor, ports[spot], cfg["sensor_radius_m"]))
                if t <= cut:
                    prehash.update(struct.pack("<ii3d", t, aid, *xyz))
                voluntary = begun.get(aid, end+1) <= k < left.get(aid, end+1)
                if begun.get(aid) == t:
                    spot = ports[schedule[identities[aid]]["view"]]
                    if not in_zone(xyz, floor, spot, cfg["view_radius_m"] + 0.15):
                        raise ValueError("Sightseeing started outside its viewing area")
                side = "up" if floor == lower else "down"
                channel = channels.get(waypoint) if floor in (deck, lower) else None
                if not voluntary and channel is not None and waypoint in endpoints:
                    approaches[waypoint,side].append((aid, xyz[0], xyz[2], a.get_speed()))
                obs["live"] += 1
                state = "viewing" if voluntary else "other_travel"
                obs[state] += 1
                if t > cut:
                    per_person[aid][state] += 1
                bins[floor, math.floor(xyz[0]/cfg["cell_m"]), math.floor(xyz[2]/cfg["cell_m"])] += 1
                if voluntary or begun.get(aid) == t:
                    active_target.pop(aid, None)
                    detours.pop(aid, None)
                elif channel:
                    old = active_target.get(aid)
                    if old and old != channel:
                        routes.writerow([t, aid, "switch", old, channel, side])
                        detours[aid] = (old, channel, t)
                        if t > cut:
                            counts["switches"] += 1
                    active_target[aid] = channel
                old = old_surface.get(aid)
                entered = channels.get(floor)
                if old in (deck, lower) and entered is not None:
                    side = "up" if old == lower else "down"
                    archive_entries[aid,entered,side].append(k)
                    routes.writerow([k, aid, "enter", "", entered, side])
                    active_target.pop(aid, None)
                    detour = detours.pop(aid, None)
                    if detour and detour[1] == entered:
                        routes.writerow([t, aid, "arrive_alternative", detour[0], entered, side])
                        if t > cut:
                            counts["alternative_arrivals"] += 1
                    if t > cut:
                        channel_counts[str(entered)] += 1
            queues = Counter()
            for (waypoint,side), agents in approaches.items():
                blocked, length = entrance_queue(agents, endpoints[waypoint][int(side == "down")], cfg)
                obs["blocked"] += len(blocked)
                queues[f"{channels[waypoint]}_{side}"] += len(blocked)
                obs["other_travel"] -= len(blocked)
                frame_tail = max(frame_tail, length)
                if t > cut:
                    for aid in blocked:
                        per_person[aid]["blocked"] += 1
                        per_person[aid]["other_travel"] -= 1
            for aid in list(detours):
                if departed.get(aid) == t:
                    del detours[aid]
            totals["created"] += births_by_t[t]
            totals["exits"] += exits_by_t[t]
            if obs["live"] != population[k] or obs["live"] != sum(obs[n] for n in ("viewing","blocked","other_travel")):
                raise ValueError("Replayed population is inconsistent")
            # The archive frame includes people removed at this step's exit event.
            if obs["live"] != totals["created"]-totals["exits"]+exits_by_t[t]:
                raise ValueError("Native birth/exit boundary disagrees at "+str(t))
            max_cell = max(bins.values(), default=0)
            if t > cut:
                for entrance, number in queues.items():
                    queue_peaks[entrance] = max(number, queue_peaks[entrance])
                counts.update({s:obs[s] for s in ("viewing","blocked","other_travel")})
                tail_m = max(tail_m, frame_tail)
                peak = max(peak, max_cell)
                max_inflight = max(max_inflight, len(detours))
                limit = cfg["cell_m"]**2 * cfg["service_reference_people_per_m2"]
                region_streak = {cell: region_streak.get(cell, 0)+1 for cell, n in bins.items() if n > limit}
                for cell, duration in region_streak.items():
                    region = "upper" if cell[0] == deck else ("lower" if cell[0] == lower else "other")
                    longest[region] = max(longest[region], duration)
            if t in (cut, end):
                decisions[str(t)] = {**{s:obs[s] for s in ("live","viewing","blocked","other_travel")},
                                     "in_detour":len(detours), "completed": totals["exits"]}
            frames.writerow([t, *[obs[s] for s in SENSORS], obs["live"], obs["viewing"], obs["blocked"],
                             obs["other_travel"], len(detours), round(frame_tail,3), max_cell,
                             totals["exits"], view_exits[t]])
    del db
    # RTree transition timestamps also include the step ending at the final archive boundary.
    for aid, new in floors[end]:
        old = surface.get(aid)
        if old in (deck, lower) and new in channels:
            archive_entries[aid,channels[new],"up" if old == lower else "down"].append(end)
    if runtime_entries != archive_entries:
        mismatches = [(key, runtime_entries.get(key), archive_entries.get(key))
                      for key in set(runtime_entries) | set(archive_entries)
                      if runtime_entries.get(key) != archive_entries.get(key)]
        raise ValueError("Live and archived entrance transitions differ: "+repr(mismatches[:4]))
    with (out/"visits.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["visit", "birth_s", "view_begin_s", "view_end_s", "exit_s", "viewing_s", "blocked_s", "other_travel_s"])
        for aid, ix in sorted(identities.items(), key=lambda pair:pair[1]):
            w.writerow([ix, created[aid], begun.get(aid), left.get(aid), departed.get(aid),
                        *[per_person[aid][s] for s in ("viewing","blocked","other_travel")]])
    if counts["closed_entries"]:
        raise ValueError("A visitor entered channel 7 in a prohibited direction: "+str(dict(physical_entries)))
    return {"different": 0, "history_sha256": prehash.hexdigest(), "births": len(created), "exits": len(departed),
            "view_starts":len(begun), "peak_view_departures":max(view_exits.values(), default=0),
            "snapshots":decisions, "service":dict(counts), "longest":dict(longest), "peak_cell":peak,
            "max_tail_m":tail_m, "max_in_detour":max_inflight,
            "entrance_queue_peaks":dict(queue_peaks), "verified_crossings":sum(map(len, runtime_entries.values())),
            "channel_entries":dict(channel_counts), "study_entries_during_control":dict(physical_entries)}
