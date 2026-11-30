"""MassMotionConsole 11 worker for visits, native wayfinding, and timed entrance gates."""
import csv
from collections import defaultdict
import json
import os
from pathlib import Path
import sys
import traceback

import massmotion_11_0 as mm


def run(job, out, cfg):
    from crowd_control_agent.simulation.bund_visits import gate_access, in_zone, remaining, visits

    layout = json.loads(Path(job["layout"]).read_bytes())
    spots = {**layout["portals"], **cfg.get("activity_portals", {})}
    plan = job.get("visitors")
    if plan is None:
        plan = visits(cfg, job["world"], job["seed"])
    by_time = defaultdict(list)
    for index, row in enumerate(plan):
        by_time[row["at"]].append((index, row))
    project = mm.Project.open(job["model"])
    for name, spot in cfg.get("activity_portals", {}).items():
        x, y, z = spot["position"]
        corners = [mm.Vec2d(x+dx, z+dz) for dx, dz in ((-1,-1),(1,-1),(1,1),(-1,1))]
        project.create_portal(name, mm.MeshGeometry.create_flat_polygon(y, corners)).set_visible(False)
    for journey in project.get_journeys():
        journey.set_enabled(False)
    project.set_working_directory(str(out))
    project.set_start_time_in_seconds(0)
    # The archive needs the following frame to record the floor transition at the final live step.
    project.set_duration_in_seconds(cfg["end_s"] + 1)
    project.set_frame_rate(1)
    project.set_random_seed(cfg["history_seed"])
    profile = project.get_profile("BC_Visitor").get_id()
    floors = {v["floor"]: project.get_floor(v["floor"]).get_id() for v in cfg["origins"].values()}
    goals = {r[k] for r in plan for k in ("view", "final") if r[k]}
    departure_routes = job.get("routing_comparison") == "departure_assignment"
    alternatives = {int(k.split("_")[1]):r for k,r in layout["events"].items() if k.startswith("channel_")}
    if departure_routes:
        for r in alternatives.values():
            goals.update([r["low"], *r["mid_portals"], r["high"]])
    ports = {name: project.get_portal(name).get_id() for name in goals}
    gates, gate_ends = [], []
    floor_names = {str(obj.get_id()):obj.get_name() for obj in project.get_objects()}
    connection_channel = {name:int(n) for n,row in layout["network"]["channel_passages"].items()
                          for name in row["connections"]}
    previous_floor = {}
    for name, upward in [("BC_Ramp07_1", True), ("BC_Ramp07_3", False)]:
        obj = project.get_ramp(name)
        if not obj.is_gated():
            raise ValueError("Inactive entrance gate " + name)
        box_low = obj.get_box_goal_line().get_midpoint().get_y() < obj.get_ball_goal_line().get_midpoint().get_y()
        direction = (mm.ConnectionObjectDirection.BOX_TO_BALL if box_low == upward
                     else mm.ConnectionObjectDirection.BALL_TO_BOX)
        gates.append((obj.get_id(), direction))
        gate_ends.append("Box" if direction == mm.ConnectionObjectDirection.BOX_TO_BALL else "Ball")
    opts = mm.SimulationOptions()
    threads = cfg.get("simulation_threads", 1)
    if type(threads) is not int or not 1 <= threads <= 4:
        raise ValueError("Expected 1 to 4 MassMotion simulation threads")
    opts.set_thread_count(threads)
    opts.set_random_seed(cfg["history_seed"])
    opts.add_extra_goals(list(ports.values()))
    database = out / "waterfront.mmdb"
    sim = mm.Simulation.create(project, "WaterfrontVisits", str(database), opts)
    issues = [i.get_description() for i in sim.get_issues()]
    if not sim.is_valid() or issues:
        raise ValueError(str(issues))

    def route(person, goal, time):
        # Development ablation of the historical departure-time assignment. The library leaves
        # route selection to the engine and supplies only activity destinations.
        names = [goal]
        if departure_routes and time >= cfg["issue_s"]:
            floor = floor_names[str(person.get_current_floor_id())]
            target_floor = spots[goal]["floor"]
            if floor in ("LowerPromenade","MainPlatform") and target_floor in ("LowerPromenade","MainPlatform") and floor != target_floor:
                side = int(floor == "MainPlatform")
                entry, end = (("low","high"),("high","low"))[side]
                pos = person.get_position()
                def distance(ch):
                    px, _, pz = spots[alternatives[ch][entry]]["position"]
                    return (px-pos.get_x())**2+(pz-pos.get_z())**2
                available = [ch for ch in alternatives if ch != 7 or gate_access(cfg, job["control"], time)[side]]
                path = alternatives[min(available,key=distance)]
                middle = path["mid_portals"][::-1] if side else path["mid_portals"]
                names = [path[entry], *middle, path[end], goal]
        return [mm.SeekPortalTask(ports[name], True) for name in names]

    def sightseeing(person, row, duration):
        person.clear_tasks()
        person.add_task_as_active(mm.WaitForDurationTask(duration, mm.WaitStyle.stand_still()))
        person.add_task_as_last(mm.SeekPortalTask(ports[row["final"]], True))
        person.add_task_as_last(mm.ExitTask())

    regime = job["world"].split("_")[1]
    approaching, viewing, identities = {}, {}, {}
    previous = None
    exits = 0
    with (out / "events.csv").open("w", newline="") as stream, (out/"crossings.csv").open("w", newline="") as crossing_file:
        w = csv.writer(stream)
        w.writerow(["second", "id", "visit", "event"])
        crossings = csv.writer(crossing_file)
        crossings.writerow(["second", "id", "channel", "side"])
        for t in range(cfg["end_s"]):
            if t == cfg["issue_s"]:
                for aid, (person, row, begin, end) in list(viewing.items()):
                    if end <= t:
                        continue
                    duration = remaining(cfg["view_durations_s"][regime], t-begin, row["residual_u"])
                    sightseeing(person, row, duration)
                    viewing[aid] = person, row, begin, t + duration
            for aid, (person, row, _, end) in list(viewing.items()):
                if end == t:
                    if departure_routes and t >= cfg["issue_s"]:
                        person.clear_tasks()
                        tasks = route(person, row["final"], t)
                        person.add_task_as_active(tasks[0])
                        for task in tasks[1:]:
                            person.add_task_as_last(task)
                        person.add_task_as_last(mm.ExitTask())
                    w.writerow([t, aid, identities[aid], "leave_view"])
                    del viewing[aid]
            access = gate_access(cfg, job["control"], t)
            if access != previous:
                for (gate, direction), opened in zip(gates, access):
                    (sim.open_gate if opened else sim.close_gate)(gate, direction)
                previous = access
            pending = []
            for index, row in by_time[t]:
                req = mm.AgentRequest(floors[row["floor"]])
                req.set_profile(profile)
                req.set_position(mm.Vec3d(*row["xyz"]))
                req.set_goal(ports[row["view"] or row["final"]])
                pending.append((index, row, sim.request_new_agent(req)))
            tick = sim.step()
            sec = t + 1
            if len(tick.get_created_agents()) != len(pending):
                raise ValueError("Boundary requests and native births differ at " + str(sec))
            for index, row, person in pending:
                aid = person.get_id()
                identities[aid] = index
                w.writerow([sec, aid, index, "birth"])
                if departure_routes and sec > cfg["issue_s"]:
                    person.clear_tasks()
                    tasks = route(person, row["view"] or row["final"], sec)
                    person.add_task_as_active(tasks[0])
                    for task in tasks[1:]:
                        person.add_task_as_last(task)
                if row["view"]:
                    approaching[aid] = (person, row)
                else:
                    person.add_task_as_last(mm.ExitTask())
            for aid, (person, row) in list(approaching.items()):
                spot = spots[row["view"]]
                if person.get_current_floor_id() != floors[spot["floor"]]:
                    continue
                p = person.get_position()
                if in_zone((p.get_x(), p.get_y(), p.get_z()), spot["floor"], spot, cfg["view_radius_m"]):
                    bounds = cfg["view_durations_s"]["ordinary" if sec <= cfg["issue_s"] else regime]
                    duration = remaining(bounds, 0, row["duration_u"])
                    sightseeing(person, row, duration)
                    w.writerow([sec, aid, identities[aid], "view"])
                    viewing[aid] = person, row, sec, sec + duration
                    del approaching[aid]
            for person in tick.get_deleted_agents():
                aid = person.get_id()
                if not person.has_exited_with_success() or aid in approaching or aid in viewing:
                    raise ValueError("Incomplete activity or unsuccessful exit " + str(aid))
                w.writerow([sec, aid, identities[aid], "exit"])
                exits += 1
            live = sim.get_all_agents()
            for person in live:
                aid = person.get_id()
                floor = floor_names[str(person.get_current_floor_id())]
                old = previous_floor.get(aid)
                if floor in connection_channel and old in ("LowerPromenade", "MainPlatform"):
                    crossings.writerow([sec, aid, connection_channel[floor], "up" if old == "LowerPromenade" else "down"])
                previous_floor[aid] = floor
            if len(identities) - exits != len(live):
                raise ValueError("Population balance failed at " + str(sec))
        sim.step()
    del sim
    replay = project.create_simulation_run("WaterfrontPlayback")
    replay.connect(str(database))
    project.save(str(out / "playback.mm"))
    project.close()
    return {"births": len(identities), "exits": exits, "gate_ends":gate_ends, "simulation_threads": threads}


def main():
    path = Path(os.environ["BUND_WATERFRONT_JOB"])
    job = json.loads(path.read_bytes())
    sys.path.insert(0, job["src"])
    try:
        if job["mode"] == "run":
            result = run(job, path.parent, job["config"])
        else:
            from crowd_control_agent.analysis.bund_replay import measure
            result = measure(job, path.parent, mm)
        result["success"] = True
    except Exception:
        result = {"success": False, "error": traceback.format_exc()}
    (path.parent / (job["mode"] + "_receipt.json")).write_text(json.dumps(result, indent=2), encoding="utf8")


main()
