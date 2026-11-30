"""Score physical bridge crossings, local crowding and upstream loads from native archives."""
import csv
from collections import Counter, defaultdict
from itertools import accumulate
from math import ceil
import sqlite3

from paper_b_scenic_gorge import FLOORS, LINKS, meter_state
from run_paper_b_scenic_gorge import branch, cells, read, sha, write


from crowd_control_agent.analysis.series import longest, records


def spatial_metrics(rows,cfg):
    counts = [[r["cell"+str(i)] for r in rows] for i in range(5)]
    peak = [max(v) for v in zip(*counts)]
    result = {"bridge_peak_people_10m2":max(peak)}
    for level in cfg["evaluation"]["density_levels_people_m2"]:
        result[f"bridge_seconds_ge_{level:g}"] = sum(v>=level*10 for v in peak)
    primary = cfg["evaluation"]["primary_density_people_m2"]*10
    result["longest_same_cell_ge_primary_s"] = max(longest(v>=primary for v in cell) for cell in counts)
    result["sustained_primary"] = result["longest_same_cell_ge_primary_s"]>=cfg["evaluation"]["continuous_s"]
    for name in ("west_mouth","east_mouth","plaza_gate"):
        result[name+"_peak_people_20m2"] = max(r[name] for r in rows)
        result[name+"_person_s"] = sum(r[name] for r in rows)
    return result


def verify_control(live,cfg,control,native):
    observed = {r["second"]:r for r in live}
    rule = cfg["meter"]
    closed = False
    switches = []
    for r in live:
        t = r["second"]-1
        seen = t-rule["report_lag_s"]
        start = cfg.get("control_at_s",cfg["cutoff_s"])
        if control in ("meter","loop_meter") and t>=start and (t-start)%rule["sample_period_s"]==0 and seen in observed:
            camera = observed[seen]
            bridge = max(camera[f"cell{i}"] for i in range(5))
            west,east = camera["west_mouth"],camera["east_mouth"]
            new_state = meter_state(closed,bridge,west,east,rule)
            if new_state!=closed:
                switches.append(dict(at=t,observed_at=seen,closed=new_state,bridge=bridge,west=west,east=east))
                closed = new_state
        if closed!=bool(r["closed_in"]):
            raise ValueError("Camera counters do not reproduce the applied gate command")
    if switches!=native["switches"]:
        raise ValueError("Gate event times differ from public information")


def physical(db,live,cfg,control,population,roster):
    fps = cfg["fps"]
    size = cfg["duration_s"]*fps
    cut = cfg["cutoff_s"]*fps
    changes = {n:[0]*(size+1) for n in (*FLOORS,*LINKS)}
    directions = {n:[0]*(size+1) for n in ("in","out")}
    paths = defaultdict(list)
    sql = """select F.AgentID,O.ObjectName,F.FirstFrame,F.LastFrame from CurrentFloorStatesRTree F
             join ObjectDB O on O.ObjectID=F.CurrentFloor order by F.AgentID,F.FirstFrame"""
    for agent,name,start,stop in db.execute(sql):
        start,stop = int(start),min(int(stop)+1,size)
        if stop<=start:
            raise ValueError("Invalid native floor interval")
        stock = changes[name]
        stock[start] += 1
        stock[stop] -= 1
        paths[int(agent)].append((name,start,stop))
    stocks = {name:list(accumulate(delta))[:size] for name,delta in changes.items()}
    if len(paths)!=len(roster) or set(paths)!=set(roster) or list(map(sum,zip(*stocks.values())))!=population:
        raise ValueError("Native region occupancies or visitor identities do not conserve population")
    route = Counter()
    closed_entries = Counter()
    for person,seq in paths.items():
        if seq[0][0]!=("FallsDeck" if roster[person] else "EntryPlaza"):
            raise ValueError("Database birth region differs from the input")
        for i,(name,start,stop) in enumerate(seq[1:],1):
            a = seq[i-1][0]
            if name=="TimberBridge":
                b = seq[i+1][0] if i+1<len(seq) else None
                direction = {"WestLanding":"in","FallsDeck":"out"}.get(a)
                if direction is None or b not in ("FallsDeck","WestLanding",None) or (b is None and stop!=size):
                    raise ValueError("Unexpected bridge path")
                if b==a:
                    route["turnback_"+direction] += 1
                elif b is None:
                    route["still_on_bridge"] += 1
                else:
                    route[direction] += 1
                if direction=="out" and start >= cfg.get("control_at_s",0)*fps+int("control_at_s" in cfg):
                    route["restricted_out"] += 1
                directions[direction][start] += 1
                directions[direction][stop] -= 1
            if a=="EntryPlaza" and name=="EntryGate" and live[start//fps]["closed_in"]:
                closure_second = start//fps
                at_switch = start%fps==0 and (closure_second==0 or not live[closure_second-1]["closed_in"])
                closed_entries["transition" if at_switch else "later"] += 1
        names = [item[0] for item in seq]
        route["ridge"] += sum(names[i:i+5]==["FallsDeck","RidgeUp","RidgeTrail","RidgeDown","EntryPlaza"]
                              for i in range(len(names)-4))
    if control in ("loop","loop_meter") and route["restricted_out"]:
        raise ValueError("Recorded reverse crossing on the one-way bridge")
    regional = {}
    for name,stock in stocks.items():
        regional[name+"_peak"] = max(stock[cut:])
        regional[name+"_person_s"] = sum(stock[cut:])/fps
    inward,outward = (list(accumulate(directions[k]))[:size] for k in ("in","out"))
    return {**regional,"inward_bridge_crossings":route["in"],"return_bridge_crossings":route["out"],
            "complete_ridge_returns":route["ridge"],"turnbacks_to_west":route["turnback_in"],
            "turnbacks_to_deck":route["turnback_out"],"unfinished_bridge_entries":route["still_on_bridge"],
            "mixed_bridge_s":sum(a>0 and b>0 for a,b in zip(inward[cut:],outward[cut:]))/fps,
            "gate_entries_on_closing_frame":closed_entries["transition"],"gate_entries_later_while_closed":closed_entries["later"]}


def one(folder,cfg,control):
    native = read(folder/"run_receipt.json")
    archived = read(folder/"audit_receipt.json")
    if not native["success"] or not archived["success"] or archived["different"] or archived["frames"]!=cfg["duration_s"]:
        raise ValueError(f"Missing successful independent replay at {folder}")
    for op in ("run","audit"):
        for name,digest in read(folder/(op+"_files.json")).items():
            if sha(folder/name)!=digest:
                raise ValueError(f"Changed native result {folder/name}")
    live = records(folder/"frames.csv")
    cameras = records(folder/"archive_counts.csv")
    pops = records(folder/"population.csv")
    with (folder/"visitors.csv").open(encoding="utf8",newline="") as f:
        roster = {int(r["id"]):r["initial"]=="True" for r in csv.DictReader(f)}
    fps,cut = cfg["fps"],cfg["cutoff_s"]
    total = cfg["initial_viewers"]+cfg["warm_arrivals"]+cfg["post_arrivals"]
    if (len(roster)!=total or native["created"]!=total or live[-1]["completed"]!=native["completed"]
            or [r["second"] for r in live]!=list(range(1,cfg["duration_s"]+1))
            or any(r["created"]!=r["completed"]+r["live"] for r in live)
            or [r["frame"] for r in cameras]!=[(i+1)*fps-1 for i in range(len(live))]):
        raise ValueError("Incomplete visitor accounting or time series")
    verify_control(live,cfg,control,native)
    file = folder/"gorge.mmdb"
    with sqlite3.connect(file.as_uri()+"?mode=ro",uri=True) as db:
        series = dict(db.execute("select FrameNumber,PopulationCount from Population"))
        population = [series.get(i,0) for i in range(fps*cfg["duration_s"])]
        if ([r["frame"] for r in pops]!=list(range(len(population))) or
                [r["created"]-r["completed_before"] for r in pops]!=population):
            raise ValueError("Database population disagrees with the live simulator")
        routes = physical(db,live,cfg,control,population,roster)
        sql = """select O.ObjectName,count(*) from AgentEndpoints E join ObjectDB O on O.GlobalID=E.EndActorID
                 join AgentInfo I on I.AgentID=E.AgentID where I.EndState=1 group by O.ObjectName"""
        exits = dict(db.execute(sql))
        if exits!=({"ValleyExit":native["completed"]} if native["completed"] else {}):
            raise ValueError("Successful exits occurred outside the visitor exit")
        lifetimes = sorted((b-a+1)/fps for a,b in db.execute("""select L.FirstFrame,L.LastFrame from
                       AgentLifetimes L join AgentInfo I on I.AgentID=L.AgentID where I.EndState=1"""))
    if native["completed"]==total and (routes["inward_bridge_crossings"]!=total-cfg["initial_viewers"] or
            routes["return_bridge_crossings"]+routes["complete_ridge_returns"]!=total):
        raise ValueError("Completed trips disagree with physical crossings")
    cleared = next((r["second"] for r in live if r["completed"]==total),None)
    return {**spatial_metrics(cameras[cut:],cfg),**routes,"gate_closed_s":sum(r["closed_in"] for r in live),
            "gate_closures":sum(s["closed"] for s in native["switches"]),"created":total,
            "completed_at_300s":live[299]["completed"],"completed_by_horizon":native["completed"],
            "all_exited_at_s":cleared,"visit_p90_s":lifetimes[ceil(.9*len(lifetimes))-1] if lifetimes else None,
            "camera_checks":archived["counter_checks"],"population_checks":len(pops),"public_sha256":native["public_sha256"],
            "demand_sha256":native["demand_sha256"],"db_sha256":sha(file)}


def score(root,cfg):
    rows = []
    histories,paired = defaultdict(set),defaultdict(set)
    for cell in cells(cfg):
        seed,arrival,dwell,control = cell
        metrics = one(branch(root,cell),cfg,control)
        histories[seed].add(metrics["public_sha256"])
        paired[cell[:3]].add(metrics["demand_sha256"])
        rows.append(dict(seed=seed,arrival=arrival,dwell=dwell,control=control,**metrics))
    if any(len(values)!=1 for values in [*histories.values(),*paired.values()]):
        raise ValueError("Paired rosters or public histories differ before policy activation")
    write(root/"scores.json",rows)
    with (root/"scores.csv").open("w",encoding="utf8",newline="") as stream:
        out = csv.DictWriter(stream,fieldnames=rows[0].keys())
        out.writeheader()
        out.writerows(rows)
    return rows
