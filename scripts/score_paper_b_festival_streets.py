"""Audit native shop visits, directions, gate states and transfers of waiting in both streets."""
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from itertools import accumulate
from math import ceil
import re
import shutil
import sqlite3
from zipfile import ZipFile, ZIP_DEFLATED

from paper_b_festival_streets import quay_doors, sensors
from run_paper_b_festival_streets import ROOT, folder, panel_cells, read, sha, write
from score_paper_b_scenic_gorge import longest, records


def gate_audit(db,key,control,cfg,length):
    names = ("NorthDoor","SouthDoor","CanalDoor") if key=="quays" else ("GardenRamp",)
    states = {}
    for i,n in enumerate(names):
        tables = []
        for table in ("BallGateStatesRTree","BoxGateStatesRTree"):
            value = [-1]*length
            sql = "select F.FirstFrame,F.LastFrame,F.GateState from "+table+" F join ObjectDB O on O.ObjectID=F.ObjectID where O.ObjectName=?"
            for first,last,code in db.execute(sql,(n,)):
                lo,hi = max(0,int(first)),min(length,int(last)+1)
                value[lo:hi] = [int(code)]*(hi-lo)
            tables.append(value)
        active = [v for v in tables if set(v)!={3}]
        if len(active)!=1 or not set(active[0])<={0,2}:
            raise ValueError(f"Unknown directional gate states for {n}")
        states[n] = [v==2 for v in active[0]]
        seconds = [quay_doors(cfg,control,t)[i] if key=="quays" else control=="court_walk" for t in range(cfg["duration_s"])]
        if states[n]!=[opened for opened in seconds for _ in range(cfg["fps"])]:
            raise ValueError("Physical access differs from the registered operation")
    return states


def camera_metrics(rows,areas,cfg):
    result = {}
    limit = cfg["service_reference_people_per_m2"]*20
    for group in dict.fromkeys(c.area for c in areas):
        cols = [[r[c.name] for r in rows] for c in areas if c.area==group]
        peaks = [max(v) for v in zip(*cols)]
        result[group+"_peak_people_20m2"] = max(peaks)
        result[group+"_seconds_ge_ref"] = sum(n>=limit for n in peaks)
        result[group+"_longest_same_cell_s"] = max(longest(n>=limit for n in c) for c in cols)
    result["sustained_core"] = result["core_longest_same_cell_s"]>=cfg["sustained_s"]
    return result


def expected_path(key,control,origin,names):
    if key=="quays":
        if origin=="SouthCourt" and control=="parallel":
            return names==[origin,"CanalDoor","CanalWalk","QuayLanding","MarketSquare"]
        door = "NorthDoor" if origin=="NorthCourt" else "SouthDoor"
        return names==[origin,door,"Forum","Arcade","MarketSquare"]
    if origin=="UpperSquare":
        if control=="court_walk":
            return names==[origin,"GardenRamp","GardenWalk","GardenEntry","LowerPlaza"]
        return names==[origin,"HighRamp","ShopStreet","StreetEntry","LowerPlaza"]
    if control=="usual":
        return names==[origin,"StreetEntry","ShopStreet","HighRamp","UpperSquare"]
    return (len(names)==9 and names[:3]==[origin,"StreetEntry","ShopStreet"] and names[3] in ("CourtWest","CourtEast")
            and names[4]=="FoodCourt" and names[5] in ("CourtWest","CourtEast") and names[6:]==["ShopStreet","HighRamp","UpperSquare"])


def shop_intervals(db,key,control,roster,fps):
    """A reached purchase portal followed by a new locomotion goal brackets the prescribed wait."""
    starts = defaultdict(list)
    for agent,t in db.execute("select AgentID,FirstFrame from TargetActorStatesRTree order by AgentID,FirstFrame"):
        starts[int(agent)].append(int(t))
    served = {}
    sql = """select F.AgentID,O.ObjectName,F.LastFrame from WaypointTimesRTree F join ObjectDB O
             on F.TargetActorID=O.ObjectID where O.ObjectName like 'Shop%' or O.ObjectName like 'CourtShop%'"""
    prefix = "CourtShop" if key=="terraces" and control!="usual" else "Shop"
    for agent,name,frame in db.execute(sql):
        if not re.fullmatch(r"(?:CourtShop|Shop)\d+",name):
            continue
        agent,t = int(agent),int(frame)
        row = roster[agent]
        if agent in served or name!=prefix+"%02d"%int(row["counter"]):
            raise ValueError("Visitor served twice or at a different assigned shop")
        later = starts[agent]
        end = later[bisect_left(later,t)]
        actual = end-t
        if actual-int(row["dwell"])*fps not in (0,1):
            raise ValueError(f"Native service length differs from the assigned duration for {agent}")
        served[agent] = t,end
    if set(served)!={a for a,r in roster.items() if int(r["dwell"])>0}:
        raise ValueError("Missing effective purchase or unexpected service for a through visitor")
    return served


def delta_add(series,start,end):
    series[start] += 1
    series[end] -= 1


def limits(values):
    return max(values),sum(values)


def native_metrics(db,key,control,cfg,roster,population):
    fps = cfg["fps"]
    length = len(population)
    cut = cfg["opening_s"]*fps
    scene = cfg["scenes"][key]
    first_origin,second_origin = scene["origins"]
    zones = {n:[0]*(length+1) for n in (*scene["floors"],*scene["links"])}
    mix = {n:[0]*(length+1) for n in scene["origins"]}
    service_in_street = [0]*(length+1)
    service_intervals = shop_intervals(db,key,control,roster,fps)
    gates = gate_audit(db,key,control,cfg,length)
    entries = Counter()
    paths = defaultdict(list)
    late = boundary = 0
    sql = """select F.AgentID,O.ObjectName,F.FirstFrame,F.LastFrame from CurrentFloorStatesRTree F
             join ObjectDB O on O.ObjectID=F.CurrentFloor order by F.AgentID,F.FirstFrame"""
    for agent,name,first,last in db.execute(sql):
        agent,start,stop = int(agent),int(first),min(length,int(last)+1)
        origin = roster[agent]["origin"]
        delta_add(zones[name],start,stop)
        path = paths[agent]
        if not path or path[-1]!=name:
            path.append(name)
            entries[name] += 1
            if name in gates and not gates[name][start]:
                if start and gates[name][start-1]:
                    boundary += 1
                else:
                    late += 1
        if name==("Forum" if key=="quays" else "ShopStreet"):
            delta_add(mix[origin],start,stop)
        if key=="terraces" and name=="ShopStreet" and agent in service_intervals:
            t,end = service_intervals[agent]
            lo,hi = max(start,t),min(stop,end)
            if hi>lo:
                delta_add(service_in_street,lo,hi)
    if set(paths)!=set(roster) or any(not expected_path(key,control,roster[a]["origin"],v) for a,v in paths.items()):
        raise ValueError("An actual route differs from the operated street network")
    stocks = {n:list(accumulate(v))[:length] for n,v in zones.items()}
    if list(map(sum,zip(*stocks.values())))!=population:
        raise ValueError("Sum across all street areas and connections differs from the database population")
    mixed = [list(accumulate(v))[cut:length] for v in mix.values()]
    shopping = list(accumulate(service_in_street))[cut:length]
    shop_overlap = sum(a>0 and b>0 for a,b in zip(shopping,mixed[1]))/fps
    if key=="terraces" and control!="usual" and any(shopping):
        raise ValueError("Court purchase interval spent on the main walking street")
    origin_stock = [x+y for x,y in zip(stocks[first_origin][cut:],stocks[second_origin][cut:])]
    local = "Forum" if key=="quays" else "ShopStreet"
    alternative = "CanalWalk" if key=="quays" else "FoodCourt"
    stats = {}
    for label,values in [("both_origins",origin_stock),("main_zone",stocks[local][cut:]),("alternative_zone",stocks[alternative][cut:])]:
        peak,person_frames = limits(values)
        stats[label+"_peak_people"] = peak
        stats[label+"_person_s"] = person_frames/fps
    lives = defaultdict(list)
    endpoints = {}
    sql = """select L.AgentID,L.FirstFrame,L.LastFrame,I.EndState,O.ObjectName from AgentLifetimes L join
             AgentInfo I using(AgentID) join AgentEndpoints E using(AgentID) left join ObjectDB O on O.GlobalID=E.EndActorID"""
    for agent,first,last,status,exit_name in db.execute(sql):
        origin = roster[int(agent)]["origin"]
        if status!=1 or exit_name!=scene["origins"][origin]["exit"] or int(first)!=int(roster[int(agent)]["at"])*fps:
            raise ValueError("Unexpected native birth, deletion or exit destination")
        lives[origin].append((int(last)-int(first)+1)/fps)
        endpoints[int(agent)] = (int(last)+1)/fps
    if set(endpoints)!=set(roster):
        raise ValueError("Missing native lifetimes")
    for label,origin in [("first",first_origin),("second",second_origin)]:
        times = sorted(lives[origin])
        stats[label+"_origin"] = origin
        stats[label+"_trip_p90_s"] = times[ceil(.9*len(times))-1]
    return dict(**stats,complete_routes=len(paths),verified_purchases=len(service_intervals),
                actual_canal_passages=entries["CanalWalk"],actual_food_court_visits=entries["FoodCourt"],
                actual_garden_passages=entries["GardenWalk"],two_origins_in_main_s=sum(a>0 and b>0 for a,b in zip(*mixed))/fps,
                shop_and_through_in_street_s=shop_overlap,confirmed_shopping_in_street_person_s=sum(shopping)/fps,
                entries_on_closing_frame=boundary,new_entries_later_while_closed=late,
                gate_state_checks=length*len(gates))


def score_branch(root,cfg,cell):
    key,seed,arrival,control = cell
    directory = folder(root,cell)
    for op in ("run","audit"):
        manifest = read(directory/(op+"_files.json"))
        if not all(sha(directory/k)==v for k,v in manifest.items()):
            raise ValueError("Modified native results")
    native = read(directory/"run_receipt.json")
    audit = read(directory/"audit_receipt.json")
    cams = records(directory/"archive_counts.csv")
    live = records(directory/"frames.csv")
    pop = records(directory/"population.csv")
    with (directory/"visitors.csv").open(encoding="utf8",newline="") as stream:
        roster = {int(v["id"]):v for v in csv.DictReader(stream)}
    total = 2*(cfg["warm_per_origin"]+cfg["post_per_origin"])
    fps = cfg["fps"]
    ticks = cfg["duration_s"]*fps
    areas = sensors(key)
    if (not native["success"] or not audit["success"] or audit["different"] or audit["counter_checks"]!=len(areas)*cfg["duration_s"]
            or native["completed"]!=native["created"] or len(roster)!=native["created"] or len(roster)!=total
            or [r["second"] for r in live]!=list(range(1,cfg["duration_s"]+1))
            or [r["frame"] for r in cams]!=[(i+1)*fps-1 for i in range(len(live))]
            or any(r["live"]+r["completed"]!=r["created"] for r in live)
            or any(any(v[c.name]!=w[c.name] for c in areas) for v,w in zip(cams,live))):
        raise ValueError("Incomplete native demand, clock or area observations")
    file = directory/(key+".mmdb")
    with sqlite3.connect(file.as_uri()+"?mode=ro",uri=True) as db:
        by_frame = dict(db.execute("select FrameNumber,PopulationCount from Population"))
        population = [by_frame.get(f,0) for f in range(ticks)]
        if [r["frame"] for r in pop]!=list(range(ticks)) or population!=[r["created"]-r["completed_before"] for r in pop]:
            raise ValueError("Native frame population differs from completed arrivals minus exits")
        physical = native_metrics(db,key,control,cfg,roster,population)
    with (directory/"shop_checks.csv").open() as stream:
        near = list(csv.DictReader(stream))
    return dict(scene=key,seed=seed,arrival=arrival,control=control,
                **camera_metrics(cams[cfg["opening_s"]:],areas,cfg),**physical,
                total_visitors=total,successful_exits=native["completed"],
                completed_at_service_check=live[cfg["exit_check_s"]-1]["completed"],
                all_exited_at_s=next(v["second"] for v in live if v["completed"]==total),
                shoppers_observed_near_counter=sum(int(r["longest_near_shop_s"])>0 for r in near),
                stationary_shopping_and_through_1hz_s=audit["street_mixed_shopping_seconds"],
                camera_checks=audit["counter_checks"],population_checks=ticks,
                public_sha256=native["public_sha256"],demand_sha256=native["demand_sha256"],database_sha256=sha(file))


def score(root,cfg):
    programme = read(root/"registration.json").get("programme")
    rows = [score_branch(root,cfg,cell) for cell in panel_cells(cfg,programme)]
    histories,rosters = defaultdict(set),defaultdict(set)
    for r in rows:
        histories[r["scene"],r["seed"]].add(r["public_sha256"])
        rosters[r["scene"],r["seed"],r["arrival"]].add(r["demand_sha256"])
    if any(len(v)!=1 for v in [*histories.values(),*rosters.values()]):
        raise ValueError("Decision histories or paired demand rosters differ")
    write(root/"scores.json",rows)
    columns = list(dict.fromkeys(k for r in rows for k in r))
    with (root/"scores.csv").open("w",encoding="utf8",newline="") as f:
        w = csv.DictWriter(f,fieldnames=columns)
        w.writeheader()
        w.writerows(rows)
    return rows


def export(root,cfg):
    from PIL import Image
    from export_paper_b_station_results import add_playback
    assets = ROOT/"doc/record/assets"
    delivery = ROOT/"artifacts/festival_streets_delivery"
    for d in (assets,delivery):
        d.mkdir(parents=True,exist_ok=True)
    scores = score(root,cfg)
    programme = read(root/"registration.json").get("programme")
    if len(scores)!=len(list(panel_cells(cfg,programme))):
        raise ValueError("Incomplete delivery panel")
    panel_name = programme["id"] if programme else "festival_streets"
    shutil.copyfile(root/"scores.csv",assets/("2026-11-25_"+panel_name+"_results.csv"))
    shot = cfg["screens"]
    for key,s in cfg["scenes"].items():
        if programme and key!=programme["scene"]:
            continue
        label = programme["id"] if programme else key
        name = delivery/("2026-11-25_"+label+"_playbacks.zip")
        tmp = name.with_suffix(".part")
        with ZipFile(tmp,"w",ZIP_DEFLATED) as archive:
            for control in s["controls"]:
                cell = key,shot["seed"],shot["arrival"],control
                d = folder(root,cell)
                seal = read(d/"capture_files.json")
                if any(sha(d/k)!=v for k,v in seal.items()):
                    raise ValueError("Capture files differ from receipt")
                receipt = read(d/"capture_receipt.json")
                with sqlite3.connect((d/(key+".mmdb")).as_uri()+"?mode=ro",uri=True) as db:
                    count = db.execute("select PopulationCount from Population where FrameNumber=?",(receipt["frame"],)).fetchone()[0]
                if not receipt["success"] or receipt["frame"]!=shot["second"]*cfg["fps"] or receipt["population"]!=count:
                    raise ValueError("Wrong frame in the export")
                for camera in (["overview","detail"] if control=="usual" else ["detail"]):
                    picture = d/(camera+".png")
                    with Image.open(picture) as im:
                        if im.size!=(1920,1080):
                            raise ValueError("Native still is incomplete")
                        im.verify()
                    suffix = camera if camera=="overview" else control
                    shutil.copyfile(picture,assets/("2026-11-25_"+label+"_"+suffix+".png"))
                add_playback(archive,d,key,"StreetRun","StreetPlayback",control+"/")
        with ZipFile(tmp) as archive:
            if archive.testzip():
                raise ValueError("Invalid native archive package")
        tmp.replace(name)
