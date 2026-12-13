"""Replay LKF evidence on the registered frame grid and emit oracle-v2 rows."""

from collections import Counter, defaultdict, deque
from contextlib import closing
import csv
import gzip
from itertools import groupby
from math import floor, isfinite
import sqlite3

from shapely.geometry import Point, shape
from shapely.prepared import prep

from ..simulation.lkf_gate2_native import (
    APPROACHES, DIRECTIONS, Policy, QUEUE_SPEED_M_S, RESERVE, RESERVE_LINKS, WaveMeter, crossing, side,
)
from .urban_oracle_v2 import build_facility_exceedance_summary

QUALITY = frozenset({"paired_inputs", "initialization_complete", "accounting_valid", "safety_complete",
                     "cost_complete", "actuation_valid", "isolation_valid"})


def _phase(t, issue, stop):
    if t is None:
        return "none"
    return "pre_control" if t < issue else "during_control" if t < stop else "post_control"


class Episodes:
    """Track persistence at a fixed cell, not the most congested moving cell."""

    def __init__(self, required_frames):
        self.required = required_frames
        self.last = {}
        self.longest = self.cumulative = 0
        self.first = None

    def add(self, frame, keys):
        active = {}
        for key in keys:
            start = self.last.get(key, frame)
            run = frame - start + 1
            active[key] = start
            self.longest = max(self.longest, run)
            if run >= self.required:
                self.first = start if self.first is None else min(self.first, start)
        self.cumulative += bool(active)
        self.last = active

    def row(self, facility, metric, value, threshold, fps, issue, stop, **fields):
        start = None if self.first is None else (self.first - 1) / fps
        return dict(facility=facility, metric=metric, value=value, threshold=threshold,
                    exceedance=start is not None, first_exceed_s=start, phase=_phase(start, issue, stop),
                    max_continuous_s=self.longest / fps, cumulative_s=self.cumulative / fps,
                    grid_complete=True, **fields)


def flow_lines(scene, layout):
    """Actual finite width cross-sections orthogonal to the compiled route."""
    from shapely.geometry import LineString
    from math import hypot

    result = {}
    edges = {e["id"]: e for e in layout["links"]}
    route_refs = set(scene["zones"]["A"]["routes"])
    route_refs.update(s["ref"][6:] for k in ("public_sensors", "verification_only_sensors")
                      for s in scene["observations"][k] if s["ref"].startswith("route_"))
    for edge in sorted(route_refs):
        a, b = layout["endpoints"][edge]["midpoints"]
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = hypot(dx, dy)
        cx, cy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        width = edges[edge]["width"]
        # Canonical finite measurement width is the registered clear width,
        # not the entire extended sidewalk or an infinite portal-plane.
        nx, ny = -dy / length, dx / length
        line = [(cx - nx*width/2, cy - ny*width/2), (cx + nx*width/2, cy + ny*width/2)]
        # A route's extended sidewalk may be unequal either side of its
        # centerline; refuse measures with any substantial off-surface span.
        segment = LineString(line)
        if segment.difference(shape(layout["masks"]["route_" + edge]).buffer(.015)).length > .05:
            raise ValueError(f"LKF flow line exceeds walkable width for {edge}")
        result[edge] = {"line": line, "width_m": width}
    return result


class RollingFlow:
    def __init__(self, fps, window_s, diagnostic_s, width_m):
        self.fps, self.width = fps, width_m
        self.windows = [(s * fps, s, deque(), Counter()) for s in (window_s, diagnostic_s)]
        self.peaks = [Counter(), Counter()]

    def update(self, frame, counts, score):
        results = []
        for i, (window, seconds, history, total) in enumerate(self.windows):
            history.append(counts)
            total.update(counts)
            if len(history) > window:
                total.subtract(history.popleft())
            # A partial window must not be scaled up as if it were full.
            values = {k: total[k] * 60 / (seconds * self.width) for k in ("a_to_b", "b_to_a")}
            values["total"] = sum(values.values())
            if score and len(history) == window:
                for k, v in values.items():
                    self.peaks[i][k] = max(self.peaks[i][k], v)
            results.append(values)
        return results[0]


def _int(row, name):
    return int(row[name])


def measure(frames, scene, layout, capacity, action, *, fps, expected_frames, lines=None):
    """Consume (frame, ledger, positions) in order; reject incomplete evidence."""
    issue = scene["issue_s"]
    stop = issue + scene["control_assumptions"]["control_duration_s"]
    fc, dc, lc, qc = (capacity[k] for k in ("rolling_flow", "density", "low_speed", "queue_storage"))
    lines = lines if lines is not None else flow_lines(scene, layout)
    policy = Policy(action, issue * fps, stop * fps, fps)
    area = scene["zones"]["A"]
    ref = {"route_" + name: (name, dc["slope_turn_people_m2"]) for name in area["routes"]}
    ref.update({"floor_" + name: (name, density) for names, density in
                ((area["slope_turn_floors"], dc["slope_turn_people_m2"]),
                 (area["flat_merge_floors"], dc["flat_merge_people_m2"])) for name in names})
    density = {name: Episodes(dc["min_duration_s"] * fps) for name, _ in ref.values()}
    speed = {name: Episodes(lc["min_duration_s"] * fps) for name, _ in ref.values()}
    qs = {name: Episodes(qc["spillback_min_duration_s"] * fps) for name in layout["queues"]}
    physical_queues = {name: prep(shape(row["clip"])) for name, row in layout["queues"].items()}
    flow = {name: RollingFlow(fps, fc["window_s"], fc["diagnostic_s"], lines[name]["width_m"]) for name in area["routes"]}
    flow_episodes = {name: Episodes(1) for name in flow}
    speeds_min = defaultdict(lambda: lc["speed_m_s"])
    peak_dens, peak_spill = Counter(), Counter()
    critical_flow = {name: (0., 0., fc["balanced_people_min_m"] *
                         fc["slope_factors"].get(name, 1)) for name in flow}
    peak_zones, zone_person_frames, queue_person_frames, tail_person_frames = Counter(), Counter(), Counter(), Counter()
    prior, prior_counts = {}, dict.fromkeys(("desired", "born", "departed", "exit_errors"), 0)
    cost_frames = 0
    last = 0
    wave = WaveMeter(policy)
    gate_states, gate_changes, wave_wait, b_wave_wait = {}, [], Counter(), Counter()
    release = RESERVE_LINKS[1]
    watched = [(edge, "a_to_b") for edge in policy.metered_approaches]
    if policy.wave:
        watched += [(edge, "b_to_a") for edge in APPROACHES] + [("diag_s1", "a_to_b")]
    reserve_objects = {"floor_" + RESERVE, *("route_" + edge for edge in RESERVE_LINKS)}
    queue_edges = {**{edge: edge for edge in APPROACHES}, RESERVE: release}
    approach_objects = {edge: {"route_" + edge, "floor_" + layout["endpoints"][edge]["nodes"][0]}
                        for edge in policy.metered_approaches}
    prior_forward = set()
    for frame, ledger, positions in frames:
        if frame != last + 1 or frame > expected_frames or _int(ledger, "frame") != frame:
            raise ValueError("Missing or unordered LKF frame")
        last = frame
        live, outside = _int(ledger, "live"), _int(ledger, "outside")
        cumulative = {k: _int(ledger, k) for k in prior_counts}
        if (any(v < prior_counts[k] for k, v in cumulative.items()) or
                min(live, outside) < 0 or _int(ledger, "residual") != 0 or
                cumulative["desired"] != cumulative["born"] + outside or
                cumulative["born"] != cumulative["departed"] + cumulative["exit_errors"] + live or
                cumulative["exit_errors"] or len(positions) != live):
            raise ValueError("LKF per-frame conservation or trace population mismatch")
        prior_counts = cumulative
        scored = frame > issue * fps
        movement_frame = frame - 1
        permit = wave.allows(movement_frame)
        draining = (policy.reserve and movement_frame >= policy.stop and
                    any(obj in reserve_objects for _, obj in prior.values()))
        for edge, direction in watched:
            opened = policy.open(edge, direction, movement_frame, permit=permit, draining=draining)
            if gate_states.get((edge, direction)) != opened:
                gate_states[edge, direction] = opened
                gate_changes.append([movement_frame, edge, direction, opened])
        cells, low, queue, spill, crossings, zones = (defaultdict(Counter) for _ in range(6))
        current = {}
        forward = set()
        activity_counts = Counter()
        wave_entries, frame_wait = Counter(), Counter()
        for row in positions:
            aid = _int(row, "roster_index")
            p = (float(row["x_m"]), float(row["y_m"]))
            obj, status, pace = row["object"], row["activity"], float(row["speed_m_s"])
            if (aid in current or not all(isfinite(v) for v in (*p, float(row["z_m"]), pace)) or pace < 0 or
                    obj not in layout["masks"] or status not in ("voluntary_dwell", "controlled_queue", "travel")):
                raise ValueError("Invalid LKF trajectory datum")
            current[aid] = p, obj
            activity_counts[status] += 1
            if aid in prior:
                old, old_obj = prior[aid]
                if obj != old_obj and obj.startswith("route_"):
                    edge = obj[6:]
                    if edge in approach_objects:
                        a, b = layout["endpoints"][edge]["nodes"]
                        if edge in APPROACHES and old_obj == "floor_" + a:
                            forward.add(aid)
                    if policy.meters(edge, "a_to_b", movement_frame):
                        if old_obj == "floor_" + a:
                            if not gate_states[edge, "a_to_b"]:
                                raise ValueError(f"LKF metered entry on a closed gate frame: {edge} at {movement_frame}")
                            wave_entries[edge] += 1
                        elif old_obj != "floor_" + b:
                            raise ValueError("Unresolved LKF metered route entry")
                elif obj == old_obj and aid in prior_forward:
                    forward.add(aid)
                for route_obj in {obj, old_obj}:
                    edge = route_obj[6:] if route_obj.startswith("route_") else None
                    if edge in flow:
                        direction = crossing(lines[edge]["line"], old, p)
                        if direction:
                            crossings[edge]["a_to_b" if direction < 0 else "b_to_a"] += 1
            queue_name = row["approach"]
            edge = queue_edges.get(queue_name)
            if policy.wave and obj.startswith("route_") and obj[6:] in APPROACHES:
                if (queue_name == obj[6:]) != (aid in forward):
                    raise ValueError("LKF queue approach label disagrees with route direction")
            wave_waiting = (policy.meters(edge, "a_to_b", movement_frame) and
                            not gate_states[edge, "a_to_b"] and obj in approach_objects[edge] and
                            status != "voluntary_dwell" and pace < QUEUE_SPEED_M_S)
            if (status == "controlled_queue") != wave_waiting:
                raise ValueError("LKF wave waiting label disagrees with gate, approach, or speed")
            if wave_waiting:
                frame_wait[edge] += 1
            if not scored:
                continue
            in_queue_region = [name for name, reg in layout["queues"].items()
                               if obj in reg["objects"] and physical_queues[name].covers(Point(p))]
            zone = "B" if in_queue_region or obj in reserve_objects else "A" if obj in ref else "C"
            zones["all"][zone] += 1
            if queue_name in in_queue_region and status != "voluntary_dwell" and (
                    wave_waiting or pace < qc["queue_speed_m_s"]):
                q = layout["queues"][queue_name]
                queue[queue_name]["people"] += 1
                if wave_waiting:
                    b_wave_wait[queue_name] += 1
                if side(q["tail_line"], p)*q["upstream_sign"] > 0:
                    spill[queue_name]["people"] += 1
            if zone == "A" and status != "voluntary_dwell":
                name, _ = ref[obj]
                cell = tuple(floor(v / dc["grid_m"]) for v in p)
                cells[name][cell] += 1
                if status == "travel" and pace < lc["speed_m_s"]:
                    low[name][cell] += 1
                    speeds_min[name] = min(pace, speeds_min[name])
        prior, prior_forward = current, forward
        wave.record_frame(movement_frame, wave_entries)
        wave_wait.update(frame_wait)
        if (activity_counts["voluntary_dwell"] != _int(ledger, "voluntary_dwell") or
                activity_counts["controlled_queue"] != _int(ledger, "controlled_wait")):
            raise ValueError("LKF activity ledger does not match trajectories")
        if policy.wave and any(frame_wait[edge] != _int(ledger, "wave_wait_" + edge)
                               for edge in (*APPROACHES, release)):
            raise ValueError("LKF per-approach wait ledger does not match trajectories")
        for name, rolling in flow.items():
            values = rolling.update(frame, crossings[name], scored)
            if not scored or frame < fc["window_s"] * fps:
                continue
            # A window that straddles the switch still contains two-way exposure.
            window_begin = frame - fc["window_s"] * fps
            single = name in policy.one_way and window_begin >= policy.start and frame <= policy.stop
            threshold = fc["one_way_people_min_m" if single else "balanced_people_min_m"] * fc["slope_factors"].get(name, 1)
            value = values["total"]
            ratio = value / threshold
            if ratio > critical_flow[name][0]:
                critical_flow[name] = (ratio, value, threshold)
            flow_episodes[name].add(frame, ("line",) if value > threshold else ())
        if not scored:
            continue
        for zone, count in zones["all"].items():
            peak_zones[zone] = max(peak_zones[zone], count)
            zone_person_frames[zone] += count
        for _, (name, threshold) in ref.items():
            values = {k: n / dc["grid_m"]**2 for k, n in cells[name].items()}
            peak_dens[name] = max(peak_dens[name], max(values.values(), default=0))
            density[name].add(frame, [k for k, v in values.items() if v >= threshold])
            speed[name].add(frame, [k for k, n in low[name].items() if n >= lc["min_moving_people"]])
        for name in qs:
            n = spill[name]["people"]
            peak_spill[name] = max(peak_spill[name], n)
            queue_person_frames[name] += queue[name]["people"]
            tail_person_frames[name] += n
            qs[name].add(frame, ("tail",) if n >= qc["spillback_min_people"] else ())
        cost_frames += live - activity_counts["voluntary_dwell"] + outside

    if last != expected_frames:
        raise ValueError(f"Missing LKF terminal frame: {last} != {expected_frames}")
    facilities = []
    for name, threshold in ref.values():
        facilities.append(density[name].row(name, "density_people_m2", peak_dens[name], threshold, fps, issue, stop))
        facilities.append(speed[name].row(name, "low_speed_m_s", speeds_min[name], lc["speed_m_s"], fps, issue, stop))
    for name, meter in flow.items():
        ratio, value, threshold = critical_flow[name]
        facilities.append(flow_episodes[name].row(
            name, "rolling_flow_people_min_m", value, threshold, fps, issue, stop,
            window_s=fc["window_s"], max_threshold_ratio=ratio, directional_peaks=dict(meter.peaks[0]),
            diagnostic_window_s=fc["diagnostic_s"], diagnostic_peaks=dict(meter.peaks[1])))
    for name, episodes in qs.items():
        facilities.append(episodes.row(name, "spillback_people", peak_spill[name], qc["spillback_min_people"],
                                       fps, issue, stop, queue_person_s=queue_person_frames[name]/fps,
                                       wave_wait_person_s=b_wave_wait[name]/fps,
                                       beyond_tail_person_s=tail_person_frames[name]/fps))
    remaining = prior_counts["desired"] - prior_counts["departed"]
    return dict(facility_summaries=build_facility_exceedance_summary(facilities),
                margin=int(any(r["exceedance"] for r in facilities)),
                J=cost_frames/fps + scene["evaluation_window"]["terminal_unserved_weight_s"] * remaining,
                terminal_unserved=remaining, peak_zone_people={k: peak_zones[k] for k in "ABC"},
                zone_person_s={k: zone_person_frames[k]/fps for k in "ABC"}, terminal_counts=prior_counts,
                wave_audit={**wave.summary(), "wave_approach_denied_frames": dict(wave_wait),
                            "wave_red_phase_entries": 0, "state_changes": gate_changes, "watched": watched})


def read_frames(folder):
    with (folder/"ledger.csv").open(newline="") as f, gzip.open(folder/"trajectories.csv.gz", "rt", newline="") as g:
        trajectory = csv.DictReader(g)
        for_frame = iter(groupby(trajectory, key=lambda row: int(row["frame"])))
        frame, rows = next(for_frame, (None, ()))
        for ledger in csv.DictReader(f):
            step = int(ledger["frame"])
            people = []
            if frame == step:
                people = list(rows)
                frame, rows = next(for_frame, (None, ()))
            if frame is not None and frame < step:
                raise ValueError("Trajectory frame precedes ledger")
            yield step, ledger, people
        if frame is not None:
            raise ValueError("Trajectory exceeds ledger")


def validate_actuation(receipt, job, *, smoke, wave_audit):
    act = receipt["actuation"]
    start, stop, fps = (job[k] for k in ("issue_frame", "stop_frame", "fps"))
    policy = Policy(job["action"], start, stop, fps)
    admits = act["wave_approach_admissions"]
    deliveries = sum(admits.values())
    reserve = set(act["reserve_entries"])
    discharges = set(act["reserve_discharges"])
    disabled = sorted(RESERVE_LINKS) if policy.reserve is None else []
    if (any(act[k] != [] for k in ("state_errors", "forbidden_entries", "unauthorized_wave_entries")) or
            act["wave_held_at_end"] != 0 or receipt["route_audit_errors"] != 0 or
            act["disabled_connections"] != disabled or receipt["reserve_occupants_at_end"] or reserve != discharges or
            (not policy.reserve and (reserve or receipt["reserve_occupant_frames"]))):
        raise ValueError("LKF native actuation or conservation audit failed")
    # Disabled reserve links have project readback, not live gate readback.
    # Every remaining physical direction must have initialized native state.
    changes = {(frame, edge, direction): opened for frame, edge, direction, opened in act["state_changes"]}
    if any(edge in disabled for _, edge, _ in changes):
        raise ValueError("Disabled LKF reserve connection was gated")
    if any(edge in RESERVE_LINKS and direction == "b_to_a" for _, edge, direction in changes):
        raise ValueError("Unexpected native LKF reverse reserve gate readback")
    if any(act["route_entries"].get(f"{edge}:b_to_a", 0) != 0 for edge in RESERVE_LINKS):
        raise ValueError("Forbidden native LKF reverse reserve entry")
    for edge in job["endpoints"].keys() - set(disabled):
        directions = ("a_to_b",) if edge in RESERVE_LINKS else DIRECTIONS
        for direction in directions:
            if changes.get((0, edge, direction)) is not policy.open(edge, direction, 0):
                raise ValueError("Missing native LKF initial gate readback")
    for edge, permitted in policy.one_way.items():
        blocked = "b_to_a" if permitted == "a_to_b" else "a_to_b"
        if changes.get((start, edge, blocked)) is not False or changes.get((stop, edge, blocked)) is not True:
            raise ValueError("Missing native LKF one-way switch readback")
    for key, expected in wave_audit.items():
        if key not in ("state_changes", "watched") and act[key] != expected:
            raise ValueError(f"LKF wave replay disagrees with native receipt: {key}")
    watched = set(wave_audit["watched"])
    # Compare changes by frame and direction (native and replay may visit
    # physical connections in different orders within a frame).
    observed = sorted(row for row in act["state_changes"] if (row[1], row[2]) in watched)
    if observed != sorted(wave_audit["state_changes"]):
        raise ValueError("LKF replay disagrees with the native wave gate timeline")
    if policy.reserve:
        if (changes.get((start, RESERVE_LINKS[0], "a_to_b")) is not True or
                changes.get((stop-policy.reserve["minimum_remaining_s"]*fps, RESERVE_LINKS[0], "a_to_b")) is not False):
            raise ValueError("Missing native LKF reserve switch readback")
        if not reserve:
            raise ValueError("LKF reserve action had no observed use")
    if smoke and policy.wave:
        west, north = policy.wave["gated_approaches"]
        if not (admits.get(west, 0) and (admits.get(north, 0) or admits.get(RESERVE_LINKS[1], 0))):
            raise ValueError("LKF smoke did not exercise both wave approaches")
    return bool(sum(receipt["active_diverted_entries"].values()) or
                (deliveries and sum(act["wave_approach_denied_frames"].values())) or reserve)


def replay_branch(folder, job, layout, capacity, scene, receipt, *, smoke):
    with closing(sqlite3.connect((folder / "people.mmdb").resolve().as_uri() + "?mode=ro", uri=True)) as conn:
        if conn.execute("PRAGMA quick_check").fetchone() != ("ok",):
            raise ValueError("LKF native DB failed integrity checking at evaluation")
    audit_keys = ("desired_arrivals", "born", "departed", "exit_errors")
    roster = job["population"]["roster"]
    if (receipt["success"] is not True or receipt["included_in_main_denominator"] is not False or
            receipt["formal_benchmark_allowed"] is not False or receipt["frames"] != job["frames"] or
            receipt["fps"] != job["fps"] or receipt["seed"] != job["seed"] or
            receipt["action"] != job["action"]["id"] or receipt["population_sha256"] != job["population_sha256"] or
            any(receipt[k] != 0 for k in ("pending_at_initial_frame", "max_mass_residual", "exit_errors")) or
            receipt["desired_arrivals"] != len(roster)):
        raise ValueError("LKF native branch evidence failed initialization or quality checks")
    result = measure(read_frames(folder), scene, layout, capacity, job["action"], fps=job["fps"],
                     expected_frames=job["frames"], lines=job["lines"])
    if ([receipt[k] for k in audit_keys] != [result["terminal_counts"][k] for k in
                                              ("desired", "born", "departed", "exit_errors")] or
            receipt["pending_outside"] != receipt["desired_arrivals"] - receipt["born"]):
        raise ValueError("LKF terminal counts disagree with the native receipt")
    result["effective"] = validate_actuation(receipt, job, smoke=smoke, wave_audit=result.pop("wave_audit"))
    return result

