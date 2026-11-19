"""Run one anonymous service-allocation development branch inside MassMotionConsole."""
import csv
import hashlib
import json
import os
import random
import struct
import sys
import traceback
from collections import deque
from pathlib import Path

import massmotion_11_0 as mm


def rectangle(x0, z0, x1, z1):
    points = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    return mm.MeshGeometry.create_flat_polygon(0, [mm.Vec2d(x, z) for x, z in points])


def run(out, cfg, world, control):
    base = out.parent.parent / "hall.mm"
    columns, rows, gap = cfg["grid_columns"], cfg["grid_rows"], cfg["grid_spacing_m"]
    half_width = columns * gap / 2 + 5
    goal_z = rows * gap / 2 + 15
    cutoff = cfg["cutoff_s"]
    duration = cutoff + cfg["evaluation_s"]
    if not base.exists():
        project = mm.Project.create()
        project.set_start_time_in_seconds(0)
        project.set_frame_rate(cfg["frame_rate"])
        project.set_duration_in_seconds(duration)
        project.set_random_seed(cfg["seed"])
        hall = rectangle(-half_width, -goal_z-4, half_width, goal_z+4)
        if cfg.get("layout") == "buffer_corridor_receivers":
            # Wide end halls connect to a central aisle. The spawn grid fits inside the aisle.
            w, e, g = half_width, half_width+12, goal_z+4
            b = goal_z/2
            sections = [(-g,e),(-b,w),(b,w),(g,e)]
            triangles = []
            for (z0,width0),(z1,width1) in zip(sections,sections[1:]):
                left0,right0 = mm.Vec3d(-width0,0,z0),mm.Vec3d(width0,0,z0)
                left1,right1 = mm.Vec3d(-width1,0,z1),mm.Vec3d(width1,0,z1)
                triangles.extend([mm.Tri3d(left0,left1,right1),mm.Tri3d(left0,right1,right0)])
            hall = mm.MeshGeometry.create(triangles)
        project.create_floor("Hall", hall)
        for name, z in [("A", goal_z), ("B", -goal_z)]:
            project.create_portal(name, rectangle(-half_width+2, z-1, half_width-2, z+1))
        project.create_profile("Visitors")
        project.save(str(base))
        project.close()
    project = mm.Project.open(str(base))
    project.set_working_directory(str(out))
    floor = project.get_floor("Hall").get_id()
    profile = project.get_profile("Visitors").get_id()
    goals = [project.get_portal(name).get_id() for name in ("A", "B")]
    options = mm.SimulationOptions()
    options.set_thread_count(cfg["threads"])
    options.set_random_seed(cfg["seed"])
    options.add_extra_goals(goals)
    database = out / "result.mmdb"
    sim = mm.Simulation.create(project, "Allocation", str(database), options)
    issues = [issue.get_description() for issue in sim.get_issues()]
    if not sim.is_valid() or issues:
        raise RuntimeError("Native initialization: " + repr(issues))

    def request(x, z):
        req = mm.AgentRequest(floor)
        req.set_position(mm.Vec3d(x, 0, z))
        req.set_profile(profile)
        return sim.request_new_agent(req)

    def hold(agent):
        agent.clear_tasks()
        agent.add_task_as_active(mm.WaitForeverTask(mm.WaitStyle.stand_still()))

    visitors = [request((i % columns - (columns-1)/2)*gap, (i // columns - (rows-1)/2)*gap)
                for i in range(rows*columns)]
    queues = [deque(), deque()]
    at_receiver = cfg.get("service_location", "origin") == "receiver"
    approaching = {}
    traveling = {}
    admitted = [0, 0]
    exited = [0, 0]
    demand = [0, 0]
    twins = cfg["world_requests_per_s"][world]
    history_rates = cfg.get("history_rates_per_side")
    order = list(range(len(visitors)))
    random.Random(cfg["seed"]).shuffle(order)
    order_cursor = 0
    total_created = len(visitors)
    pending = []
    history = hashlib.sha256()
    all_history = hashlib.sha256()
    public_rows = 0
    sampled_min = len(visitors)
    heads = ["second", "active", "requests_a", "requests_b", "q_a", "q_b", "admitted_a",
             "admitted_b", "completed_a", "completed_b", "walking", "reception_cell_peak"]
    if at_receiver:
        heads.extend(["approaching", "strip_a", "strip_b", "service_limit_a", "service_limit_b", "queued_outside_strip"])

    def arrive_or_walk(side, person):
        if at_receiver:
            person.clear_tasks()
            person.add_task_as_active(mm.SeekPortalTask(goals[side], True))
            approaching[person.get_id()] = (side, person)
        else:
            queues[side].append(person)

    capacity = [0, 0]
    feedback=cfg.get("delayed_feedback")
    if feedback:
        sys.path.insert(0,str(out.parent.parent))
        from paper_b_queue_feedback import choose
        policy=feedback["policies"][control]
        sensor_samples,decisions,executed=[],[],{}
        scheduled={}
        current="baseline"
    with (out/"frames.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(heads)
        while not sim.is_done():
            t = int(round(sim.get_clock().get_current_second()))
            offset = t-cutoff
            if offset == 0 and "postcutoff_order_seed" in cfg:
                remaining = order[order_cursor:]
                random.Random(cfg["postcutoff_order_seed"]).shuffle(remaining)
                order[order_cursor:] = remaining
            warm = cfg.get("history_requests_per_side_s", 0)
            if history_rates is not None and 1 <= t < cutoff:
                warm = history_rates[t-1]
            release_offset = offset - cfg.get("remaining_dwell_s", {}).get(world, 0)
            if (warm and 1 <= t < cutoff) or 0 <= release_offset < cfg["internal_request_window_s"]:
                for side, count in enumerate([warm,warm] if offset < 0 else twins):
                    for index in order[order_cursor:order_cursor+count]:
                        arrive_or_walk(side, visitors[index])
                    order_cursor += count
                    demand[side] += count
            if 0 <= offset < cfg["external_arrival_window_s"]:
                for side in range(2):
                    for j in range(cfg["external_people_per_direction_per_s"]):
                        x = ((offset+j) % columns - (columns-1)/2)*gap
                        z = (-1 if side == 0 else 1)*(goal_z-8)
                        pending.append((side, request(x, z)))
                        total_created += 1
            if offset >= 0 or warm or history_rates is not None:
                measure = control if offset >= 0 else "baseline"
                capacity = cfg["admission_capacity_per_s"][measure]
                if feedback and offset>=0:
                    if t in scheduled:
                        current=scheduled.pop(t)
                    if (offset>=feedback["report_lag_s"] and
                            (offset-feedback["report_lag_s"])%feedback["period_s"]==0 and
                            t+feedback["action_lag_s"]<duration):
                        visible=[s for s in sensor_samples if s["available_at"]<=t]
                        decision=choose(feedback,policy,visible,t,t+feedback["action_lag_s"],executed,current)
                        decisions.append(decision)
                        scheduled[decision["effective"]]=decision["action"]
                    executed[t]=current
                    capacity=feedback["actions"][current]
                if measure == cfg.get("queue_feedback_measure"):
                    # Only queue lengths measured at the last completed native step are available.
                    delta = len(queues[0])-len(queues[1])
                    if delta:
                        extra = cfg["transferable_slots_per_s"]
                        capacity = [capacity[0]+(extra if delta>0 else -extra),
                                    capacity[1]+(extra if delta<0 else -extra)]
                delivery = cfg.get("extra_service_interval_by_world", {}).get(world, 1)
                if offset >= 0 and offset % delivery:
                    capacity = cfg["admission_capacity_per_s"]["baseline"]
                for side, slots in enumerate(capacity):
                    for _ in range(min(slots, len(queues[side]))):
                        person = queues[side].popleft()
                        person.clear_tasks()
                        person.add_task_as_active(mm.SeekPortalTask(goals[side], True))
                        person.add_task_as_last(mm.ExitTask())
                        traveling[person.get_id()] = (side, person)
                        admitted[side] += 1
            summary = sim.step()
            second = int(round(sim.get_clock().get_current_second()))
            if second == 1:
                for person in visitors:
                    hold(person)
            for side, person in pending:
                hold(person)
                demand[side] += 1
                arrive_or_walk(side, person)
            pending.clear()
            arrived = []
            for aid, (side, person) in approaching.items():
                z = person.get_position().get_z()*(1 if side == 0 else -1)
                if z >= goal_z-cfg["receiver_strip_depth_m"]:
                    arrived.append(aid)
                    hold(person)
                    queues[side].append(person)
            for aid in arrived:
                del approaching[aid]
            for person in summary.get_deleted_agents():
                side, _ = traveling.pop(person.get_id())
                if not person.has_exited_with_success():
                    raise RuntimeError("Unexpected native exit error")
                exited[side] += 1
            active = sim.get_all_agents()
            if feedback and second>=cutoff-feedback["period_s"] and (second-cutoff)%feedback["period_s"]==0:
                sensor_samples.append(dict(observed_at=second,available_at=second+feedback["report_lag_s"],
                                    queue=[len(q) for q in queues],admitted=list(admitted)))
            if len(active) != total_created-sum(exited):
                raise RuntimeError("Native population conservation failed")
            if cfg["history_start_s"] <= second <= cutoff:
                for person in sorted(active, key=lambda a: a.get_id()):
                    pos, vel = person.get_position(), person.get_velocity()
                    row = struct.pack("<iIdddd", second, person.get_id(), pos.get_x(), pos.get_z(),
                                      vel.get_x(), vel.get_z())
                    all_history.update(row)
                    if -20 <= pos.get_x() <= 20:
                        history.update(row)
                        public_rows += 1
            if second >= cutoff:
                sampled_min = min(sampled_min, len(active))
                if len(active) <= cfg["minimum_active_exclusive"]:
                    raise RuntimeError("Measured population below required floor")
                in_approach = [0, 0]
                for side, _ in approaching.values():
                    in_approach[side] += 1
                if any(demand[s] != len(queues[s])+admitted[s]+in_approach[s] for s in range(2)):
                    raise RuntimeError("Directional queue conservation failed")
                bins = {}
                strip = [0, 0]
                samples = ((None, agent) for agent in active) if at_receiver else traveling.values()
                for side, agent in samples:
                    pos = agent.get_position()
                    if side is None:
                        side = 0 if pos.get_z() >= 0 else 1
                    signed_z = pos.get_z() * (1 if side == 0 else -1)
                    if goal_z-cfg["receiver_strip_depth_m"] <= signed_z and (at_receiver or signed_z < goal_z):
                        strip[side] += 1
                        width = cfg["receiver_cell_width_m"]
                        key = (side, int((pos.get_x()+half_width)//width),
                               int((signed_z-goal_z+cfg["receiver_strip_depth_m"])//width))
                        bins[key] = bins.get(key, 0)+1
                data = [second, len(active), *demand, len(queues[0]), len(queues[1]),
                        *admitted, *exited, len(traveling), max(bins.values(), default=0)]
                if at_receiver:
                    outside = sum(person.get_position().get_z()*(1 if s == 0 else -1)
                                  < goal_z-cfg["receiver_strip_depth_m"]
                                  for s in range(2) for person in queues[s])
                    data.extend([len(approaching), *strip, *capacity, outside])
                writer.writerow(data)
    del sim
    if feedback:
        (out/"feedback.json").write_text(json.dumps(dict(samples=sensor_samples,decisions=decisions,executed=executed)),
                                         encoding="utf-8")
    replay = project.create_simulation_run("AllocationReplay")
    replay.connect(str(database))
    project.save(str(out/"replay.mm"))
    project.close()
    return dict(success=True, history_sha256=history.hexdigest(), public_rows=public_rows,
                full_history_sha256=all_history.hexdigest(), min_active=sampled_min,
                final_second=second, births=total_created, completions=exited, issues=issues)


out = Path(os.environ["PAPER_B_ALLOCATION_BRANCH"])
try:
    cfg = json.loads((out.parent.parent/"effective_config.json").read_text(encoding="utf-8"))
    result = run(out, cfg, out.parent.name, out.name)
except Exception:
    result = dict(success=False, error=traceback.format_exc())
(out/"native.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
