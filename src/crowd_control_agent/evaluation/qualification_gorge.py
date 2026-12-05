"""Score a finite gorge roster on the native camera, redline and service windows."""
from collections import Counter
from contextlib import closing
import csv
import json
import random
import sqlite3
from zipfile import ZipFile

from ..experiments.scenario_cell import arrivals
from ..observations.scenario_flows import counts as transects
from ..orchestration.native_capacity import THREADS,queued_worker
from ..provenance import digest,exclusive,freeze,read,sha
from ..simulation.massmotion import run_native_job


def people(prefix, packet, world, order, design=None):
    rng=random.Random(order)
    with (prefix/"visitors.csv").open(newline="") as f:
        warm=list(csv.DictReader(f))
    rows=[]
    for r in warm:
        initial=r["initial"]=="True"
        dwell=round(world["remaining_dwell_mean_s"]) if initial else int(r["dwell"])
        rows.append(dict(at=int(r["birth_at"]),state="viewing" if initial else "arriving",x=float(r["x"]),
                         z=float(r["z"]),photo=int(r["photo"]),dwell=dwell))
    if design:
        extra=design["extra_viewers"]
        for i in range(extra):
            # Unseen portion of the observation deck, away from cameras and the stair landing.
            rows.append(dict(at=packet["issue_s"]-1,state="viewing",x=23.2+(i%9)*1.16,
                             z=-3.0+(i//9)*1.13,photo=0,dwell=0))
        viewers=[r for r in rows if r["state"]=="viewing"]
        # Symmetric residuals preserve the registered mean without synchronized departures.
        stays=[round(world["remaining_dwell_mean_s"]+(j-(len(viewers)-1)/2)*2*design["release_spread_s"]/
                     max(1,len(viewers)-1)) for j in range(len(viewers))]
        rng.shuffle(stays)
        for r,d in zip(viewers,stays): r["dwell"]=d
    stock=world["return_stock_people"]
    # Left-censored walkers on the 75 x 4 m trail, outside all seven cameras.
    for i in range(stock):
        rows.append(dict(at=packet["issue_s"]-1,state="returning",x=-32+50*((i+.5)/stock),
                         z=24.4+3.2*rng.random(),photo=0,dwell=0))
    for t,n in arrivals("gorge",packet,world,order):
        for _ in range(n):
            rows.append(dict(at=t,state="arriving",x=rng.uniform(-51,-46),z=rng.uniform(-6,6),photo=rng.randrange(12),
                             dwell=round(world["new_dwell_mean_s"])))
    return rows


def score(folder,packet,world,action,receipt):
    with (folder/"frames.csv").open(newline="") as f:
        rows={int(r["second"]):{k:int(v) for k,v in r.items()} for r in csv.DictReader(f)}
    obs=packet["observations"]
    if any(rows[t][s]!=n for t,_,s,n in obs["clean"]) or transects(folder,"gorge",{r[0] for r in obs["clean"]},3,2)!=obs["directional_flow"]:
        raise ValueError("Changed gorge camera counts or transect flows")
    cut,end=packet["issue_s"],packet["evaluation_end_s"]
    if rows[cut]["ridge"]!=world["return_stock_people"]:
        raise ValueError("Return trail population differs from the selected candidate")
    limits={**{f"cell{i}":20 for i in range(5)},"west_mouth":40,"east_mouth":40,"foot":32}
    peaks=Counter()
    streaks=Counter()
    runs=Counter()
    peak_q=cost=0
    for t in range(cut,end+1):
        r=rows[t]
        for k,n in limits.items():
            runs[k]=runs[k]+1 if r[k]>n else 0
            streaks[k]=max(streaks[k],runs[k])
            peaks[k]=max(peaks[k],r[k])
        peak_q=max(peak_q,r["waiting"])
        if t>cut:
            cost+=r["waiting"]+sum(max(0,r[k]-n) for k,n in limits.items() if k not in ("west_mouth","east_mouth"))
    releases=Counter(t for t,_,_ in receipt["granted"])
    rate=action.get("rate_people_min")
    if rate and any(n>((t-cut+1)*rate)//60-((t-cut)*rate)//60 for t,n in releases.items()):
        raise ValueError("More people released than integer service opportunities")
    with closing(sqlite3.connect((folder/"gorge.mmdb").as_uri()+"?mode=ro",uri=True)) as db:
        if db.execute("select count(*) from Frames").fetchone()[0]!=900*5:
            raise ValueError("Incomplete native archive")
        # Record only physical transitions from the deck onto the return bridge.
        backward=db.execute("""SELECT count(*) FROM CurrentFloorStatesRTree s JOIN ObjectDB o ON s.CurrentFloor=o.ObjectID
            JOIN CurrentFloorStatesRTree n ON s.AgentID=n.AgentID AND s.LastFrame+1=n.FirstFrame
            JOIN ObjectDB z ON n.CurrentFloor=z.ObjectID WHERE o.ObjectName='FallsDeck' AND z.ObjectName='TimberBridge'
            AND n.FirstFrame>=?""",(cut*5,)).fetchone()[0]
        if "loop" in action["type"] and backward:
            raise ValueError("Physical reverse passage after directional closure")
    cost+=60*rows[end]["active"]
    return dict(cost=cost,peaks=dict(peaks),streaks=dict(streaks),queue_peak=peak_q,
                all_redlines_clear=peak_q<=95 and max(streaks.values())<10,uncleared_900=rows[900]["active"],
                completed_by_420=rows[end]["completed"],reverse_crossings=backward,release_count=sum(releases.values()),
                physical_ridge_stock=rows[cut]["ridge"],database_sha256=read(folder/"run_files.json")["gorge.mmdb"])


def command(args,spec):
    if args.stage not in ("run","plan") or not args.config or any((args.reference,args.policy,args.assessment,args.initializer,args.bank_dir)) or args.workers not in (None,1):
        raise ValueError("Expected a finite gorge screen")
    root=args.workspace.resolve()
    parent=(args.out or root/"artifacts/unified").resolve()
    s=read(args.config)
    keys={"task","indices","actions","orders","forecast_scale"}
    design=s.get("viewing_case")
    if set(s) not in (keys,keys|{"viewing_case"}) or not 0<s["forecast_scale"]<=2:
        raise ValueError("Invalid gorge selection")
    if design and (set(design)!={"extra_viewers","release_spread_s","residual_by_index","new_dwell_s"} or
                   not 0<=design["extra_viewers"]<=90 or not 90<=design["new_dwell_s"]<=300 or
                   any(not 25<=n<=180 or not 0<=design["release_spread_s"]<n for n in design["residual_by_index"].values())):
        raise ValueError("Invalid viewing cohort")
    archive=root/(spec["archive_prefix"]+"公开场景.zip")
    if sha(archive)!=read(root/(spec["archive_prefix"]+"登记.json"))["public_sha256"]:
        raise ValueError("Changed public bank")
    with ZipFile(archive) as z:
        packet=json.loads(z.read(s["task"]+".json"))
    if packet["site"]!="gorge": raise ValueError("Expected a gorge task")
    prefix=parent/"paper_b_scenarios_20261203_v1/gorge_earlier_arrivals"/packet["history_id"]
    native=read(prefix/"run_job.json")
    if sha(prefix/"visitors.csv")!=read(prefix/"run_files.json")["visitors.csv"]:
        raise ValueError("Changed warm visitor roster")
    cfg={**native["config"],"duration_s":900,"simulation_threads":THREADS}
    packet={**packet,"forecast":{**packet["forecast"],"count":round(s["forecast_scale"]*packet["forecast"]["count"])}}
    actions={a["id"]:a for a in packet["actions"]}
    if any(a not in actions for a in s["actions"]) or any(type(i)!=int or not 0<=i<96 for i in s["indices"]) or any(
            not 126040000<=v<=126041999 for v in s["orders"]): raise ValueError("Invalid candidate or order")
    if args.stage=="plan":
        return dict(branches=len(s["indices"])*len(s["actions"])*len(s["orders"]))
    model=root/"models/scenic_gorge/gorge.mm"
    worker=root/"src/crowd_control_agent/simulation/gorge_qualification_native.py"
    store=parent/spec["id"]/s["task"]
    output=[]
    with exclusive(store/"lock"),queued_worker(THREADS):
        for i in s["indices"]:
            w=packet["candidates"][i]
            if design:
                w={**w,"remaining_dwell_mean_s":design["residual_by_index"][str(i)],"new_dwell_mean_s":design["new_dwell_s"]}
            for seed in s["orders"]:
                roster=people(prefix,packet,w,seed,design)
                for aid in s["actions"]:
                    family=store/digest(design)[:12] if design else store
                    folder=family/f"forecast_{s['forecast_scale']:g}"/f"w{i:02}"/str(seed)/aid
                    job=dict(mode="run",folder=str(folder),model=str(model),scripts=str(root/"scripts"),config=cfg,
                             people=roster,order=seed,action=actions[aid])
                    freeze(folder/"basis.json",dict(worker=sha(worker),model=sha(model),roster_sha256=digest(roster),
                           history=read(prefix/"prefix.json")["receipt"]["database_sha256"],candidate=w,
                           **({"viewing_case":design} if design else {})))
                    raw=run_native_job(folder,job,["gorge.mmdb","frames.csv"],worker,"GORGE_JOB")
                    result=dict(task=s["task"],index=i,order=seed,action=aid,forecast=packet["forecast"]["count"],
                                roster_sha256=digest(roster),**score(folder,packet,w,actions[aid],raw))
                    freeze(folder/"measurement.json",result)
                    output.append(result)
    return output
