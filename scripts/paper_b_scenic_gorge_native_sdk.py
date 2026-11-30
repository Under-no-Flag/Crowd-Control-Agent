"""MassMotionConsole SDK worker for the gorge tour, its physical gates and its stills."""
import csv
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
from dataclasses import astuple
from collections import defaultdict

import massmotion_11_0 as mm

JOB = json.loads(Path(os.environ["GORGE_JOB"]).read_text(encoding="utf8"))
sys.path.insert(0,JOB["scripts"])
from build_paper_b_scenic_gorge_sdk import build, directed
from paper_b_scenic_gorge import PHOTO_POINTS, camera_counts, meter_state, visitors
from reference_camera_sdk import camera_viewpoint

OUT = Path(JOB["folder"])


def save(data):
    path = OUT/(JOB["mode"]+"_receipt.json")
    partial = path.with_suffix(".part")
    partial.write_text(json.dumps(data,indent=2),encoding="utf8")
    partial.replace(path)


def xyz(pos):
    return pos.get_x(),pos.get_y(),pos.get_z()


def run(cfg):
    project = mm.Project.open(JOB["model"])
    project.set_working_directory(str(OUT))
    for trip in project.get_journeys():
        trip.set_enabled(False)
    for name,increasing in [("RidgeUp",True),("RidgeDown",False)]:
        stair = project.get_stair(name)
        stair.set_direction(directed(stair,"z",increasing))
    timed = "control_at_s" in cfg
    bridge = project.get_link("TimberBridge")
    if timed:
        bridge.set_gated(True)
        reverse = directed(bridge,"x",False)
    if not timed and JOB["control"] in ("loop","loop_meter"):
        mouth = project.get_link("TimberBridge")
        mouth.set_direction(directed(mouth,"x"))
    gate = project.get_link("EntryGate")
    forward = directed(gate,"x")
    gate_id = gate.get_id()
    decks = {n:project.get_floor(n).get_id() for n in ("FallsDeck","EntryPlaza")}
    ports = {item.get_name():item.get_id() for item in project.get_portals()}
    profile = project.get_profile("Visitors").get_id()
    opts = mm.SimulationOptions()
    opts.set_random_seed(JOB.get("engine_seed", JOB["seed"]))
    threads = cfg.get("simulation_threads", 1)
    if type(threads) is not int or not 1 <= threads <= 4:
        raise ValueError("Expected 1 to 4 MassMotion simulation threads")
    opts.set_thread_count(threads)
    opts.add_extra_goals(list(ports.values()))
    database = OUT/"gorge.mmdb"
    sim = mm.Simulation.create(project,"GorgeRun",str(database),opts)
    issues = [i.get_summary()+" "+i.get_description() for i in sim.get_issues()]
    if not sim.is_valid() or issues:
        raise RuntimeError("Native initialization: "+repr(issues))
    sim.open_gate(gate_id)
    if timed:
        sim.open_gate(bridge.get_id())
    if "history_seed" in JOB:
        sys.path.insert(0, str(Path(JOB["scripts"]).parent/"src"))
        from crowd_control_agent.simulation.paired_history import gorge_schedule
        rows = gorge_schedule(visitors, cfg, JOB["arrival"], JOB["dwell"], JOB["seed"], JOB["history_seed"])
    else:
        rows = visitors(cfg,JOB["arrival"],JOB["dwell"],JOB["seed"])
    plans = defaultdict(list)
    for row in rows:
        plans[row.at].append(row)
    cut = cfg["cutoff_s"]
    closed = False
    metered = JOB["control"] in ("meter","loop_meter")
    rules = cfg["meter"]
    released_reports = {}
    history = hashlib.sha256()
    created = completed = 0
    switches = []
    fps = cfg["fps"]
    with (OUT/"frames.csv").open("w",newline="",encoding="utf8") as f, (OUT/"visitors.csv").open("w",newline="",encoding="utf8") as people, (OUT/"population.csv").open("w",newline="",encoding="utf8") as pop:
        data,roster,population = csv.writer(f),csv.writer(people),csv.writer(pop)
        data.writerow(["second","frame","closed_in","created","live","completed",*[f"cell{i}" for i in range(5)],"west_mouth","east_mouth","plaza_gate"])
        population.writerow(["frame","created","completed_before","completed_after"])
        roster.writerow(["id","birth_at","initial","x","z","photo","dwell"])
        for t in range(cfg["duration_s"]):
            sample = t-rules["report_lag_s"]
            start = cfg.get("control_at_s",cut)
            if timed and t==start and JOB["control"] in ("loop","loop_meter"):
                sim.close_gate(bridge.get_id(),reverse)
            if metered and t>=start and (t-start)%rules["sample_period_s"]==0 and sample in released_reports:
                peak,west,east = released_reports[sample]
                desired = meter_state(closed,peak,west,east,rules)
                if closed!=desired:
                    (sim.close_gate if desired else sim.open_gate)(gate_id,forward)
                    closed = desired
                    switches.append({"at":t,"observed_at":sample,"closed":closed,"bridge":peak,"west":west,"east":east})
            pending = []
            for row in plans.get(t,()):
                req = mm.AgentRequest(decks["FallsDeck" if row.initial else "EntryPlaza"])
                req.set_profile(profile)
                req.set_position(mm.Vec3d(row.x,4,row.z))
                pending.append((row,sim.request_new_agent(req)))
            for sub in range(fps):
                if sim.is_done():
                    raise ValueError("Native clock ended before the registered horizon")
                summary = sim.step()
                if len(summary.get_created_agents())!=len(pending):
                    raise ValueError("Native visitor birth count differs from the registered demand")
                for row,person in pending:
                    person.clear_tasks()
                    if row.initial:
                        person.add_task_as_active(mm.WaitUntilTimeTask(cut+row.dwell,mm.WaitStyle.stand_still()))
                    else:
                        person.add_task_as_active(mm.SeekPortalTask(ports["View%02d"%row.photo],True))
                        person.add_task_as_last(mm.WaitForDurationTask(row.dwell,mm.WaitStyle.stand_still()))
                    person.add_task_as_last(mm.SeekPortalTask(ports["ValleyExit"],True))
                    person.add_task_as_last(mm.ExitTask())
                    roster.writerow([person.get_id(),*astuple(row)])
                created += len(pending)
                pending = []
                before = completed
                for person in summary.get_deleted_agents():
                    if not person.has_exited_with_success():
                        raise ValueError("Visitor deleted without completing a native exit")
                    completed += 1
                frame = t*fps+sub
                population.writerow([frame,created,before,completed])
            active = sim.get_all_agents()
            if created != len(active)+completed:
                raise ValueError("Demand not conserved")
            cells,west,east,plaza = camera_counts(xyz(p.get_position()) for p in active)
            # This observation becomes available only after the registered reporting delay.
            observed_at = t+1
            released_reports[observed_at] = max(cells),west,east
            if observed_at+rules["report_lag_s"]<=cut:
                history.update(bytes(f"{observed_at},{cells},{west},{east},{plaza}\n","ascii"))
            data.writerow([observed_at,frame,int(closed),created,len(active),completed,*cells,west,east,plaza])
    if not sim.is_done():
        raise ValueError("Native run exceeds the registered horizon")
    del sim
    replay = project.create_simulation_run("GorgePlayback")
    replay.connect(str(database))
    project.save(str(OUT/"playback.mm"))
    project.close()
    return {"created":created,"completed":completed,"issues":issues,"public_sha256":history.hexdigest(),
            "demand_sha256":hashlib.sha256(repr(rows).encode("ascii")).hexdigest(),"switches":switches}


def audit_positions(cfg):
    """Reopen all saved frames to recover the public spatial measurements independently."""
    db = mm.Database.open(str(OUT/"gorge.mmdb"))
    measured = []
    max_error = mismatches = 0
    try:
        if db.get_frame_rate()!=cfg["fps"] or db.get_last_frame()!=cfg["duration_s"]*cfg["fps"]-1:
            raise ValueError("Unexpected native replay timebase")
        with (OUT/"frames.csv").open(encoding="utf8") as f:
            for row in csv.DictReader(f):
                t = int(row["frame"])
                frame = db.get_frame_data(t)
                cells,w,e,p = camera_counts(xyz(person.get_position()) for person in frame)
                expected = [int(row[k]) for k in ("cell0","cell1","cell2","cell3","cell4","west_mouth","east_mouth","plaza_gate")]
                values = cells+[w,e,p]
                diffs = [abs(i-j) for i,j in zip(values,expected)]
                max_error = max(max_error,*diffs)
                mismatches += sum(n!=0 for n in diffs)
                measured.append([t,len(frame),*values])
    finally:
        db.close()
    with (OUT/"archive_counts.csv").open("w",newline="",encoding="utf8") as f:
        writer = csv.writer(f)
        writer.writerow(["frame","population","cell0","cell1","cell2","cell3","cell4","west_mouth","east_mouth","plaza_gate"])
        writer.writerows(measured)
    return {"frames":len(measured),"counter_checks":len(measured)*8,"different":mismatches,"max_abs_difference":max_error}


def capture(cfg):
    frame = cfg["capture"]["second"]*cfg["fps"]
    database = OUT/"gorge.mmdb"
    db = mm.Database.open(str(database))
    n = len(db.get_frame_data(frame))
    db.close()
    p = mm.Project.open(str(OUT/"playback.mm"))
    for other in p.get_simulation_runs():
        other.set_visible(other.get_name()=="GorgePlayback")
    replay = p.get_simulation_run("GorgePlayback")
    replay.connect(str(database))
    replay.set_enabled(True)
    replay.set_visible(True)
    view = mm.View.create_from(p)
    view.set_resolution(1920,1080)
    view.set_background_color(mm.Color(.87,.92,.93))
    view.set_animated_avatars_enabled(True)
    view.set_draw_animated_avatar(True)
    view.hide_time()
    for camera in cfg["cameras"]:
        view.apply_bookmark(p.get_bookmark("RW_camera_"+camera["name"]))
        view.set_viewpoint(camera_viewpoint(mm,camera))
        view.set_playback_time(frame/cfg["fps"])
        view.refresh()
        view.capture_image(str(OUT/(camera["name"]+".png")))
    save({"success":True,"frame":frame,"population":n})
    # This read-only renderer in 11.0.12 can fault while destroying an offscreen view after PNG export.
    os._exit(0)


try:
    cfg = JOB["config"]
    if JOB["mode"]=="build":
        build(Path(JOB["model"]),cfg)
        result = {}
    elif JOB["mode"]=="run":
        result = run(cfg)
        result["simulation_threads"] = cfg.get("simulation_threads", 1)
    elif JOB["mode"]=="audit":
        result = audit_positions(cfg)
        if JOB.get("measure_return"):
            from audit_paper_b_gorge_return import recount
            result["return_route"] = recount(JOB)
    elif JOB["mode"]=="capture":
        result = capture(cfg)
    else:
        raise ValueError("Unknown gorge worker operation")
    save({"success":True,**result})
except Exception:
    save({"success":False,"error":traceback.format_exc()})
