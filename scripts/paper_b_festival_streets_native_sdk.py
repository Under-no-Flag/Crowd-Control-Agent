"""MassMotionConsole worker for the paired commercial street visits and independent replay."""
import csv
from collections import defaultdict
from dataclasses import astuple
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback

import massmotion_11_0 as mm

JOB = json.loads(Path(os.environ["FESTIVAL_STREET_JOB"]).read_text(encoding="utf8"))
sys.path.insert(0,JOB["scripts"])
from build_paper_b_festival_streets_sdk import build
from build_paper_b_scenic_gorge_sdk import directed
from paper_b_festival_streets import quay_doors, sensors, visitors, waypoints
from reference_camera_sdk import camera_viewpoint

OUT = Path(JOB["folder"])
CFG = JOB["config"]
KEY = JOB["scene"]
SCENE = CFG["scenes"][KEY]
DATABASE = OUT/(SCENE["stem"]+".mmdb")


def save(result):
    name = OUT/(JOB["mode"]+"_receipt.json")
    tmp = name.with_suffix(".part")
    tmp.write_text(json.dumps(result,indent=2),encoding="utf8")
    tmp.replace(name)


def xyz(p):
    return p.get_x(),p.get_y(),p.get_z()


def positions_to_counts(points,areas):
    counts = [0]*len(areas)
    for x,y,z in points:
        for i,cell in enumerate(areas):
            if cell.contains(x,y,z):
                counts[i] += 1
    return counts


def configure(project,control):
    for trip in project.get_journeys():
        trip.set_enabled(False)
    if KEY=="quays":
        for n in SCENE["links"]:
            link = project.get_link(n)
            link.set_direction(directed(link,"x"))
    else:
        outer = project.get_ramp("GardenRamp")
        outer.set_direction(directed(outer,"x",False))
        if control=="court_walk":
            main = project.get_ramp("HighRamp")
            main.set_direction(directed(main,"x"))
        inside = control!="usual"
        for i in range(len(SCENE["counters"])):
            for prefix,visible in (("Front",not inside),("Yard",inside)):
                for obj in ("Counter","Canopy"):
                    project.get_visual(prefix+obj+str(i)).set_visible(visible)
            project.get_barrier("YardFootprint"+str(i)).set_enabled(inside)


def assign(person,row,control,ports):
    origin = SCENE["origins"][row.origin]
    steps = []
    if row.at<CFG["opening_s"]:
        steps.extend([mm.SeekPortalTask(ports["Meet"+row.origin],True),
                      mm.WaitUntilTimeTask(CFG["opening_s"],mm.WaitStyle.stand_still())])
    marker,shop,exit_name = waypoints(KEY,control,row,origin)
    if marker:
        steps.append(mm.SeekPortalTask(ports[marker],True))
    if shop:
        steps.extend([mm.SeekPortalTask(ports[shop],True),
                      mm.WaitForDurationTask(row.dwell,mm.WaitStyle.stand_still())])
    steps.extend([mm.SeekPortalTask(ports[exit_name],True),mm.ExitTask()])
    person.clear_tasks()
    person.add_task_as_active(steps[0])
    for task in steps[1:]:
        person.add_task_as_last(task)


def run():
    p = mm.Project.open(JOB["model"])
    p.set_working_directory(str(OUT))
    control = JOB["control"]
    configure(p,control)
    ports = {v.get_name():v.get_id() for v in p.get_portals()}
    floors = {n:p.get_floor(n).get_id() for n in SCENE["origins"]}
    gates = ([p.get_link(n).get_id() for n in ("NorthDoor","SouthDoor","CanalDoor")]
             if KEY=="quays" else [p.get_ramp("GardenRamp").get_id()])
    profile = p.get_profile("Shoppers").get_id()
    opts = mm.SimulationOptions()
    opts.add_extra_goals(list(ports.values()))
    opts.set_random_seed(JOB.get("engine_seed", JOB["seed"]))
    threads = JOB["config"].get("simulation_threads", 8)
    opts.set_thread_count(threads)
    sim = mm.Simulation.create(p,"StreetRun",str(DATABASE),opts)
    issues = [i.get_summary()+" "+i.get_description() for i in sim.get_issues()]
    if not sim.is_valid() or issues:
        raise ValueError(repr(issues))
    if "history_seed" in JOB:
        sys.path.insert(0, str(Path(JOB["scripts"]).parent/"src"))
        from crowd_control_agent.simulation.paired_history import street_schedule
        schedule = street_schedule(visitors, CFG, KEY, JOB["arrival"], JOB["seed"], JOB["history_seed"])
    else:
        schedule = visitors(CFG,KEY,JOB["arrival"],JOB["seed"])
    by_time = defaultdict(list)
    for v in schedule:
        by_time[v.at].append(v)
    areas = sensors(KEY)
    fps = CFG["fps"]
    created = completed = 0
    history = hashlib.sha256()
    previous = (None,)*len(gates)
    events = []
    with (OUT/"frames.csv").open("w",newline="") as log, (OUT/"population.csv").open("w",newline="") as pop, (OUT/"visitors.csv").open("w",newline="") as roster:
        frames,population,people = csv.writer(log),csv.writer(pop),csv.writer(roster)
        frames.writerow(["second","frame","created","live","completed",*[c.name for c in areas]])
        population.writerow(["frame","created","completed_before","completed_after"])
        people.writerow(["id","at","origin","x","z","counter","dwell"])
        for t in range(CFG["duration_s"]):
            opened = quay_doors(CFG,control,t) if KEY=="quays" else (control=="court_walk",)
            if opened!=previous:
                for gate,old,new in zip(gates,previous,opened):
                    if new!=old:
                        (sim.open_gate if new else sim.close_gate)(gate)
                events.append(dict(second=t,opened=list(opened)))
                previous = opened
            pending = []
            for row in by_time[t]:
                req = mm.AgentRequest(floors[row.origin])
                req.set_profile(profile)
                req.set_position(mm.Vec3d(row.x,SCENE["floors"][row.origin][-1],row.z))
                pending.append((row,sim.request_new_agent(req)))
            for sub in range(fps):
                tick = sim.step()
                if len(tick.get_created_agents())!=len(pending):
                    raise ValueError("Declared demand and native births differ")
                for row,agent in pending:
                    assign(agent,row,control,ports)
                    people.writerow([agent.get_id(),*astuple(row)])
                created += len(pending)
                pending.clear()
                before = completed
                for agent in tick.get_deleted_agents():
                    if not agent.has_exited_with_success():
                        raise ValueError("Unsuccessful deletion on the street")
                    completed += 1
                frame = t*fps+sub
                population.writerow([frame,created,before,completed])
            active = sim.get_all_agents()
            if len(active)!=created-completed:
                raise ValueError("Native visitor population mismatch")
            counts = positions_to_counts((xyz(a.get_position()) for a in active),areas)
            frames.writerow([t+1,frame,created,len(active),completed,*counts])
            if t<CFG["opening_s"]:
                history.update(bytes(str(counts)+"\n","ascii"))
    if not sim.is_done():
        raise ValueError("Incomplete native clock")
    del sim
    replay = p.create_simulation_run("StreetPlayback")
    replay.connect(str(DATABASE))
    p.save(str(OUT/"playback.mm"))
    p.close()
    return dict(created=created,completed=completed,events=events,issues=issues,simulation_threads=threads,
                public_sha256=history.hexdigest(),
                demand_sha256=hashlib.sha256(repr(schedule).encode("ascii")).hexdigest())


def audit():
    areas = sensors(KEY)
    counter_set = "inside_counters" if KEY=="terraces" and JOB["control"]!="usual" else "counters"
    counters = SCENE[counter_set]
    with (OUT/"visitors.csv").open() as f:
        roster = {int(v["id"]):v for v in csv.DictReader(f)}
    live_streak = defaultdict(int)
    longest = defaultdict(int)
    previous = {}
    overlap_s = slow_shopper_s = different = checked = 0
    db = mm.Database.open(str(DATABASE))
    try:
        if db.get_frame_rate()!=CFG["fps"] or db.get_last_frame()+1!=CFG["duration_s"]*CFG["fps"]:
            raise ValueError("Archive timebase differs from registration")
        with (OUT/"frames.csv").open() as f, (OUT/"archive_counts.csv").open("w",newline="") as out:
            writer = csv.writer(out)
            writer.writerow(["second","frame",*[c.name for c in areas]])
            for line in csv.DictReader(f):
                frame = int(line["frame"])
                positions = {int(v.get_agent_id()):xyz(v.get_position()) for v in db.get_frame_data(frame)}
                counts = positions_to_counts(positions.values(),areas)
                different += sum(int(line[c.name])!=counts[i] for i,c in enumerate(areas))
                checked += len(areas)
                writer.writerow([line["second"],frame,*counts])
                front_waiters = through = 0
                for agent,(x,y,z) in positions.items():
                    v = roster[agent]
                    on_street = KEY=="terraces" and -18<=x<=9 and abs(z)<=2.9 and abs(y)<.7
                    if int(v["dwell"])==0:
                        through += int(on_street)
                        continue
                    u,h,w = counters[int(v["counter"])]
                    near = (x-u)**2+(z-w)**2<=2.25 and abs(y-h)<.7
                    live_streak[agent] = live_streak[agent]+1 if near else 0
                    longest[agent] = max(longest[agent],live_streak[agent])
                    if on_street and near and agent in previous:
                        x0,_,z0 = previous[agent]
                        front_waiters += int((x-x0)**2+(z-z0)**2<.25**2)
                overlap_s += int(front_waiters>0 and through>0)
                slow_shopper_s += front_waiters
                previous = positions
    finally:
        db.close()
    with (OUT/"shop_checks.csv").open("w",newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["id","registered_dwell_s","longest_near_shop_s"])
        for agent,v in roster.items():
            if int(v["dwell"]):
                writer.writerow([agent,v["dwell"],longest[agent]])
    return dict(different=different,counter_checks=checked,street_mixed_shopping_seconds=overlap_s,
                stationary_shopper_seconds_in_street=slow_shopper_s)


def capture():
    t = CFG["screens"]["second"]
    db = mm.Database.open(str(DATABASE))
    frame = t*CFG["fps"]
    population = len(db.get_frame_data(frame))
    db.close()
    p = mm.Project.open(str(OUT/"playback.mm"))
    for r in p.get_simulation_runs():
        r.set_visible(r.get_name()=="StreetPlayback")
    replay = p.get_simulation_run("StreetPlayback")
    replay.connect(str(DATABASE))
    replay.set_enabled(True)
    replay.set_visible(True)
    v = mm.View.create_from(p)
    v.set_resolution(1920,1080)
    v.set_animated_avatars_enabled(True)
    v.set_draw_animated_avatar(True)
    v.set_background_color(mm.Color(*((.87,.91,.89) if KEY=="quays" else (.75,.82,.86))))
    v.hide_time()
    for camera in SCENE["cameras"]:
        v.apply_bookmark(p.get_bookmark("RW_camera_"+camera["name"]))
        v.set_viewpoint(camera_viewpoint(mm,camera))
        v.set_playback_time(t)
        v.refresh()
        v.capture_image(str(OUT/(camera["name"]+".png")))
    save(dict(success=True,second=t,frame=frame,population=population))
    os._exit(0)  # Native 11.0.12 offscreen View may fault in the destructor after saving.


try:
    if JOB["mode"]=="build":
        build(Path(JOB["model"]),CFG,KEY)
        result = {}
    elif JOB["mode"]=="run":
        result = run()
    elif JOB["mode"]=="audit":
        result = audit()
    elif JOB["mode"]=="capture":
        capture()
    else:
        raise ValueError("Unknown worker operation")
    save(dict(success=True,**result))
except Exception:
    save(dict(success=False,error=traceback.format_exc()))
