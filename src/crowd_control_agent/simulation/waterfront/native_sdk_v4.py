"""Single native branch. Host Python handles RTree replay after the SDK closes."""
from collections import defaultdict, deque
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import struct
import sys
import traceback
import massmotion_11_0 as mm


def checksum(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1048576), b""):
            h.update(block)
    return h.hexdigest()


def xyz(p):
    return p.get_x(), p.get_y(), p.get_z()


def d2(a, b):
    return sum((x-y)**2 for x, y in zip(a, b))


def run(job, out):
    from rules_v4 import admission, controlled
    db = out/"people.mmdb"
    if checksum(Path(job["model"])) != job["model_sha256"]:
        raise ValueError("Bund v4 model changed before launch")
    p = mm.Project.open(job["model"])
    p.set_working_directory(str(out))
    p.set_start_time_in_seconds(0)
    fps = job["fps"]
    cut = job["prefix"] * fps
    end = cut + job["duration"] * fps
    p.set_duration_in_seconds(end // fps + 1)
    p.set_frame_rate(fps)
    profile = p.get_profile("WT_Visitor").get_id()
    floors = {x.get_name(): x.get_id() for x in p.get_floors()}
    ports = {k: p.get_portal(k).get_id() for k in job["targets"]}
    # Resolve the original roster names to in-memory goals only.
    for field, prefix_name in (("exit_portals", "WX_"), ("guide_portals", "")):
        for key, spot in job.get(field, {}).items():
            x, h, z = spot["xyz"]
            dx, dz = spot["half_xz"]
            pts = [mm.Vec2d(x + sx, z + sz)
                   for sx, sz in [(-dx, -dz), (dx, -dz), (dx, dz), (-dx, dz)]]
            portal = p.create_portal(prefix_name + key, mm.MeshGeometry.create_flat_polygon(h, pts))
            portal.set_visible(False)
            ports[key] = portal.get_id()
    opts = mm.SimulationOptions()
    opts.set_random_seed(job["seed"])
    opts.set_thread_count(job["simulation_threads"])
    opts.add_extra_goals(list(ports.values()))
    directions = {}
    gates = []
    for ob in list(p.get_stairs())+list(p.get_ramps()):
        name = ob.get_name()
        ch = job["channels"].get(name)
        a, b = job["edges"][name]["centers"]
        box, ball = xyz(ob.get_box_goal_line().get_midpoint()), xyz(ob.get_ball_goal_line().get_midpoint())
        flip = d2(box, b) < d2(box, a)
        if not ob.is_gated() or max(d2(box, b if flip else a), d2(ball, a if flip else b)) > .25:
            raise ValueError("Unexpected gate geometry "+repr((name, box, ball, a, b)))
        for side in (0, 1):
            if controlled(ch, name, side):
                reverse = bool(side) != flip
                d = mm.ConnectionObjectDirection.BALL_TO_BOX if reverse else mm.ConnectionObjectDirection.BOX_TO_BALL
                gates.append((name, ch, side, ob.get_id(), d))
                directions[name+str(side)] = "Ball" if reverse else "Box"
    if len(gates) != 16:
        raise ValueError("Expected 16 directional endpoints")
    sim = mm.Simulation.create(p, "BundV2041", str(db), opts)
    issues = [e.get_description() for e in sim.get_issues()]
    if not sim.is_valid():
        raise ValueError("Invalid model "+repr(issues))
    roster = job["rows"]
    schedule, releases = defaultdict(list), defaultdict(list)
    for i, row in enumerate(roster):
        schedule[row["at"]].append(i)
    waiting = defaultdict(deque)
    live, ids, current, held = {}, {}, {}, set()
    events, states, paths = [], [], {}
    requested = born = departed = invalid = checks = 0
    prefix = hashlib.sha256()
    sample = struct.Struct("<iIffffB").pack
    policy = job["action"]
    snapshots = {}
    links = {name: oid for name, ch, side, oid, d in gates}

    def walk(agent, i, k, change=False):
        row = roster[i]
        goals, prev = [], row["group"]
        for dest in list(row.get("via", [])) + [row["goal"]]:
            guides = job["orders"].get(prev+">"+dest, []) if cut <= k < cut+600*fps else []
            for target in guides+[dest]:
                if target != (goals[-1] if goals else row["group"]):
                    goals.append(target)
            prev = dest
        agent.clear_tasks()
        agent.add_task_as_active(mm.SeekPortalTask(ports[goals[0]], True))
        for goal in goals[1:]:
            agent.add_task_as_last(mm.SeekPortalTask(ports[goal], True))
        agent.add_task_as_last(mm.ExitTask())
        events.append([k, i, "change" if change else "go", int(agent.get_id()), " ".join(goals)])

    with (out/"samples.bin").open("wb") as samples, (out/"frames.csv").open("w", newline="") as f:
        ledger = csv.writer(f)
        ledger.writerow(("frame","due","born","exits","outside","live","dwell"))
        for k in range(end):
            if sim.is_done():
                raise RuntimeError("Short run")
            t = (k-cut) // fps
            for name, ch, side, obj, d in gates:
                key = name+str(side)
                state = admission(policy, ch, side, t)
                if current.get(key) != state:
                    (sim.open_gate if state else sim.close_gate)(obj, d)
                    current[key] = state
                    states.append([k, key, state])
                if not (sim.is_gate_open_to_all if state else sim.is_gate_closed_to_all)(obj, d):
                    raise RuntimeError("Unexpected gate state "+repr([k, key]))
                checks += 1
            if cut and k == cut:
                for aid, agent in live.items():
                    if ids[aid] not in held:
                        walk(agent, ids[aid], k, True)
            for i, agent in releases.pop(k, ()):
                held.remove(i)
                walk(agent, i, k)
            for i in schedule.get(k, ()):
                requested += 1
                waiting[roster[i]["origin"]].append(i)
            pending = []
            for group in sorted(waiting):
                q = waiting[group]
                for _ in range(len(q)):
                    i = q.popleft()
                    row = roster[i]
                    req = mm.AgentRequest(floors[row["floor"]])
                    req.set_profile(profile)
                    pos = mm.Vec3d(*row["xyz"])
                    req.set_position(pos)
                    if policy == "open":
                        target = ports[row["goal"]]
                        if sim.exists_path_to(target, pos, floors[row["floor"]]):
                            paths[i] = sim.get_distance_along_path_to(target, pos, floors[row["floor"]])
                    pending.append((i, sim.request_new_agent(req)))
            new = {int(a.get_id()) for a in sim.create_agents()}
            sim.choose_agent_targets()
            tick = sim.move_agents()
            # Capture runtime membership immediately around every switch.
            if cut and cut-1 <= k <= cut+600*fps and (k-cut) % (10*fps) in (0,1,10*fps-1,10*fps-2):
                snapshots[k] = {name: sorted(int(a.get_id()) for a in sim.get_agents_on(oid))
                                for name, oid in links.items()}
            for i, agent in pending:
                aid = int(agent.get_id())
                row = roster[i]
                if aid not in new:
                    waiting[row["origin"]].append(i)
                    continue
                new.remove(aid)
                born += 1
                live[aid], ids[aid] = agent, i
                events.append([k, i, "in", aid, row["floor"]])
                if row["release"] > k+1:
                    agent.clear_tasks()
                    agent.add_task_as_active(mm.WaitForeverTask(mm.WaitStyle.stand_still()))
                    held.add(i)
                    releases[row["release"]].append((i, agent))
                else:
                    # The cut loop reassigns every non-held agent before its next move.
                    if k + 1 != cut:
                        walk(agent, i, k+1)
            if new:
                raise RuntimeError("Unexpected births")
            for agent in tick.get_deleted_agents():
                aid = int(agent.get_id())
                i = ids[aid]
                goal = job["targets"][roster[i]["goal"]]
                ok = agent.has_exited_with_success()
                events.append([k, i, "out" if ok else "failed", aid, roster[i]["goal"]])
                departed += 1
                invalid += int(not ok)
                del live[aid]
            outside = sum(map(len, waiting.values()))
            if born + outside != requested or born - departed != len(live):
                raise RuntimeError("Population mismatch")
            ledger.writerow([k, requested, born, departed, outside, len(live), len(held)])
            if k < cut or (k+1) % fps == 0:
                buf = bytearray()
                for aid, person in live.items():
                    i = ids[aid]
                    buf.extend(sample(k, i, *xyz(person.get_position()), person.get_speed(), i in held))
                if k < cut:
                    prefix.update(buf)
                if (k+1) % fps == 0:
                    samples.write(buf)
        sim.step()
    sim.stop()
    if checks != 16 * end:
        raise RuntimeError("Incomplete directional gate checks")
    del sim
    p.close()
    with (out/"events.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["frame","index","event","agent","detail"])
        writer.writerows(events)
    return dict(success=True, issues=issues, simulation_threads=job["simulation_threads"],
                native_database_sha256=checksum(db), born=born, exits=departed, failed=invalid,
                remaining=len(live), outside=outside, prefix_sha256=prefix.hexdigest(),
                gate_checks=checks, snapshots=snapshots, states=states, gate_ends=directions, shortest_paths=paths)


path = Path(os.environ["WATERFRONT_JOB"])
try:
    job = json.loads(path.read_bytes())
    sys.path.insert(0, job["sdk_dir"])
    result = run(job, path.parent)
except Exception:
    result = dict(success=False, traceback=traceback.format_exc())
(path.parent/"gate1_receipt.json").write_text(json.dumps(result), encoding="utf-8")
if not result["success"]:
    raise RuntimeError(result["traceback"])
