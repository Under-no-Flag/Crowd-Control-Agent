"""Physical counterexample search on the released Paper B histories."""
from collections import defaultdict
from contextlib import closing
import csv
import json
from pathlib import Path
import random
import sqlite3
from zipfile import ZipFile

import numpy as np

from ..analysis.decision_exposure import FRAME, frame_states
from ..experiments.scenario_cell import arrivals, hidden_groups
from ..observations.scenario_flows import counts as directional_flow
from ..orchestration.native_capacity import queued_worker, THREADS
from ..provenance import digest, exclusive, freeze, read, sha
from ..simulation.massmotion import run_native_job
from .capacity_strata import station_capacity


def station_roster(packet, world, history, order, cfg):
    before = random.Random(history["history_seed"])
    position = random.Random(order)
    births = defaultdict(list)
    sides = ("West","East")
    cut = packet["issue_s"]
    for t in range(cut):
        for _ in range(history["prefix_load"]):
            side = before.randrange(2)
            births[t].append([sides[side]+"TicketHall",(-1,1)[side]*before.uniform(45.2,48),
                              5,before.uniform(-4.5,4.5),side])
    doors = [x+d for x in cfg["car_centres_x_m"] for d in cfg["door_offsets_x_m"]]
    by_destination = hidden_groups("station",world)["platform_by_destination"]
    allocation = [0]*by_destination["west"]+[1]*by_destination["east"]
    position.shuffle(allocation)
    # The unobserved stock enters through the platform doors after the last delivered observation.
    # The second at the decision time starts after frame cut-1.
    todo = [(cut-1,side) for side in allocation]
    for t,n in arrivals("station",packet,world,order):
        todo.extend((t,int(position.random()>=world["west_fraction"])) for _ in range(n))
    for i,(t,side) in enumerate(todo):
        north = i%2 == 0
        x = doors[(i//2)%len(doors)]+position.uniform(-.54,.54)
        z = (1 if north else -1)*position.uniform(13.25,14.22)
        births[t].append([("North" if north else "South")+"Platform",x,0,z,side])
    return {str(t):rows for t,rows in births.items()}


def station_result(root, folder, packet, world):
    cut, end = packet["issue_s"], packet["evaluation_end_s"]
    limits = read(root/"config/experiments/protocols/trc_development_strata.json")["station"]
    caps = station_capacity(folder,{**limits,"evaluation_seconds":[cut,end]})
    obs = packet["observations"]
    with (folder/"frames.csv").open(newline="") as stream:
        rows = {int(r["second"]):r for r in csv.DictReader(stream)}
    if any(int(rows[t][side])!=n for t,_,side,n in obs["clean"]) or directional_flow(
            folder,"station",{t for t,*_ in obs["clean"]},2,2)!=obs["directional_flow"]:
        raise ValueError("Native continuation disagrees with the released camera prefix")
    floor_names = {"WestTicketHall":1,"EastTicketHall":2,"DistributionConcourse":3,"NorthPlatform":4,"SouthPlatform":4}
    with closing(sqlite3.connect((folder/"station.mmdb").as_uri()+"?mode=ro",uri=True)) as db:
        if dict(db.execute("SELECT * FROM MMProperties"))["MMVersion"]!="11.0.12.0":
            raise ValueError("Unverified native archive format")
        floors = frame_states(db,"CurrentFloorStatesRTree","CurrentFloor",floor_names)
        goals = frame_states(db,"TargetActorStatesRTree","TargetActorID",{"WestStair":1,"EastStair":1})
        count = int(db.execute("SELECT max(AgentID) FROM AgentLifetimes").fetchone()[0])+1
        surface,target = np.zeros(count,int),np.zeros(count,int)
        total = peak = 0
        for k,blob in db.execute("SELECT FrameNumber,FrameBlob FROM Frames ORDER BY FrameNumber"):
            for key,value in floors.get(k,[]): surface[key] = value
            for key,value in goals.get(k,[]): target[key] = value
            if k<cut-1:
                continue
            people = np.frombuffer(blob or b"",dtype=FRAME)
            ids = people["id"]
            at = surface[ids]
            if k==cut-1 and np.sum(at==4)!=world["platform_stock_people"]:
                raise ValueError("Registered stock differs from the physical platform count at issue")
            peak = max(peak,int(np.sum(at==4)))
            x = np.abs(people["x"])
            hall = ((at==1)|(at==2)) & (x>=50) & (x<56)
            approach = (at==3)&(target[ids]==1)&(x>=25)&(x<=32)
            q = int(np.sum((hall|approach)&(people["speed"]<=.35)))
            if k+1>cut:
                total += q
        if k+1!=end:
            raise ValueError("Incomplete service window")
        gate_states = {}
        for side in ("West","East"):
            for table in ("Ball","Box"):
                gate_states[side+table]=list(db.execute(f"SELECT FirstFrame,LastFrame,GateState FROM {table}GateStatesRTree JOIN ObjectDB USING(ObjectID) WHERE ObjectName=? ORDER BY FirstFrame",(side+"ReserveLane",)))
    return dict(capacity=caps,platform_total_upper=peak,platform_limit=140,queue_cost=total+60*q,
                completed=int(rows[end]["completed"]),gate_states=gate_states,
                physical_failure=not caps["passes"],all_redlines_clear=caps["passes"] and peak<=140)


def command(args,spec):
    if args.stage not in ("run","plan") or any((args.policy,args.assessment,args.initializer,args.bank_dir,args.reference)) or args.workers not in (None,1):
        raise ValueError("Use plan or run with one worker")
    root = args.workspace.resolve()
    store = (args.out or root/"artifacts/unified").resolve()/spec["id"]
    selection = read(args.config) if args.config else spec["screen"]
    if set(selection)!={"task","indices","actions","orders","forecast_scale"}:
        raise ValueError("Unknown screen fields")
    task = selection["task"]
    public,private = [],[]
    for suffix,collection in (("公开场景.zip",public),("评估端参考.zip",private)):
        path=root/(spec["archive_prefix"]+suffix)
        expected=read(root/(spec["archive_prefix"]+"登记.json"))
        if sha(path)!=expected["public_sha256" if collection is public else "reference_sha256"]:
            raise ValueError("Changed registered history pack")
        with ZipFile(path) as archive:
            collection.append(json.loads(archive.read(task+".json")))
    packet,history = public[0],private[0]
    if packet["site"]!="station" or digest(packet)!=history["public_sha256"]:
        raise ValueError("Expected an authentic station packet")
    scale = selection["forecast_scale"]
    if not 0<scale<=2:
        raise ValueError("Expected a positive forecast multiplier at most two")
    if scale!=1:
        packet={**packet,"forecast":{**packet["forecast"],"count":round(scale*packet["forecast"]["count"])}}
    actions={a["id"]:a for a in packet["actions"]}
    if any(a not in actions or actions[a]["type"] not in ("usual","dispatch","open_reserve") for a in selection["actions"]):
        raise ValueError("Unsupported native station action")
    if not all(type(i) is int and 0<=i<len(packet["candidates"]) for i in selection["indices"]):
        raise ValueError("Candidate outside registered pool")
    if not all(type(i) is int and spec["development_seed_range"][0]<=i<=spec["development_seed_range"][1] for i in selection["orders"]):
        raise ValueError("Screen requires a development order")
    worker = root/"src/crowd_control_agent/simulation/station_qualification_native.py"
    model = root/"models/anonymous_station/station.mm"
    cfg = read(root/"config/paper_b_station_receivers.json")
    identity = dict(worker=sha(worker),model=sha(model),configuration=digest(cfg),history=history["public_sha256"],
                    implementation=sha(Path(__file__)),selection=selection)
    result={}
    if args.stage=="plan":
        return dict(native_branches=len(selection["actions"])*len(selection["indices"])*len(selection["orders"]),**identity)
    with exclusive(store/"runs"/digest(selection)),queued_worker(THREADS):
        for i in selection["indices"]:
            world = packet["candidates"][i]
            for order in selection["orders"]:
                roster=station_roster(packet,world,history,order,cfg)
                for a in selection["actions"]:
                    case = dict(task=task,index=i,scale=scale,order=order,action=a)
                    folder=store/task/f"forecast_{scale:g}"/f"w{i:02}"/str(order)/a
                    freeze(folder/"identity.json",{k:v for k,v in identity.items() if k!="selection"})
                    job=dict(mode="run",model=str(model),folder=str(folder),config={"simulation_threads":THREADS},
                             issue_s=packet["issue_s"],end_s=packet["evaluation_end_s"],history_seed=history["history_seed"],
                             births=roster,action=actions[a],case=case)
                    r=run_native_job(folder,job,["station.mmdb","frames.csv"],worker,"STATION_JOB")
                    score=station_result(root,folder,packet,world)
                    record=dict(**case,**score,switches=r["actual_switches"],roster_sha256=digest(roster),
                                database_sha256=read(folder/"run_files.json")["station.mmdb"])
                    # Tuples from SQLite have the same JSON representation as lists.
                    freeze(folder/"measurement.json",json.loads(json.dumps(record)))
                    result[f"{i}/{order}/{a}"]=record
    return dict(count=len(result),output=str(store),physical_failures=sum(r["physical_failure"] for r in result.values()))
