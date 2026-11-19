"""Run one paired guidance branch in the original MassMotion Bund project."""
import collections
import csv
import hashlib
import json
import os
import struct
import traceback
from pathlib import Path

import massmotion_11_0 as mm


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write(path, value):
    path.write_text(json.dumps(value, indent=2), encoding="utf-8")


def execute(exp, branch, root):
    spec = load(branch/"run_config.json")
    cfg = load(exp/"effective_config.json")
    seeds = load(exp/"geometry/visitors.json")
    layout = load(exp/"geometry/behavior_layout.json")
    build = load(root/"artifacts/bund_behavior/build_report.json")
    project = mm.Project.open(str(root/cfg["source_project"]))
    for journey in list(project.get_journeys()):
        project.remove_and_delete_object(journey.get_name())
    cutoff, horizon = cfg["cutoff_s"], 0 if cfg.get("history_only") else cfg["horizon_s"]
    project.set_working_directory(str(branch))
    project.set_start_time_in_seconds(0)
    project.set_duration_in_seconds(cutoff+horizon)
    project.set_frame_rate(cfg["native_hz"])
    project.set_random_seed(cfg["seed"])
    levels = ["LowerPromenade", "MainPlatform"]
    floors = [project.get_floor(name).get_id() for name in levels]
    floor_names = {str(obj.get_id()):obj.get_name() for obj in project.get_objects()}
    channels = {ch:layout["events"]["channel_"+str(ch)] for ch in cfg["channels"]}
    goals = {row[side] for row in channels.values() for side in ("high","low")}
    for row in channels.values():
        goals.update(row["mid_portals"])
    goals.update(layout["anchors"][k] for k in ("exit_west","exit_henan"))
    ports = {name:project.get_portal(name).get_id() for name in goals}
    options = mm.SimulationOptions()
    options.set_random_seed(cfg["seed"])
    options.set_thread_count(cfg["threads"])
    options.add_extra_goals(list(ports.values()))
    db = branch/"behavior.mmdb"
    sim = mm.Simulation.create(project, "GuidedVisits", str(db), options)
    issues = [i.get_description() for i in sim.get_issues()]
    if issues or not sim.is_valid():
        raise RuntimeError("Simulation initialization: "+repr(issues))
    profile = project.get_profile("BC_Visitor").get_id()
    agents = []
    for level, xyz, _, _ in seeds:
        req = mm.AgentRequest(floors[levels.index(level)])
        req.set_profile(profile)
        req.set_position(mm.Vec3d(*xyz))
        agents.append(sim.request_new_agent(req))
    directions = ("up","down")
    width = cfg["initial_per_level"]
    next_request = [0, width]
    demand = [0, 0]
    first_arrived = [0, 0]
    rerouted = [0, 0]
    departures = 0
    pending = set()
    origin_side = {}
    previous_floor = {}
    trace = {}
    finished = set()
    wrong_floor = set()
    passage = layout["network"]["channel_passages"]
    parts = {int(key):data["connections"] for key,data in passage.items()}
    owner = {name:ch for ch,names in parts.items() for name in names}
    entries = collections.Counter()
    traversals = collections.Counter()
    gated = channels[cfg["study_channel"]]["connections"]
    gate_ids = {n:project.get_walkable_object(n).get_id() for n in gated}
    for gid in gate_ids.values():
        sim.open_gate(gid)
    full_hash = hashlib.sha256()
    nmin = len(agents)
    forbidden = []
    dwell = cfg.get("remaining_dwell_at_cutoff_s", {}).get(spec["world"],0)
    waiting_for_dwell = collections.defaultdict(list)
    deferred_requests = 0
    with (branch/"trajectories.csv").open("w", newline="") as hist, (branch/"frames.csv").open("w", newline="") as series:
        hw, sw = csv.writer(hist), csv.writer(series)
        hw.writerow(["time_s","agent_id","x_m","y_m","z_m"])
        sw.writerow(["second","active","upper","lower","up_requests","down_requests","up_arrivals",
                     "down_arrivals","up_rerouted","down_rerouted","exited","unfinished_first_trips"])
        while not sim.is_done():
            t = int(round(sim.get_clock().get_current_second()))
            offset = t-cutoff
            in_control = 0 <= offset < cfg["control_s"]
            control = spec["control"] if in_control else "two_way"
            if offset in (0, cfg["control_s"]):
                for gid in gate_ids.values():
                    sim.open_gate(gid)
                if control != "two_way":
                    blocked = "down" if control == "up_only" else "up"
                    edge = gated[-1] if blocked == "down" else gated[0]
                    up = getattr(mm.ConnectionObjectDirection, build["direction_map"][edge]["up"])
                    a, b = mm.ConnectionObjectDirection.BOX_TO_BALL, mm.ConnectionObjectDirection.BALL_TO_BOX
                    sim.close_gate(gate_ids[edge], up if blocked == "up" else (b if up == a else a))
            warm = cfg.get("warmup_requests", {})
            rates = None
            if 1 <= t <= warm.get("duration_s", 0):
                rates = [warm["per_level_per_s"]] * 2
            elif 0 <= offset < 2*cfg["request_block_s"]:
                rates = cfg["world_first_rates_up_down"][spec["world"]]
                if offset >= cfg["request_block_s"]:
                    rates = list(reversed(rates))
            if rates is not None:
                for side, count in enumerate(rates):
                    for index in range(next_request[side], next_request[side]+count):
                        _, _, ranked, final = seeds[index]
                        preferred = ranked[0]
                        permitted = (control == "two_way" or control == directions[side]+"_only")
                        selected = next(ch for ch in ranked if permitted or ch != cfg["study_channel"])
                        first, last = ("low","high") if side == 0 else ("high","low")
                        row = channels[selected]
                        via = list(row["mid_portals"])
                        if side:
                            via.reverse()
                        route = [row[first]] + via + [row[last]]
                        if selected != preferred:
                            rerouted[side] += 1
                            route.append(channels[preferred][last])
                        route.append(layout["anchors"][final])
                        person = agents[index]
                        aid = person.get_id()
                        ready_at = max(t,cutoff+dwell) if offset>=0 else t
                        waiting_for_dwell[ready_at].append((person,route))
                        deferred_requests += int(ready_at>t)
                        origin_side[aid] = side
                        pending.add(aid)
                    next_request[side] += count
                    demand[side] += count
            for person,route in waiting_for_dwell.pop(t,[]):
                person.clear_tasks()
                person.add_task_as_active(mm.SeekPortalTask(ports[route[0]], True))
                for name in route[1:]:
                    person.add_task_as_last(mm.SeekPortalTask(ports[name], True))
                person.add_task_as_last(mm.ExitTask())
            step = sim.step()
            sec = int(round(sim.get_clock().get_current_second()))
            if sec == 1:
                aid_to_index = {p.get_id():i for i,p in enumerate(agents)}
                for person in agents:
                    person.clear_tasks()
                    person.add_task_as_active(mm.WaitForeverTask(mm.WaitStyle.stand_still()))
            for person in step.get_deleted_agents():
                if not person.has_exited_with_success() or person.get_id() not in finished:
                    raise ValueError("Departure error or final exit before requested level transfer at second "+str(sec))
                departures += 1
            live = sim.get_all_agents()
            if len(live)+departures != len(seeds):
                raise ValueError("Population not conserved at second "+str(sec))
            per_floor = collections.Counter()
            phase = "before" if offset < 0 else ("control" if in_control else "recovery")
            for person in live:
                aid = person.get_id()
                floor = floor_names.get(str(person.get_current_floor_id()), "")
                per_floor[floor] += 1
                if sec <= cutoff:
                    if (not warm or sec == 1) and floor != seeds[aid_to_index[aid]][0]:
                        wrong_floor.add(aid)
                    if sec >= cutoff-cfg["history_s"]-1:
                        pos, vel = person.get_position(), person.get_velocity()
                        coords = (pos.get_x(),pos.get_y(),pos.get_z())
                        hw.writerow([sec,aid,*coords])
                        full_hash.update(struct.pack("<ii6d", sec,aid,*coords,vel.get_x(),vel.get_y(),vel.get_z()))
                old = previous_floor.get(aid)
                if floor != old:
                    ch = owner.get(floor)
                    if ch is not None:
                        side = (0 if old == levels[0] and floor == parts[ch][0] else
                                1 if old == levels[1] and floor == parts[ch][-1] else None)
                        if side is not None:
                            entries[phase,ch,side] += 1
                            if ch == cfg["study_channel"] and control not in ("two_way", directions[side]+"_only"):
                                forbidden.append((sec,aid,side))
                            trace[aid] = (ch,side,set())
                    if aid in trace:
                        ch, side, seen = trace[aid]
                        if floor in parts[ch]:
                            seen.add(floor)
                        elif floor in levels:
                            if floor == levels[1-side] and seen == set(parts[ch]):
                                traversals[phase,ch,side] += 1
                            del trace[aid]
                    if aid in pending:
                        side = origin_side[aid]
                        if floor == levels[1-side]:
                            first_arrived[side] += 1
                            pending.remove(aid)
                            finished.add(aid)
                previous_floor[aid] = floor
            if sec >= cutoff or (warm and sec >= cutoff-cfg["history_s"]):
                nmin = min(nmin, len(live))
                if nmin <= cfg["minimum_active_exclusive"]:
                    raise ValueError("Insufficient measured population")
                sw.writerow([sec,len(live),per_floor[levels[1]],per_floor[levels[0]],*demand,*first_arrived,
                             *rerouted,departures,len(pending)])
            if sec % 60 == 0:
                write(branch/"progress.json",dict(second=sec, active=len(live), arrivals=first_arrived))
    expected_requests = (cfg["warmup_requests"]["duration_s"]*cfg["warmup_requests"]["per_level_per_s"]
                         if cfg.get("history_only") else width)
    if waiting_for_dwell or wrong_floor or forbidden or demand != [expected_requests]*2 or min(first_arrived) == 0:
        raise ValueError("Check initial floors, gate violations, demand and transfers: "+repr(
            (len(wrong_floor), forbidden[:3], demand, first_arrived)))
    del sim
    run = project.create_simulation_run("GuidedVisitReplay")
    run.connect(str(db))
    project.save(str(branch/"bund_behavior_replay.mm"))
    project.close()
    def counts(counter):
        return [[phase,ch,directions[side],n] for (phase,ch,side),n in sorted(counter.items())]
    return dict(success=True, native_done=True, final_second=sec, minimum_active=nmin, exits=departures,
                requests=demand, first_level_arrivals=first_arrived, rerouted=rerouted, unresolved=len(pending),
                deferred_requests=deferred_requests,
                history_sha256=full_hash.hexdigest(), observed_gate_violations=len(forbidden),
                physical_entries=counts(entries), complete_sampled_passages=counts(traversals), issues=issues)


exp, branch, root = [Path(os.environ[key]) for key in ("BUND_EXPERIMENT","BUND_BRANCH","BUND_REPO")]
try:
    result = execute(exp, branch, root)
except Exception:
    result = dict(success=False, error=traceback.format_exc())
write(branch/"run_report.json", result)
