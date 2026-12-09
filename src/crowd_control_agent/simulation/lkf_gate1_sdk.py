"""Native LKF roster execution and per-frame audit, loaded by MassMotionConsole."""

from collections import Counter, defaultdict, deque
from contextlib import closing
import csv
import gzip
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import sys
import traceback


PASS_THROUGH = frozenset(("wyndham_onlan", "wyndham_low_turn", "diag_woon", "diag_curve"))


def configure_reserve(connections, policy, reserve_links):
    """Keep reserve links out of ordinary native pathfinding."""
    if policy.reserve is None:
        for edge in reserve_links:
            connections[edge].set_enabled(False)
            if connections[edge].is_enabled():
                raise ValueError("Native LKF reserve link did not disable: " + edge)
        return reserve_links
    # The reserve is a signed diversion, not an unguided shortcut. Penalize
    # through-routes that use it even before/after admission. An explicit seek
    # to the reserve entrance at Stanley can still use the enabled link.
    for edge in reserve_links:
        if not connections[edge].is_enabled():
            raise ValueError("Native LKF reserve link is missing from the route network: " + edge)
    connections[reserve_links[0]].set_distance_added(1000.0)
    return ()


def next_waypoint(agent, names):
    return names.get(str(agent.get_target_waypoint_id())) if agent.has_target_waypoint() else None


def free_route_is_legal(job, policy, node, target):
    end = job["portals"][target]["node"]
    seen = set()
    while node != end:
        edge, next_node = job["routing"]["free"][node][target]
        if edge is None or next_node is None or node in seen:
            raise ValueError("Incomplete or cyclic LKF free route to " + target)
        seen.add(node)
        direction = "a_to_b" if job["endpoints"][edge]["nodes"][0] == node else "b_to_a"
        if policy.one_way.get(edge, direction) != direction:
            return False
        node = next_node
    return True


def routing_phase(job, policy, node, target, frame, index):
    if not policy.one_way or not policy.active(frame):
        return "free"
    if (node == "stanley_diag" and policy.reserve_admits(frame) and
            index % policy.reserve["north_admission_stride"] == 0 and
            job["routing"]["reserve"][node][target] != job["routing"]["directed"][node][target]):
        return "reserve"
    return "free" if free_route_is_legal(job, policy, node, target) else "directed"


def route_waypoints(job, phase, node, target):
    """Follow the whole signed path, but don't target small pass-through landings."""
    if phase == "free":
        return ()
    hops = job["routing"][phase]
    end = job["portals"][target]["node"]
    seen, waypoints = {node}, []
    while node != end:
        edge, node = hops[node][target]
        if edge is None or node is None or node in seen:
            raise ValueError("Incomplete or cyclic LKF directed route to " + target)
        seen.add(node)
        if node != end and node not in PASS_THROUGH:
            waypoints.append("wp:" + node)
    return tuple(waypoints)


def set_route_tasks(mm, agent, portal, *, exit_stage, waypoints=()):
    """Queue the entire stage once; let the native engine advance its own tasks."""
    agent.clear_tasks()
    first, *rest = (*waypoints, portal)
    agent.add_task_as_active(mm.SeekPortalTask(first, True))
    for goal in rest:
        agent.add_task_as_last(mm.SeekPortalTask(goal, False))
    if exit_stage:
        agent.add_task_as_last(mm.ExitTask())


def on_frontage(point, geometry, tolerance=.25):
    """Check a visit against the full authored portal, not its tiny centroid."""
    x, y = point[:2]
    pts = geometry["vertices"]
    for face in geometry["faces"]:
        triangle = [pts[i] for i in face]
        signed = []
        for a, b in zip(triangle, triangle[1:] + triangle[:1]):
            dx, dy = b[0]-a[0], b[1]-a[1]
            signed.append((dx*(y-a[1])-dy*(x-a[0])) / (dx*dx+dy*dy)**.5)
        if min(signed) >= -tolerance or max(signed) <= tolerance:
            return True
    return False


def simulate(job, folder):
    import massmotion_11_0 as mm
    from urban_gate1_sdk import checksum, content_digest
    from lkf_gate2_native import RESERVE_LINKS, NativeGates, Policy

    for key in ("model", "geometry"):
        if checksum(job[key]) != job[key + "_sha256"]:
            raise ValueError("Changed LKF " + key)
    if content_digest(job["population"]) != job["population_sha256"]:
        raise ValueError("Changed LKF roster or release schedule")
    database = folder / "people.mmdb"
    if len(str(database.resolve())) >= 185:
        raise ValueError("Resolved people.mmdb path must be < 185 characters")
    project = mm.Project.open(job["model"])
    try:
        for journey in project.get_journeys():
            journey.set_enabled(False)
        connections = {obj.get_name()[6:]: obj for obj in [*project.get_links(), *project.get_ramps()]}
        floor_ids = {x.get_name(): x.get_id() for x in project.get_floors()}
        names = {str(x.get_id()): x.get_name() for x in project.get_objects()}
        if set(connections) != set(job["endpoints"]):
            raise ValueError("Changed native connection inventory")
        portals = {key: project.get_portal(row["id"]).get_id() for key, row in job["portals"].items()}
        policy = Policy(job["action"], job["issue_frame"], job["stop_frame"], job["fps"])
        disabled = configure_reserve(connections, policy, RESERVE_LINKS)
        gates = NativeGates(mm, connections, job["endpoints"], policy, disabled)
        project.set_working_directory(str(folder))
        project.set_start_time_in_seconds(0)
        project.set_frame_rate(job["fps"])
        project.set_duration_in_seconds(job["frames"] // job["fps"])
        opts = mm.SimulationOptions()
        opts.set_thread_count(job["simulation_threads"])
        opts.set_random_seed(job["seed"])
        opts.add_extra_goals([v for k, v in portals.items() if not k.startswith("wp:") or
                              (policy.one_way and k[3:] not in PASS_THROUGH)])
        sim = mm.Simulation.create(project, "LKFProbe", str(database), opts)
        try:
            if not sim.is_valid():
                raise ValueError(str([e.get_description() for e in sim.get_issues()]))
            result = trace(mm, sim, project.get_profile("Pedestrians").get_id(), job, folder,
                           names, floor_ids, portals, gates)
            if not sim.is_done():
                # Finalize at the exact audited observation horizon without
                # introducing unaudited simulation steps after that horizon.
                sim.stop()
        finally:
            del sim
    finally:
        project.close()
    with closing(sqlite3.connect(str(database))) as conn:
        if conn.execute("PRAGMA quick_check").fetchone() != ("ok",):
            raise ValueError("LKF people.mmdb integrity check failed")
    return dict(result, success=True, sqlite_quick_check="ok",
                included_in_main_denominator=False, formal_benchmark_allowed=False,
                native_database_sha256=checksum(database))


def trace(mm, sim, profile, job, folder, names, floors, portals, gates):
    from urban_gate1_sdk import begin_dwell, clear_point, samples, stable_bytes, checksum
    from lkf_gate2_native import APPROACHES, QUEUE_SPEED_M_S, RESERVE, RESERVE_LINKS, crossing, distance, xyz

    roster = job["population"]["roster"]
    releases = job["population"]["resident_release_frames"]
    fps, issue, stop, end = (job[k] for k in ("fps", "issue_frame", "stop_frame", "frames"))
    schedule, pending = defaultdict(list), defaultdict(deque)
    for row in roster:
        schedule[row["arrival_frame"]].append(row)
    spawn = {key: [("floor_" + key, p) for p in samples(job["portals"][key]["geometry"],
                                                       job["seed"] + i, 100)]
             for i, key in enumerate(sorted(job["external_nodes"]))}
    rows, live, previous = {}, {}, {}
    stages, last_edge, forward_approach = {}, {}, {}
    chained, reserve_orders, switch_orders = set(), set(), set()
    stage_orders, north_entries = set(), set()
    policy = gates.policy
    approach_floors = {"floor_" + job["endpoints"][edge]["nodes"][0]: edge
                       for edge in policy.metered_approaches}
    reserve_cutoff = stop - policy.reserve["minimum_remaining_s"] * fps if policy.reserve else None
    desired = born = departed = exit_errors = max_residual = missed_initial = route_errors = 0
    reserve_occupant_frames = reserve_after_control_frames = 0
    reserve_occupants = set()
    prefix = hashlib.sha256()
    observations, verification = [], []
    sensors = job["sensors"]
    counts = {x["id"]: [0, 0] for x in sensors}
    # Used to distinguish a real directed diversion from a mere order.
    active_diverted_entries = Counter()

    with (folder / "ledger.csv").open("w", newline="") as ledger_file, \
            (folder / "events.csv").open("w", newline="") as event_file, \
            gzip.open(folder / "trajectories.csv.gz", "wt", newline="") as trajectory_file:
        ledger, events, trajectories = map(csv.writer, (ledger_file, event_file, trajectory_file))
        wait_cols = (*APPROACHES, RESERVE_LINKS[1])
        ledger.writerow(["frame", "desired", "born", "departed", "exit_errors", "outside",
                         "live", "voluntary_dwell", "controlled_wait", "residual",
                         *["wave_wait_" + k for k in wait_cols]])
        events.writerow(["frame", "roster_index", "event", "from", "to", "approach"])
        trajectories.writerow(["frame", "roster_index", "x_m", "y_m", "z_m", "speed_m_s", "object",
                               "activity", "approach"])

        def note(frame, aid, event, old="", new="", approach=""):
            events.writerow([frame, rows[aid]["roster_index"], event, old, new, approach])

        def goal(aid):
            return rows[aid]["activity"] if stages[aid][0] == "visit" else rows[aid]["destination"]

        def steer(agent, aid, node, frame):
            target = goal(aid)
            phase = routing_phase(job, policy, node, target, frame, rows[aid]["roster_index"])
            waypoints = route_waypoints(job, phase, node, target)
            set_route_tasks(mm, agent, portals[target], exit_stage=stages[aid][0] == "exit",
                            waypoints=tuple(portals[key] for key in waypoints))
            chained.discard(aid)
            reserve_orders.discard(aid)
            if waypoints:
                chained.add(aid)
                note(frame, aid, "advance_reroute", node, target, " ".join(waypoints))
            if phase == "reserve":
                reserve_orders.add(aid)

        def waiting_intent(agent, aid, obj, frame):
            edge = approach_floors.get(obj)
            if edge is None or not gates.wave_closed(frame, edge):
                return ""
            if edge == RESERVE_LINKS[1]:
                return edge
            waypoint = next_waypoint(agent, names)
            if waypoint and waypoint.startswith("route_"):
                return edge if waypoint == "route_" + edge else ""
            # A closed gate can leave no native connection waypoint. Use
            # the existing route order for this landing, not the last edge.
            phase = ("reserve" if aid in reserve_orders else
                     "directed" if policy.one_way else "free")
            next_edge = job["routing"][phase][obj[6:]][goal(aid)][0]
            return edge if next_edge == edge else ""

        for frame in range(end):
            if sim.is_done():
                raise ValueError("Engine ended before the LKF evidence horizon")
            draining = bool(reserve_occupants)
            gates.prepare(sim, frame, draining)
            # An on-link walker finishes the traversal before a pending switch.
            # A committed reserve walker also keeps the outbound leg through Wellington.
            if policy.one_way and frame == issue:
                switch_orders.update(aid for aid in live if stages[aid][0] != "dwell")
            elif policy.one_way and frame == stop:
                switch_orders.update(chained)
            elif frame == reserve_cutoff:
                switch_orders.update(reserve_orders)
            for aid, agent in sorted(live.items()):
                obj = previous[aid][0]
                stage, release = stages[aid]
                if stage == "dwell" and frame >= release:
                    stages[aid] = ("exit", None)
                    note(frame, aid, "dwell_end", obj)
                    stage_orders.add(aid)
                if stages[aid][0] == "dwell" or not obj.startswith("floor_") or obj == "floor_" + RESERVE:
                    continue
                node = obj[6:]
                if (aid in stage_orders or aid in switch_orders or
                        (aid in north_entries and aid not in reserve_orders and
                         routing_phase(job, policy, node, goal(aid), frame,
                                       rows[aid]["roster_index"]) == "reserve")):
                    steer(agent, aid, node, frame)
                    switch_orders.discard(aid)
            stage_orders.clear()
            north_entries.clear()

            for row in schedule[frame]:
                pending[row["origin"]].append(row)
                desired += 1
            requests = []
            occupied = [pos for _, pos in previous.values()]
            for source in sorted(pending):
                queue = pending[source]
                while queue:
                    row = queue[0]
                    if row["initial"]:
                        support = job["resident_nodes"][source]
                        position = row["position"]
                        choice = ("floor_" + support, position)
                    else:
                        choice = clear_point(spawn[source], occupied)
                    if choice is None:
                        break
                    queue.popleft()
                    name, pos = choice
                    req = mm.AgentRequest(floors[name])
                    req.set_profile(profile)
                    req.set_position(mm.Vec3d(pos[0], pos[2], pos[1]))
                    agent = sim.request_new_agent(req)
                    requests.append((row, agent))
                    occupied.append(pos)

            new = {int(a.get_id()) for a in sim.create_agents()}
            sim.choose_agent_targets()
            intents = {aid: waiting_intent(agent, aid, previous[aid][0], frame)
                       for aid, agent in live.items() if stages[aid][0] != "dwell"
                       and previous[aid][0] in approach_floors}
            tick = sim.move_agents()
            step = frame + 1
            end_agents = {int(a.get_id()): a for a in sim.get_all_agents()}
            for row, agent in requests:
                aid = int(agent.get_id())
                if aid not in new:
                    pending[row["origin"]].appendleft(row)
                    continue
                new.remove(aid)
                born += 1
                rows[aid] = row
                note(step, aid, "initial" if row["initial"] else "enter", row["origin"])
                if row["initial"]:
                    begin_dwell(agent)
                    stages[aid] = ("dwell", releases[str(row["roster_index"])])
                else:
                    stages[aid] = ("visit" if row["activity"] else "exit", None)
                    stage_orders.add(aid)
            if new:
                raise ValueError("Unexpected MassMotion birth")
            if frame == 0:
                missed_initial = sum(len(pending[key]) for key in job["resident_nodes"])

            for agent in tick.get_deleted_agents():
                aid = int(agent.get_id())
                chained.discard(aid)
                reserve_orders.discard(aid)
                switch_orders.discard(aid)
                forward_approach.pop(aid, None)
                old, pos = previous[aid]
                destination = rows[aid]["destination"]
                item = job["portals"][destination]
                if agent.has_exited_with_success() and stages[aid][0] == "exit" and old == "floor_" + destination and \
                        distance(pos[:2], item["xy"]) <= 2.5:
                    departed += 1
                    note(step, aid, "exit", old, destination)
                else:
                    exit_errors += 1
                    note(step, aid, "invalid_exit", old, destination)

            current = {}
            partition = Counter()
            objects = Counter()
            wait_by_source = Counter()
            reserve_occupants = set()
            for aid, agent in sorted(end_agents.items()):
                row = rows[aid]
                obj = names[str(agent.get_current_floor_id())]
                pos = xyz(agent.get_position())
                old, prior = previous.get(aid, (obj, pos))
                if obj != old:
                    forward_approach.pop(aid, None)
                    note(step, aid, "transition", old, obj, last_edge.get(aid, ""))
                    if obj.startswith("route_"):
                        edge = obj[6:]
                        a, b = job["endpoints"][edge]["nodes"]
                        if old not in ("floor_" + a, "floor_" + b):
                            route_errors += 1
                            note(step, aid, "unresolved_entry", old, obj)
                        else:
                            direction = "a_to_b" if old == "floor_" + a else "b_to_a"
                            gates.observe_entry(frame, edge, direction, row["roster_index"])
                            if edge in APPROACHES and direction == "a_to_b":
                                forward_approach[aid] = edge
                            if policy.one_way and policy.active(frame):
                                node, target = old[6:], goal(aid)
                                phase = "reserve" if aid in reserve_orders else "directed"
                                if (edge == job["routing"][phase][node][target][0] and
                                        edge != job["routing"]["free"][node][target][0] and
                                        policy.open(edge, direction, frame, permit=True)):
                                    active_diverted_entries[edge] += 1
                            if edge == RESERVE_LINKS[0]:
                                reserve_orders.discard(aid)
                        last_edge[aid] = edge
                    elif (not old.startswith("route_") or not obj.startswith("floor_") or
                          obj[6:] not in job["endpoints"][old[6:]]["nodes"]):
                        route_errors += 1
                        note(step, aid, "unresolved_transition", old, obj)
                    elif policy.reserve and obj == "floor_stanley_diag":
                        north_entries.add(aid)
                if stages[aid][0] == "visit":
                    item = job["portals"][row["activity"]]
                    if obj == "floor_" + item["node"] and on_frontage(pos, item["geometry"]):
                        note(step, aid, "activity_arrival", obj, row["activity"])
                        if row["dwell_frames"]:
                            begin_dwell(agent)
                            stages[aid] = ("dwell", step + row["dwell_frames"])
                            chained.discard(aid)
                            reserve_orders.discard(aid)
                            switch_orders.discard(aid)
                            note(step, aid, "dwell_start", obj)
                        else:
                            stages[aid] = ("exit", None)
                            stage_orders.add(aid)
                if obj == "floor_" + RESERVE or obj in ("route_" + RESERVE_LINKS[0], "route_" + RESERVE_LINKS[1]):
                    reserve_occupants.add(row["roster_index"])
                pace = round(agent.get_speed(), 4)
                wave_approach = forward_approach.get(aid) or (intents.get(aid, "") if obj == old else "")
                if obj in ("floor_" + RESERVE, "route_" + RESERVE_LINKS[1]):
                    wave_approach = RESERVE_LINKS[1]
                queue_approach = wave_approach
                if wave_approach == RESERVE_LINKS[1] or obj == "route_" + RESERVE_LINKS[0]:
                    queue_approach = RESERVE
                activity = "travel"
                if stages[aid][0] == "dwell":
                    activity = "voluntary_dwell"
                elif (wave_approach and pace < QUEUE_SPEED_M_S and
                      gates.wave_closed(frame, wave_approach)):
                    activity = "controlled_queue"
                    wait_by_source[wave_approach] += 1
                trajectories.writerow([step, row["roster_index"], *[round(v, 4) for v in pos],
                                       pace, obj, activity, queue_approach])
                partition[activity] += 1
                objects[obj] += 1
                current[aid] = obj, pos
                for sensor in sensors:
                    if sensor["line"] and sensor["ref"] in (old, obj):
                        direction = crossing(sensor["line"], prior, pos)
                        if direction:
                            counts[sensor["id"]][int(direction < 0)] += 1

            outside = sum(map(len, pending.values()))
            residual = desired - departed - exit_errors - outside - len(current)
            max_residual = max(max_residual, abs(residual), abs(born - departed - exit_errors - len(current)))
            gates.finish_frame(frame)
            gates.denied_approaches.update(wait_by_source)
            ledger.writerow([step, desired, born, departed, exit_errors, outside, len(current),
                             partition["voluntary_dwell"], partition["controlled_queue"], residual,
                             *[wait_by_source[k] for k in wait_cols]])
            reserve_occupant_frames += len(reserve_occupants)
            if frame >= stop:
                reserve_after_control_frames += len(reserve_occupants)
            if step <= issue:
                prefix.update(stable_bytes([step, desired, born, departed, outside,
                    sorted((rows[a]["roster_index"], o, *[round(v, 4) for v in p])
                           for a, (o, p) in current.items())]))
            if step % (job["sample_s"] * fps) == 0:
                for j, sensor in enumerate(sensors):
                    t = step // fps
                    lag = job["lags"][(t + j) % len(job["lags"])]
                    key = sensor["id"]
                    packet = dict(camera=key, observed_at=t, available_at=t + lag,
                                  occupancy_people=objects[sensor["ref"]], forward_crossings_people=counts[key][0],
                                  reverse_crossings_people=counts[key][1])
                    if sensor["public"] and packet["available_at"] <= issue // fps:
                        observations.append(packet)
                    elif not sensor["public"]:
                        verification.append(packet)
                    counts[key] = [0, 0]
            previous, live = current, end_agents

    (folder / "observations.json").write_bytes(stable_bytes(dict(issue_time=issue//fps, observations=observations)))
    (folder / "verification.json").write_bytes(stable_bytes(dict(scoring_only=True, observations=verification)))
    return dict(simulation_threads=job["simulation_threads"], fps=fps, frames=end,
                seed=job["seed"], action=job["action"]["id"], population_sha256=job["population_sha256"],
                preissue_state_sha256=prefix.hexdigest(), public_observation_sha256=checksum(folder / "observations.json"),
                desired_arrivals=desired, born=born, departed=departed, exit_errors=exit_errors,
                max_mass_residual=max_residual, pending_outside=outside, pending_at_initial_frame=missed_initial,
                route_audit_errors=route_errors, active_diverted_entries=dict(active_diverted_entries),
                reserve_occupant_frames=reserve_occupant_frames, reserve_post_control_person_frames=reserve_after_control_frames,
                reserve_occupants_at_end=sorted(reserve_occupants), actuation=gates.finish())


if __name__ == "__main__":
    path = Path(os.environ["CROWD_CONTROL_LKF_GATE1"])
    try:
        job = json.loads(path.read_bytes())
        # MassMotionConsole executes the worker as a string, without a script directory.
        sys.path.insert(0, job["source_dir"])
        result = simulate(job, path.parent)
    except Exception:
        result = {"success": False, "traceback": traceback.format_exc()}
    (path.parent / "gate1_receipt.json").write_text(json.dumps(result), encoding="utf-8")
    if not result["success"]:
        raise RuntimeError(result["traceback"])

