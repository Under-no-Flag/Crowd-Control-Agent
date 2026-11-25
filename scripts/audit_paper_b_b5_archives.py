"""Replay coordinates and independently reconstruct directed region crossings from native floor intervals."""
import csv
from collections import Counter, defaultdict
import os
from pathlib import Path
import sqlite3

from paper_b_b5_network import region_step
from run_paper_b_b5_network import CONSOLE, LEGACY, ROOT, key, load, locations, save, sha
from summarize_paper_b_bund_direction import command


def coordinates(cell, role, experiment=LEGACY):
    case=cell[0]; folder, branch=locations(cell, experiment); cfg=load(folder/"effective_config.json")
    receipt=load(experiment.output/"receipts"/role/(key(cell)+".json"))
    db=branch/("result.mmdb" if case=="hall" else "behavior.mmdb")
    if sha(db)!=receipt["database"]:
        raise ValueError("Changed archive")
    directory=experiment.output/"archive"/role/key(cell)
    reader=ROOT/"scripts/read_paper_b_b5_native_sdk.py"
    out=directory/"positions.json"
    panel=experiment.spec["bund"]
    end=cfg["cutoff_s"]+(cfg["evaluation_s"] if case=="hall" else panel["horizon_s"])
    job=dict(case=case,folder=str(branch),database=str(db),config=str(folder/"effective_config.json"),output=str(out),
             end=end,cell_m=panel["cell_m"],sample_step_s=panel["sample_step_s"],sha256=receipt["database"],reader=sha(reader))
    if case=="bund":
        intervals=directory/"floor_intervals.json"
        with sqlite3.connect(db.as_uri()+"?mode=ro",uri=True) as conn:
            changes=[[int(x) for x in r] for r in conn.execute("select FirstFrame,AgentID,CurrentFloor from CurrentFloorStatesRTree order by FirstFrame,AgentID")]
        save(intervals,changes)
        job.update(floor_intervals=str(intervals),floor_sha256=sha(intervals))
    task=directory/"replay_task.json"
    save(task,job)
    if not out.is_file():
        command([CONSOLE,"--project",CONSOLE.parent/"Examples/Journey_Simple.mm","--scriptfile",reader],directory/"replay.log",
                dict(os.environ,B5_ARCHIVE_TASK=str(task)))
        if not out.is_file():
            raise RuntimeError("Native SDK did not export coordinates; see " + str(directory/"replay.log"))
    points=load(out)
    if points["database"]!=receipt["database"] or not points["tail_checks"]:
        raise ValueError("Missing archive coordinates")
    return points


def bund_floor_regions(cfg, layout):
    mapping = {"LowerPromenade": "lower", "MainPlatform": "upper"}
    for ch in cfg["channels"]:
        row = layout["events"]["channel_"+str(ch)]
        for name in row["connections"]+[layout["portals"][m]["floor"] for m in row["mid_portals"]]:
            if name in mapping and mapping[name] != str(ch):
                raise ValueError("Floor belongs to multiple physical regions")
            mapping[name] = str(ch)
    return mapping


def regions(cell, points, live, experiment=LEGACY):
    case=cell[0]; folder,branch=locations(cell, experiment); cfg=load(folder/"effective_config.json"); cut=cfg["cutoff_s"]
    if case=="hall":
        region=("a","b","center"); stock_error=balance_error=0
        prev=None
        for row in points["rows"]:
            t=row["second"]; stock={n:row["stocks"].get(n,0) for n in region}
            actual=live[t]; expected=dict(a=actual["strip_a"],b=actual["strip_b"],center=actual["active"]-actual["strip_a"]-actual["strip_b"])
            stock_error=max(stock_error,max(abs(stock[n]-expected[n]) for n in region))
            if prev is not None:
                rebuilt=region_step(prev,{(a,b):n for a,b,n in row["flux"]})
                balance_error=max(balance_error,max(abs(rebuilt[n]-expected[n]) for n in region))
            prev=expected
        return dict(stock_error=stock_error,balance_error=balance_error,checks=(len(points["rows"])-1)*len(region))
    end=cut+experiment.spec["bund"]["horizon_s"]
    layout=load(folder/"geometry/behavior_layout.json")
    mapping=bund_floor_regions(cfg, layout)
    stocks=defaultdict(dict)
    with (branch/"b5_regions.csv").open(newline="") as stream:
        for r in csv.DictReader(stream):
            stocks[int(r["second"])][r["region"]]=int(r["people"])
    observed=Counter()
    with (branch/"b5_crossings.csv").open(newline="") as stream:
        for r in csv.DictReader(stream):
            t=int(r["second"])
            if cut<t<=end:
                observed[t,int(r["agent"]),r["origin"],r["target"]]+=1
    flux=defaultdict(Counter); archived=Counter(); changes=defaultdict(Counter)
    with sqlite3.connect((branch/"behavior.mmdb").as_uri()+"?mode=ro",uri=True) as db:
        objects=dict(db.execute("select ObjectID,ObjectName from ObjectDB"))
        pop=dict(db.execute("select FrameNumber,PopulationCount from Population"))
        old_id=old_region=last=None
        def closing(a, region, t):
            if a is not None and cut<t<=end:
                archived[t,a,region,"outside"]+=1; flux[t][region,"outside"]+=1
        sql="select AgentID,FirstFrame,LastFrame,CurrentFloor from CurrentFloorStatesRTree order by AgentID,FirstFrame"
        for aid,first,final,floor in db.execute(sql):
            aid,first,final=int(aid),int(first),int(final); region=mapping.get(objects[int(floor)],"other")
            changes[first][region]+=1; changes[final+1][region]-=1
            if old_id!=aid:
                closing(old_id,old_region,(last or 0)+1)
                source="outside"
            else:
                if first!=last+1:
                    raise ValueError("Discontinuous native floor intervals")
                source=old_region
            if cut<first<=end and source!=region:
                archived[first,aid,source,region]+=1; flux[first][source,region]+=1
            old_id,old_region,last=aid,region,final
        closing(old_id,old_region,(last or 0)+1)
    states=Counter(); regions_=list(stocks[cut]); stock_error=balance_error=0; transit_peak=scalar_error=0
    wrong=0; control_entries=[0,0]
    for t in range(end+1):
        states.update(changes[t])
        if t<cut:
            continue
        expected=stocks[t]
        stock_error=max(stock_error,max(abs(states[n]-expected[n]) for n in regions_))
        if sum(expected.values())!=live[t]["active"] or expected["upper"]!=live[t]["upper"] or expected["lower"]!=live[t]["lower"]:
            raise ValueError("Independent live floor snapshots disagree")
        if t<end and t in pop and pop[t]!=sum(expected.values()):
            raise ValueError("Live population differs from native database")
        transit_peak=max(transit_peak,sum(expected[str(n)] for n in cfg["channels"]))
        if t>cut:
            rebuilt=region_step(stocks[t-1],flux[t]); balance_error=max(balance_error,max(abs(rebuilt[n]-expected[n]) for n in regions_))
            # A two-floor model that omits all other stocks forces an incorrect two-floor balance.
            scalar_error=max(scalar_error,abs(sum(expected[n]-stocks[cut][n] for n in ("upper","lower"))))
    for (t,aid,a,b),n in archived.items():
        if b==str(cfg["study_channel"]) and a in ("lower","upper") and cut<t<=cut+cfg["control_s"]:
            control_entries[int(a=="upper")]+=n
            wrong+=n*int(cell[-1]=="closed" or (cell[-1],a) in (("up_only","upper"),("down_only","lower")))
    mismatch=sum((observed-archived).values())+sum((archived-observed).values())
    return dict(stock_error=stock_error,balance_error=balance_error,checks=(end-cut)*len(regions_),crossings=sum(archived.values()),
                crossing_id_mismatch=mismatch,forbidden_entries=wrong,control_entries=control_entries,
                passage_stock_peak=transit_peak,two_floor_drift=scalar_error)
