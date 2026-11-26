"""Audit a completed native station archive against the bidirectional model topology."""
import csv
from collections import Counter, defaultdict
from contextlib import closing
import hashlib
import json
import sqlite3

from crowd_control_agent.experiments.benchmark_sites import observations, worlds
from crowd_control_agent.provenance import digest, freeze, read, sha


def station_edges():
    edges = set()
    for side in ("West","East"):
        for platform in ("North","South"):
            line = [platform+"Platform",platform+side+"Passage","DistributionConcourse"]
            edges.update(frozenset(pair) for pair in zip(line,line[1:]))
        for lane in ("Main","Reserve"):
            line = ["DistributionConcourse",side+"Stair",side+"TicketHall",side+lane+"Lane",side+"ExitVestibule"]
            edges.update(frozenset(pair) for pair in zip(line,line[1:]))
    return edges


def verify_detour(folder,spec,template,h,w,a):
    """All demand, route and gate checks operate on the unmodified archive."""
    job = read(folder/"run_job.json")
    cfg = job["config"]
    for mode in ("run","sensors"):
        for f,v in read(folder/(mode+"_files.json")).items():
            if sha(folder/f)!=v:
                raise ValueError(f"Archive changed at {folder/f}")
    if read(folder/"sensors_receipt.json")["different"]:
        raise ValueError("Published observations differ from the native archive")
    site = spec["sites"]["station"]
    world = worlds(site)[w]
    cut,end = cfg["cutoff_s"],cfg["measurement_end_s"]
    seed = site["first_history_seed"]+h-1
    order = site["first_order"]+h-1
    if (cfg["history_seed"]!=seed or job["seed"]!=order or job["action"]!=a
        or (cfg["platform_stock"],cfg["pulse_duration_s"],round(job["west_probability"]*100)) !=
           (world["platform_stock"],world["pulse_duration_s"],world["west_percent"])):
        raise ValueError("Mismatched station detour inputs")
    run = read(folder/"run_native.json")
    decision = run["decision"]
    with (folder/"frames.csv").open(newline="") as stream:
        rows = [{k:int(v) for k,v in r.items()} for r in csv.DictReader(stream)]
    expected = (cfg["cutoff_s"]*cfg["precut_hall_arrivals_per_s"]+world["platform_stock"]
                +len(cfg["pulse_starts_after_cut_s"])*world["pulse_duration_s"]*cfg["alighters_per_second"])
    if len(rows)!=cfg["duration_s"] or rows[-1]["created"]!=expected:
        raise ValueError("Incomplete station detour run")
    routes = defaultdict(list)
    last_seen = {}
    population = Counter()
    stock = 0
    lanes = Counter()
    with closing(sqlite3.connect((folder/"station.mmdb").as_uri()+"?mode=ro",uri=True)) as db:
        recorded = dict(db.execute("select FrameNumber,PopulationCount from Population"))
        for name,agent,first,last in db.execute("""
            select o.ObjectName,f.AgentID,f.FirstFrame,f.LastFrame from CurrentFloorStatesRTree f
            join ObjectDB o on o.ObjectID=f.CurrentFloor order by f.AgentID,f.FirstFrame
        """):
            first,last = int(first),int(last)
            population[first] += 1
            population[last+1] -= 1
            if first<=cut-1<=last and name in ("NorthPlatform","SouthPlatform"):
                stock += 1
            path = routes[int(agent)]
            last_seen[int(agent)] = last
            if path and path[-1]==name:
                continue
            path.append(name)
            if name.endswith("Lane"):
                lanes[name] += 1
                if name.endswith("ReserveLane") and (not decision or first < decision["opens_at"]
                                                     or not name.lower().startswith(decision["side"])):
                    raise ValueError("Closed reserve lane traversed")
    balance = 0
    for frame,r in enumerate(rows):
        balance += population[frame]
        if (r["second"]!=frame+1 or r["active"]+r["completed"]!=r["created"]
            or balance!=recorded.get(frame,0) or balance!=r["created"]-(rows[frame-1]["completed"] if frame else 0)):
            raise ValueError("Station detour population mismatch")
    if stock!=world["platform_stock"] or len(routes)!=expected:
        raise ValueError("Station roster mismatch")
    edges = station_edges()
    detours = Counter()
    unfinished = 0
    for agent,path in routes.items():
        side = path[-1].removesuffix("ExitVestibule")
        if not path[0].endswith(("Platform","TicketHall")) or any(
                frozenset(pair) not in edges for pair in zip(path,path[1:])):
            raise ValueError(f"Disconnected station route {path}")
        if side not in ("West","East"):
            if last_seen[agent] not in (len(rows)-1,len(rows)):
                raise ValueError("Agent disappeared before reaching the exit")
            unfinished += 1
        if path[0].endswith("Platform") and len(path)>7:
            detours["/".join(path)] += 1
    if unfinished>rows[-1]["active"]:
        raise ValueError("Unfinished journeys exceed the native final population")
    if sum(path[0].endswith("TicketHall") for path in routes.values())!=cut*cfg["precut_hall_arrivals_per_s"]:
        raise ValueError("Station origin counts disagree")
    case = dict(template,history_seed=seed,engine_seed=seed)
    packets = observations(folder/"frames.csv",case,site,spec)
    prefix = {k:v["at_issue"] for k,v in packets.items()}
    inspect = {k:v["at_inspection"] for k,v in packets.items()}
    window = rows[cut:end]
    history = [r for r in run["history"] if r["available_at"]<=cut]
    result = dict(cost=sum(r["west"]+r["east"] for r in window),exit=window[-1]["completed"],
        peak=[max(r[k] for r in window) for k in ("west","east","west_stair","east_stair")],
        arrived=expected,final=rows[-1]["completed"],demand=run["pulse_sha256"],database=sha(folder/"station.mmdb"),
        receipt_history=hashlib.sha256(json.dumps(history,sort_keys=True).encode()).hexdigest(),
        deployment=decision,crossings=dict(lanes),platform_at_issue=stock,site="station",history=h,
        history_seed=seed,order=order,world=w,parameters=world,control=a,public=digest(prefix),
        nonzero=sum(r[-1]>0 for r in prefix["0"]),inspection=digest(inspect))
    freeze(folder/"detour_audit.json",dict(database=result["database"],longer_routes=dict(detours),
           passengers=expected,source_sha256=sha(__file__)))
    freeze(folder/"observations.json",prefix)
    freeze(folder/"inspection.json",inspect)
    freeze(folder/"result.json",result)
    return result
