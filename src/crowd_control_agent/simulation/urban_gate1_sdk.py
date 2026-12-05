"""MassMotionConsole worker for natural pedestrian OD itineraries and conservation."""

from collections import Counter, defaultdict, deque
from contextlib import closing
import csv
import gzip
import hashlib
import json
from math import hypot, sqrt
import os
from pathlib import Path
from random import Random
import sqlite3
import sys
import traceback

import massmotion_11_0 as mm


def checksum(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(2**20), b""):
            digest.update(block)
    return digest.hexdigest()


def stable_bytes(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf8")


def content_digest(value):
    return hashlib.sha256(stable_bytes(value)).hexdigest()


def mesh(geometry):
    vertices = [mm.Vec3d(x, z, y) for x, y, z in geometry["vertices"]]
    return mm.MeshGeometry.create([mm.Tri3d(vertices[a], vertices[c], vertices[b]) for a, b, c in geometry["faces"]])


def samples(geometry, seed, count):
    """Draw area-weighted placement candidates on the exact model surface."""
    rng = Random(seed)
    points = geometry["vertices"]
    triangles = [[points[a], points[b], points[c]] for a, b, c in geometry["faces"]]
    weights = [abs((v[0]-u[0])*(w[1]-u[1])-(v[1]-u[1])*(w[0]-u[0])) for u, v, w in triangles]
    for u, v, w in rng.choices(triangles, weights=weights, k=count):
        a, b = sqrt(rng.random()), rng.random()
        yield tuple((1-a)*u[i]+a*(1-b)*v[i]+a*b*w[i] for i in range(3))


def xyz(agent):
    point = agent.get_position()
    return point.get_x(), point.get_z(), point.get_y()


def center(geometry):
    return tuple((min(values)+max(values))/2 for values in zip(*geometry["vertices"]))


def prepare(project, job):
    for journey in project.get_journeys():
        journey.set_enabled(False)
    floors = {floor.get_name(): floor.get_id() for floor in project.get_floors()}
    connections = {obj.get_name().split("route_", 1)[1]: obj
                   for obj in [*project.get_links(), *project.get_ramps()]}
    for edge in job["closed_links"]:
        connections[edge].set_enabled(False)
    pieces = {part["id"]: part["geometry"] for part in job["pieces"]}
    portals = {}
    locations = {}
    for part in job["pieces"]:
        if part["role"] == "portal":
            portals[part["node"]] = project.get_portal(part["id"]).get_id()
            locations[part["node"]] = part["geometry"]
        elif part["role"] == "control_waypoint":
            portals[part["node"]] = project.get_portal(part["id"]).get_id()
    for activity, node in job["activity_nodes"].items():
        geometry = pieces["test_"+node]
        portal = project.create_portal("visit_"+activity, mesh(geometry))
        portal.set_visible(False)
        portals[activity] = portal.get_id()
        locations[activity] = geometry
    return floors, connections, portals, locations, pieces


def placement_points(job, locations, pieces):
    choices = {}
    clusters = {"north_west_food_street": ("N_WEST_HOLD", "N_WEST_ALLEY", "N_WEST"),
                "north_east_food_street": ("N_EAST_ALLEY", "N_EAST", "N_CORE")}
    for ordinal, (key, geometry) in enumerate(sorted(locations.items())):
        if key in clusters:
            choices[key] = [("floor_"+node, point) for node in clusters[key]
                            for point in samples(pieces["floor_"+node], job["seed"]+ordinal, 220)]
        else:
            choices[key] = [("floor_"+key, point) for point in samples(geometry, job["seed"]+ordinal, 64)]
    return choices


def clear_point(choices, occupied):
    for floor, point in choices:
        x, y, z = point
        if all(abs(qz-z) >= .8 or (qx-x)**2+(qy-y)**2 >= .70**2 for qx, qy, qz in occupied):
            return floor, point
    return None


def assign_goal(agent, portal, done=False):
    agent.clear_tasks()
    agent.add_task_as_active(mm.SeekPortalTask(portal, True))
    if done:
        agent.add_task_as_last(mm.ExitTask())


def begin_dwell(agent):
    agent.clear_tasks()
    # Release is driven by the same frame index used in the voluntary-dwell ledger.
    agent.add_task_as_active(mm.WaitForeverTask(mm.WaitStyle.stand_still()))


def camera_packet(observed_s, camera, payload, lags):
    latency = lags[(observed_s+int(camera == "south_slope_mouth")) % len(lags)]
    return dict(camera=camera, observed_at=observed_s, available_at=observed_s+latency, **payload)


def simulate(job, folder, setup_control=None):
    for asset in ("model", "geometry"):
        if checksum(job[asset]) != job[asset+"_sha256"]:
            raise ValueError("Frozen asset changed: "+asset)
    if content_digest(job["roster"]) != job["roster_sha256"]:
        raise ValueError("Roster differs from archived input")
    fps, stop, cut = job["fps"], job["duration_frames"], job["issue_frame"]
    project = mm.Project.open(job["model"])
    database = folder/"people.mmdb"
    try:
        floors, links, ports, locations, pieces = prepare(project, job)
        controller = setup_control(project, links, ports, job) if setup_control is not None else None
        find_name = {str(obj.get_id()): obj.get_name() for obj in project.get_objects()}
        project.set_working_directory(str(folder))
        project.set_start_time_in_seconds(0)
        project.set_frame_rate(fps)
        project.set_duration_in_seconds(stop//fps+1)
        opts = mm.SimulationOptions()
        opts.set_thread_count(job["simulation_threads"])
        opts.set_random_seed(job["seed"])
        opts.add_extra_goals(list(ports.values()))
        sim = mm.Simulation.create(project, "UrbanOD", str(database), opts)
        try:
            if not sim.is_valid():
                issues = [(issue.get_title(), issue.get_summary(), issue.get_description()) for issue in sim.get_issues()]
                raise ValueError(str(issues))
            result = trace(sim, project.get_profile("Pedestrians").get_id(), job, folder, floors, ports,
                           locations, pieces, find_name, controller, stop, cut, fps)
            while not sim.is_done():
                sim.step()
        finally:
            del sim
    finally:
        project.close()
    with closing(sqlite3.connect(str(database))) as connection:
        if connection.execute("pragma quick_check").fetchone()[0] != "ok":
            raise ValueError("MassMotion result database failed integrity checking")
    result.update(success=True, sqlite_quick_check="ok", native_database_sha256=checksum(database))
    return result


def trace(sim, profile, job, folder, floors, ports, locations, pieces, find_name, controller, stop, cut, fps):
    centers = {name: center(geometry) for name, geometry in locations.items()}
    spawn_points = placement_points(job, locations, pieces)
    scheduled = defaultdict(list)
    for row in job["roster"]:
        scheduled[row["arrival_frame"]].append(row)
    prefix_roster = [row for row in job["roster"] if row["arrival_frame"] < cut]
    prefix_digest = hashlib.sha256()
    rows, live, previous, seeking, staying, waiting = {}, {}, {}, {}, {}, defaultdict(deque)
    passages, closed_entries, departed_by_flow = defaultdict(set), dict.fromkeys(job["closed_links"], 0), Counter()
    directions = {}
    desired = born = departed = exit_errors = maximum_pending = max_residual = voluntary_dwell_frames = counterflow_time = 0
    outside_person_frames = failed_initial_placements = 0
    sample_frames = job["sample_period_s"]*fps
    observations = []
    count_keys = ("forward_crossings_people", "reverse_crossings_people")
    camera_routes = {"south_street": ("station_buffer", "S_CORE", "S_STATION"),
                     "south_slope_mouth": ("main_south_landing", "S_CORE", "ALLEY_SOUTH")}
    camera_counts = {sensor: dict.fromkeys(count_keys, 0) for sensor in camera_routes}
    zone_a = {"route_"+name for name in job["zone_a_refs"]} | {"floor_ALLEY_NORTH", "floor_N_CORE"}
    zone_b = {"route_"+name for name in job["zone_b_refs"]} | {"floor_S_STATION"}
    with (folder/"ledger.csv").open("w", newline="") as ledger_file, \
            (folder/"events.csv").open("w", newline="") as event_file, \
            gzip.open(folder/"trajectories.csv.gz", "wt", newline="") as trajectory_file:
        ledger, events, trajectories = map(csv.writer, (ledger_file, event_file, trajectory_file))
        ledger.writerow(["frame","desired","born","departed","removed_error","outside","A","B","C",
                         "voluntary_dwell","controlled_wait","residual"])
        events.writerow(["frame","roster_index","agent_id","flow","event","from","to"])
        trajectories.writerow(["frame","roster_index","agent_id","flow","x_m","y_m","z_m","speed_m_s","object","zone","activity"])

        def event(frame, aid, kind, old="", new=""):
            row = rows[aid]
            events.writerow([frame, row["roster_index"], aid, row["route"], kind, old, new])

        for frame in range(stop):
            if controller is not None:
                controller.apply(sim, frame, live, rows)
            for aid, until in list(staying.items()):
                if frame >= until:
                    agent = live[aid]
                    assign_goal(agent, ports[rows[aid]["destination"]], done=True)
                    del staying[aid]
                    event(frame, aid, "dwell_end")

            for row in scheduled[frame]:
                waiting[row["origin"]].append(row)
                desired += 1
            pending = []
            occupied = [position for _, position in previous.values()]
            for origin in sorted(waiting):
                queue = waiting[origin]
                while queue:
                    choice = clear_point(spawn_points[origin], occupied)
                    if choice is None:
                        break
                    floor, point = choice
                    row = queue.popleft()
                    request = mm.AgentRequest(floors[floor])
                    request.set_profile(profile)
                    x, y, z = point
                    request.set_position(mm.Vec3d(x, z, y))
                    pending.append((row, sim.request_new_agent(request)))
                    occupied.append(point)

            tick = sim.step()
            step = frame+1
            new_ids = {int(a.get_id()) for a in tick.get_created_agents()}
            for row, agent in pending:
                aid = int(agent.get_id())
                if aid not in new_ids:
                    waiting[row["origin"]].appendleft(row)
                    continue
                new_ids.remove(aid)
                rows[aid] = row
                born += 1
                event(step, aid, "initial" if row["initial"] else "enter", row["origin"])
                if row["initial"] and row["dwell_frames"]:
                    begin_dwell(agent)
                    staying[aid] = step+row["dwell_frames"]
                    event(step, aid, "dwell_start")
                elif row["activity"]:
                    assign_goal(agent, ports[row["activity"]])
                    seeking[aid] = row["activity"]
                else:
                    assign_goal(agent, ports[row["destination"]], done=True)
            if new_ids:
                raise ValueError("An engine birth has no registered arrival")
            if frame == 0:
                failed_initial_placements = sum(len(waiting[key]) for key in job["activity_nodes"])

            for agent in tick.get_deleted_agents():
                aid = int(agent.get_id())
                expected = centers[rows[aid]["destination"]]
                pos = previous[aid][1]
                if (agent.has_exited_with_success() and hypot(pos[0]-expected[0], pos[1]-expected[1]) <= 2.5
                        and aid not in seeking and aid not in staying):
                    departed += 1
                    departed_by_flow[rows[aid]["route"]] += 1
                    event(step, aid, "exit", previous[aid][0], rows[aid]["destination"])
                else:
                    exit_errors += 1
                    event(step, aid, "invalid_exit", previous[aid][0], rows[aid]["destination"])
                directions.pop(aid, None)

            live = {int(agent.get_id()): agent for agent in sim.get_all_agents()}
            current, transitions, partition = {}, [], Counter()
            for aid, agent in sorted(live.items()):
                pos = xyz(agent)
                obj = find_name[str(agent.get_current_floor_id())]
                old = previous[aid][0] if aid in previous else None
                row = rows[aid]
                if aid in seeking:
                    target = centers[seeking[aid]]
                    if hypot(pos[0]-target[0], pos[1]-target[1]) <= 1.15 and abs(pos[2]-target[2]) < .6:
                        event(step, aid, "activity_arrival", obj, seeking[aid])
                        if row["dwell_frames"]:
                            begin_dwell(agent)
                            staying[aid] = step+row["dwell_frames"]
                            event(step, aid, "dwell_start")
                        else:
                            assign_goal(agent, ports[row["destination"]], done=True)
                        del seeking[aid]
                if old is not None and old != obj:
                    event(step, aid, "transition", old, obj)
                    transitions.append(dict(aid=aid, **{"from":old,"to":obj}, x=pos[0],y=pos[1],z=pos[2]))
                    if obj.startswith("route_"):
                        link = obj[6:]
                        passages[(row["route"],link)].add(aid)
                        if link in closed_entries:
                            closed_entries[link] += 1
                    if obj == "route_main_slope":
                        directions[aid] = "up" if old == "floor_ALLEY_SOUTH" else "down"
                    elif old == "route_main_slope":
                        directions.pop(aid, None)
                    for camera, (link, forward, reverse) in camera_routes.items():
                        if obj == "route_"+link:
                            if old == "floor_"+forward:
                                camera_counts[camera][count_keys[0]] += 1
                            if old == "floor_"+reverse:
                                camera_counts[camera][count_keys[1]] += 1
                current[aid] = obj, pos
                marked_buffer = controller is not None and controller.is_buffer(obj, pos)
                zone = "A" if obj in zone_a else "B" if obj in zone_b or marked_buffer else "C"
                partition[zone] += 1
                controlled = controller is not None and getattr(controller, "is_queued", lambda _: False)(aid)
                activity = "voluntary_dwell" if aid in staying else "controlled_queue" if controlled else "travel"
                partition[activity] += 1
                trajectories.writerow([step, row["roster_index"], aid, row["route"],
                                       *[round(value,4) for value in pos], round(agent.get_speed(),4), obj, zone, activity])
            if controller is not None:
                controller.inspect(sim, step, live, rows, transitions)
            counterflow_time += len(set(directions.values())) == 2
            previous = current
            outside = sum(len(q) for q in waiting.values())
            maximum_pending = max(maximum_pending, outside)
            outside_person_frames += outside
            voluntary_dwell_frames += partition["voluntary_dwell"]
            residual = desired-outside-departed-exit_errors-sum(partition[key] for key in ("A","B","C"))
            max_residual = max(max_residual, abs(residual))
            ledger.writerow([step, desired, born, departed, exit_errors, outside,
                             partition["A"], partition["B"], partition["C"], partition["voluntary_dwell"],
                             partition["controlled_queue"], residual])
            if step <= cut:
                prefix_digest.update(stable_bytes([step, desired, born, departed, outside,
                   sorted((rows[aid]["roster_index"], obj, *[round(v,4) for v in pos])
                          for aid,(obj,pos) in current.items())]))
            if step <= cut and step%sample_frames == 0:
                for camera, (link, _, _) in camera_routes.items():
                    route = "route_"+link
                    count = sum(obj == route for obj,_ in current.values())
                    packet = camera_packet(step//fps, camera, {"occupancy_people":count, **camera_counts[camera]}, job["camera_lag_s"])
                    if packet["available_at"] <= cut//fps:
                        observations.append(packet)
                    camera_counts[camera] = dict.fromkeys(count_keys, 0)
    (folder/"observations.json").write_bytes(stable_bytes({"issue_time":cut//fps,"observations":observations}))
    grouped = defaultdict(dict)
    for (flow, link), users in sorted(passages.items()):
        grouped[flow][link] = len(users)
    result = dict(history_id=job["history_id"], pilot_id=job["pilot_id"], fps=fps,
                  seed=job["seed"], simulation_threads=job["simulation_threads"], roster_sha256=job["roster_sha256"],
                  preissue_roster_sha256=content_digest(prefix_roster), preissue_state_sha256=prefix_digest.hexdigest(),
                  public_observation_sha256=checksum(folder/"observations.json"), public_observation_rows=len(observations),
                  desired_arrivals=desired, born=born, departed=departed, exit_errors=exit_errors,
                  pending_outside=outside, max_pending_outside=maximum_pending, pending_at_initial_frame=failed_initial_placements,
                  outside_wait_person_seconds=outside_person_frames/fps, max_mass_residual=max_residual,
                  voluntary_dwell_frames=voluntary_dwell_frames, main_counterflow_frames=counterflow_time,
                  departed_by_flow=dict(departed_by_flow), route_passages=dict(grouped), closed_entries=closed_entries)
    if controller is not None:
        result["actuation"] = controller.finish()
    return result


if __name__ == "__main__":
    path = Path(os.environ["CROWD_CONTROL_URBAN_GATE1"])
    job = json.loads(path.read_bytes())
    try:
        setup = None
        if "action" in job:
            sys.path.insert(0, job["source_dir"])
            from urban_gate2_native import setup_control
            setup = setup_control
        receipt = simulate(job, path.parent, setup)
    except Exception:
        receipt = dict(success=False, traceback=traceback.format_exc())
    (path.parent/"gate1_receipt.json").write_bytes(stable_bytes(receipt))
    if not receipt["success"]:
        raise RuntimeError("Urban OD simulation failed; see gate1_receipt.json")
