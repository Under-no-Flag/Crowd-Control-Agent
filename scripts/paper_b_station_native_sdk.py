"""MassMotionConsole entry for the station model, its native runs and playback stills."""
import csv
import hashlib
import json
import os
import random
import sys
import traceback
from pathlib import Path

import massmotion_11_0 as mm

job = json.loads(Path(os.environ["STATION_JOB"]).read_text(encoding="utf8"))
sys.path.insert(0, job["scripts"])
from build_paper_b_station_sdk import build
from paper_b_station_policy import HallReport, dispatch

SIDES = ("West","East")


def simulate(cfg, folder):
    project = mm.Project.open(job["model"])
    project.set_working_directory(str(folder))
    floors = {f.get_name(): f.get_id() for f in project.get_floors()}
    reserves = {s.lower():project.get_link(s+"ReserveLane").get_id() for s in SIDES}
    exits = [project.get_portal(s+"StreetExit").get_id() for s in SIDES]
    profile = project.get_profile("Passengers").get_id()
    opts = mm.SimulationOptions()
    threads = cfg.get("simulation_threads", 1)
    if type(threads) is not int or not 1 <= threads <= 4:
        raise ValueError("Expected 1 to 4 MassMotion simulation threads")
    opts.set_thread_count(threads)
    opts.set_random_seed(cfg["native_seed"])
    opts.add_extra_goals(exits)
    database = folder/"station.mmdb"
    sim = mm.Simulation.create(project, "StationRun", str(database), opts)
    issues = [i.get_description() for i in sim.get_issues()]
    if not sim.is_valid() or issues:
        raise RuntimeError("Station network initialization: "+repr(issues))
    for gate in reserves.values():
        sim.close_gate(gate)

    history_rng = random.Random(cfg["history_seed"])
    pulse_rng = random.Random(job["seed"])
    doors = [car+dx for car in cfg["car_centres_x_m"] for dx in cfg["door_offsets_x_m"]]
    pulse_hash = hashlib.sha256()
    if cfg.get("platform_stock"):
        sys.path.insert(0, str(Path(job["scripts"]).parent/"src"))
        from crowd_control_agent.simulation.paired_history import platform_stock
    created = completed = 0
    reports = []
    decision = None
    rules = cfg["policy"]
    with (folder/"frames.csv").open("w", newline="", encoding="utf8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["second","created","active","completed","west","east","west_stair","east_stair"])
        while not sim.is_done():
            now = int(round(sim.get_clock().get_current_second()))
            if decision is None:
                side = dispatch(job["action"], now, cfg.get("control_at_s",cfg["cutoff_s"]), rules, reports)
                if side:
                    decision = {"side":side, "ordered_at":now, "opens_at":now+rules["staff_walk_s"]}
                    if job["action"] in ("field_dispatch","sustained_dispatch"):
                        decision["report"] = vars(next(r for r in reversed(reports) if r.available_at<=now))
                        if job["action"]=="sustained_dispatch":
                            times = {now-k*rules["inspection_period_s"] for k in (0,1,2)}
                            decision["last_inspections"] = [vars(r) for r in reports if r.available_at in times]
            if decision and now == decision["opens_at"]:
                sim.open_gate(reserves[decision["side"]])
            requests = []
            if now < cfg["cutoff_s"]:
                for _ in range(cfg["precut_hall_arrivals_per_s"]):
                    # Already in one ticket hall. Its opposite street exit is not connected from here
                    # without doubling back down the stairs; this warm-up has no bearing on future OD.
                    side = history_rng.randrange(2)
                    x = (-1 if side==0 else 1)*history_rng.uniform(45.2,48)
                    requests.append((SIDES[side]+"TicketHall", x, 5, history_rng.uniform(-4.5,4.5), side))
                if cfg.get("platform_stock"):
                    stock = platform_stock(cfg, now, cfg["history_seed"])
                    requests.extend(stock)
                    pulse_hash.update(repr(stock).encode("ascii"))
            elif any(0 <= now-cfg["cutoff_s"]-start < cfg["pulse_duration_s"] for start in cfg["pulse_starts_after_cut_s"]):
                for i in range(cfg["alighters_per_second"]):
                    sign = 1 if i%2==0 else -1
                    x = doors[i//2]+pulse_rng.uniform(-.54,.54)
                    z = sign*pulse_rng.uniform(13.25,14.22)
                    side = int(pulse_rng.random() >= job["west_probability"])
                    requests.append((("North" if sign==1 else "South")+"Platform", x, 0, z, side))
                pulse_hash.update(repr((now, requests)).encode("ascii"))
            for source, x, height, z, side in requests:
                req = mm.AgentRequest(floors[source])
                req.set_position(mm.Vec3d(x,height,z))
                req.set_profile(profile)
                req.set_goal(exits[side])
                sim.request_new_agent(req)
            summary = sim.step()
            created += len(summary.get_created_agents())
            for p in summary.get_deleted_agents():
                if not p.has_exited_with_success():
                    raise RuntimeError("Native traveler disappeared without a successful exit")
                completed += 1
            t = int(round(sim.get_clock().get_current_second()))
            counts = []
            for side in SIDES:
                people = sim.get_agents_on(floors[side+"TicketHall"])
                counts.append(sum(50<=abs(p.get_position().get_x())<56 for p in people))
            reports.append(HallReport(t,t+rules["report_lag_s"],*counts))
            stairs = [sim.get_population(project.get_stair(s+"Stair").get_id()) for s in SIDES]
            active = len(sim.get_all_agents())
            if active+completed!=created:
                raise ValueError("Native population balance failed")
            writer.writerow([t,created,active,completed,*counts,*stairs])
    del sim
    run = project.create_simulation_run("StationPlayback")
    run.connect(str(database))
    project.save(str(folder/"playback.mm"))
    project.close()
    return {"issues":issues,"created":created,"completed":completed,"decision":decision,
            "pulse_sha256":pulse_hash.hexdigest(),"history":[vars(r) for r in reports if r.observed_at<=cfg["cutoff_s"]]}


def capture(cfg, folder):
    database = folder/"station.mmdb"
    second = cfg["screenshots"]["second"]
    frame = second
    db = mm.Database.open(str(database))
    population = len(db.get_frame_data(frame))
    db.close()
    with (folder/"frames.csv").open(newline="", encoding="utf8") as stream:
        rows = list(csv.DictReader(stream))
        # A native frame is recorded after its births and before its motion/deletions.
        assert population == int(rows[frame]["created"])-int(rows[frame-1]["completed"])
    project = mm.Project.open(str(folder/"playback.mm"))
    run = project.get_simulation_run("StationPlayback")
    run.connect(str(database))
    run.set_enabled(True)
    run.set_visible(True)
    for other in project.get_simulation_runs():
        if other.get_name() != run.get_name():
            other.set_visible(False)
    view = mm.View.create_from(project)
    view.set_resolution(1920,1080)
    view.set_background_color(mm.Color(.94,.95,.96))
    view.set_animated_avatars_enabled(True)
    view.set_draw_animated_avatar(True)
    view.hide_time()
    cameras = {"overview": ((10,96,103),(0,1,0),35),
               "gate": ((66,21,31),(49,4.3,0),38),
               "platform": ((-8,25,35),(9,0,1),47)}
    for name,(eye,target,fov) in cameras.items():
        camera = mm.Viewpoint(mm.Vec3d(*eye),mm.Vec3d(*target),mm.Vec3d(0,1,0))
        camera.set_vertical_fov(fov)
        view.set_viewpoint(camera)
        view.set_playback_time(frame/cfg["native_hz"])
        view.refresh()
        view.capture_image(str(folder/(name+".png")))
    evidence = {"second":second,"frame":frame,"population":population,"cameras":cameras,"success":True}
    (folder/"capture_native.json").write_text(json.dumps(evidence,indent=2),encoding="utf8")
    # This dedicated reader owns no writable model/database. In 11.0.12 on Windows
    # destruction of a captured offscreen View can crash after all PNGs are saved.
    os._exit(0)


def check_observations(folder, cfg):
    path = folder/"station.mmdb"
    result = json.loads((folder/"run_native.json").read_text(encoding="utf8"))
    times = {cfg["cutoff_s"]-cfg["policy"]["report_lag_s"],cfg["cutoff_s"],cfg["measurement_end_s"],
             cfg["screenshots"]["second"]}
    times.update(range(cfg["cutoff_s"],cfg["measurement_end_s"],10))
    times.update(job.get("public_check_seconds", ()))
    if result["decision"] and "report" in result["decision"]:
        times.add(result["decision"]["report"]["observed_at"])
    with (folder/"frames.csv").open(newline="") as stream:
        live = {int(r["second"]):[int(r["west"]),int(r["east"])] for r in csv.DictReader(stream)}
    intervals = json.loads((folder/"camera_intervals.json").read_text(encoding="utf8"))
    samples = []
    db = mm.Database.open(str(path))
    try:
        for t in sorted(times):
            frame = t-1
            halls = {a:side for a,first,last,side in intervals if first<=frame<=last}
            counts = [0,0]
            for person in db.get_frame_data(frame):
                side = halls.get(person.get_agent_id())
                if side is not None and 50<=abs(person.get_position().get_x())<56:
                    counts[side] += 1
            samples.append({"second":t,"live":live[t],"archive":counts})
    finally:
        db.close()
    return {"samples":samples}


folder = Path(job["folder"])
try:
    if job["mode"]=="build":
        build(Path(job["model"]),job["config"])
        result = {"model":job["model"]}
    elif job["mode"]=="capture":
        result = capture(job["config"], folder)
    elif job["mode"]=="sensors":
        result = check_observations(folder,job["config"])
    else:
        result = simulate(job["config"], folder)
        result["simulation_threads"] = job["config"].get("simulation_threads", 1)
    result["success"] = True
except Exception:
    result = {"success":False,"error":traceback.format_exc()}
(folder/(job["mode"]+"_native.json")).write_text(json.dumps(result,indent=2),encoding="utf8")
if job.get("unified"):
    if job["mode"] == "sensors" and result["success"]:
        result["different"] = sum(s["live"] != s["archive"] for s in result["samples"])
    (folder/(job["mode"]+"_receipt.json")).write_text(json.dumps(result),encoding="utf8")
