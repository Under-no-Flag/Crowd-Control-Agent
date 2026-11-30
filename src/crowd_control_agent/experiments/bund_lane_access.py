"""Paired development and independent screening of Bund stair lanes and approach access."""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy

from shapely.geometry import LineString, box, shape

from crowd_control_agent.contracts import Branch, ExtendedInitialState, ObservationBundle
from crowd_control_agent.orchestration.native_capacity import queued_worker
from crowd_control_agent.provenance import digest, exclusive, freeze, read, sha, write
from crowd_control_agent.simulation.bund import BundRunner
from crowd_control_agent.simulation.bund_stair_lanes import install
from .bund_controls import paired_gate_model
from .bund_window import paired_result


GROUPS = {"original_lanes": ["lanes"], "access": ["split","up_only","down_only","metered"],
          "access_lanes": ["lanes"]}


def record_implementation(root, out, stage):
    package = root/"src/crowd_control_agent"
    modules = ("experiments/bund_lane_access", "experiments/bund_controls", "experiments/bund_window",
               "experiments/bund_event_worker", "simulation/bund_stair_lanes", "simulation/bund",
               "simulation/bund_native", "simulation/bund_visits", "simulation/massmotion",
               "analysis/bund_replay", "analysis/bund_queue", "evaluation/benchmark",
               "evaluation/bund_lane_access", "orchestration/native_capacity")
    versions = {name:sha(package/(name+".py")) for name in modules}
    freeze(out/"implementation"/stage/(digest(versions)+".json"),versions)


def prepare(root, out, preset):
    design = out/"design.json"
    if design.exists():
        frozen = read(design)
        if (frozen["preset"] != preset or any(sha(root/name)!=value for name,value in frozen["inputs"].items())
                or any(sha(out/"models"/name)!=value for name,value in frozen["models"].items())):
            raise ValueError("Changed lane/access design or model")
        return
    cfg = read(root/preset["base"])
    layout = read(root/cfg["layout"])
    network = layout["network"]
    floors = {s["name"]:shape(s["polygon"]) for s in network["floors"]}
    source = preset["new_lower_origin"]
    rectangle = box(source["x"][0],source["z"][0],source["x"][1],source["z"][1])
    if not floors[source["floor"]].covers(rectangle):
        raise ValueError("New approach outside walkable area")
    stair = next(q for q in network["connections"] if q["name"]=="Stair06")
    lines = [LineString([(x,z) for x,_,z in line]) for line in stair["explicit_goal_lines"]]
    geometry = dict(original_width_m=[line.length for line in lines],
                    landing_intersection_m=[line.intersection(floors[name]).length for line,name in
                                            zip(lines, ("LowerPromenade","MainPlatform"))],
                    arrival_clearance_m=rectangle.distance(floors[source["floor"]].boundary))
    models = out/"models"
    models.mkdir(exist_ok=True)
    for restricted in (False,True):
        tag = "active" if restricted else "usual"
        model = models/(tag+".mm")
        paired_gate_model(root/cfg["model"], model, cfg["issue_s"], cfg["issue_s"]+preset["control_s"],
                          restrict=restricted)
        audit_layout = deepcopy(layout)
        geometry["lane_goal_width_m"] = install(model, models/("lanes_"+tag+".mm"), audit_layout,
                                               preset["gap_m"], preset.get("down_width_fraction",.5))
        freeze(models/"lane_audit_layout.json", audit_layout)
    freeze(design,dict(preset=preset,geometry=geometry,groups=preset.get("groups",GROUPS),
           baseline="both lanes bidirectional before and throughout usual; directions switched only at cutoff",
           stop="first failed world per candidate; independent only after all eight development worlds pass",
           models={f.name:sha(f) for f in sorted(models.iterdir())},
           inputs={str(p):sha(root/p) for p in (preset["base"],preset["sites"],cfg["model"],cfg["layout"])}))


def lane_crossings(folder, start, duration, active):
    states = read(folder/"archive_states.json")["floors"]
    previous = {}
    counts = {}
    for aid,frame,name in states:
        origin = previous.get(aid)
        previous[aid] = name
        if origin not in ("MainPlatform","LowerPromenade") or name not in ("Stair06","Stair06UpLane"):
            continue
        if start <= frame < start+duration:
            direction = "up" if origin == "LowerPromenade" else "down"
            key = name+"/"+direction
            counts[key] = counts.get(key,0)+1
    if active:
        if (counts.get("Stair06/up") or counts.get("Stair06UpLane/down")
                or min(counts.get("Stair06/down",0),counts.get("Stair06UpLane/up",0))<=0):
            raise ValueError("Directional lane entries differ from registered operation: "+str(counts))
    return counts


def run_cell(root, out, preset, group, folder, history, order, state, action):
    cfg = read(root/preset["base"])
    site = read(root/preset["sites"])["sites"]["bund_waterfront"]
    share,dwell,multiplier = state
    lanes = group.endswith("lanes")
    cfg.update(history_seed=history,simulation_threads=16,end_s=site["end_s"],
               control_at_s=cfg["issue_s"],control_s=preset["control_s"],south_od=site["south_od"],
               activity_portals=site["activity_portals"],local_exits=site["north_exits"],
               arrival_probability=preset["load"],future_arrival_probability=preset["load"]*multiplier,
               shifted_lower_fractions=[share,1-share])
    cfg["view_durations_s"]["long"] = [18,dwell]
    if group.startswith("access"):
        cfg["origins"]["lower"] = preset["new_lower_origin"]
    tag = "active" if action in ("split","lanes") else "usual"
    cfg["model"] = str(out/"models"/(("lanes_" if lanes else "")+tag+".mm"))
    if lanes:
        cfg["layout"] = str(out/"models/lane_audit_layout.json")
    native_control = {"split":"up_only","lanes":"two_way"}.get(action, action)
    record = measure_branch(root,cfg,site,folder,order,native_control)
    if lanes:
        record["lane_entries"] = lane_crossings(folder,cfg["issue_s"],cfg["control_s"],action=="lanes")
    else:
        from .bund_controls import verify_neighbour
        record["six_entries"] = verify_neighbour(folder,cfg,action=="split")
    freeze(folder/"measurement.json",record)
    return record


def measure_branch(root,cfg,site,folder,order,native_control):
    from types import SimpleNamespace
    runner = BundRunner(SimpleNamespace(native_config=cfg,workspace=root))
    runner.worker = root/"src/crowd_control_agent/experiments/bund_event_worker.py"
    with exclusive(folder), queued_worker(cfg["simulation_threads"]):
        result = runner.run(Branch("shifted_long",native_control,order),
                            ExtendedInitialState((),(),ObservationBundle(())),folder,None)
    audit = read(folder/"audit_receipt.json")
    peaks = audit["entrance_queue_peaks"]
    terminal = audit["snapshots"][str(cfg["end_s"])]["blocked"]
    record = dict(database=result.database_sha256,demand=result.demand_sha256,order=order,
                  births=audit["births"],public=audit["history_sha256"],physical_history=audit["history_sha256"],
                  exits=result.completed_at_check,entrance_peaks=peaks,local_streaks=audit["longest"],
                  spatial_pass=max(peaks.values(),default=0)<=site["queue_limit_per_entrance"]
                               and audit["longest"].get("upper",0)<cfg["sustained_s"],
                  cost_by_terminal_weight={str(w):result.blocked_person_s+w*terminal for w in site["terminal_blocked_weight_s"]})
    return record


def screen(root,out,preset,group,directory,history,order,candidates):
    active = list(candidates)
    pairs = {}
    prefix = None
    for i,state in enumerate(preset["worlds"]):
        folder = directory/f"w{i:02}"
        base = run_cell(root,out,preset,group,folder/"two_way",history,order,state,"two_way")
        if prefix is not None and base["physical_history"]!=prefix:
            raise ValueError("Worlds differ before the decision")
        prefix = base["physical_history"]
        for action in active.copy():
            trial = run_cell(root,out,preset,group,folder/action,history,order,state,action)
            pair = paired_result(trial,base)
            pairs.setdefault(action,[]).append(dict(world=i,**pair))
            if not pair["passes"]:
                active.remove(action)
            write(directory/"progress.json",pairs)
        if not active:
            break
    summary = dict(pairs=pairs,common=active,registered=len(preset["worlds"]))
    freeze(directory/"summary.json",summary)
    return summary


def command(args,preset):
    root = args.workspace.resolve()
    out = (args.out or root/"artifacts/unified").resolve()/preset["id"]
    if (args.stage not in ("plan","run","evaluate","report","score") or args.workers not in (None,1,2)
            or any((args.config,args.assessment,args.initializer,args.policy,args.bank_dir))):
        raise ValueError("Use the registered lane/access protocol")
    if args.stage=="report":
        return {p.relative_to(out).as_posix():read(p)["common"] for p in out.glob("*/*/*/summary.json")}
    with exclusive(out/"registration"):
        prepare(root,out,preset)
        record_implementation(root,out,args.stage)
    if args.stage=="plan":
        return read(out/"design.json")
    if args.stage=="score":
        from crowd_control_agent.evaluation.bund_lane_access import release
        if read(args.reference)!=preset["independent"]:
            raise ValueError("Independent schedule differs")
        return release(out,preset)
    jobs = []
    for group,actions in preset.get("groups",GROUPS).items():
        if args.stage=="run":
            jobs.append((group,out/"development"/group/"h11r0",*preset["development"],actions))
        else:
            if read(args.reference)!=preset["independent"]:
                raise ValueError("Independent seeds differ")
            active = read(out/"development"/group/"h11r0/summary.json")["common"]
            if active:
                for i,(history,first) in enumerate(preset["independent"],1):
                    for rep in range(preset["orders"]):
                        jobs.append((group,out/"independent"/group/f"h{i:02}r{rep}",history,first+rep,active))
    with exclusive(out/args.stage), ThreadPoolExecutor(max_workers=args.workers or 2) as pool:
        futures = [pool.submit(screen,root,out,preset,*job) for job in jobs]
        return {str(job[1]):f.result()["common"] for job,f in zip(jobs,futures)}
