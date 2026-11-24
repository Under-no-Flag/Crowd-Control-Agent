"""Reopen a saved native database, verify entrance arrivals by identity and measure spatial stocks."""
import csv
import json
import math
import os
from collections import Counter, defaultdict
from pathlib import Path
import sqlite3

import massmotion_11_0 as mm


def measure(job):
    folder, archive = Path(job["folder"]), Path(job["database"])
    cfg = json.loads(Path(job["config"]).read_text(encoding="utf8"))
    cut, end, hall = cfg["cutoff_s"], job["end"], job["case"] == "hall"
    arrivals = defaultdict(dict)
    exits, births = {}, {}
    with (folder/"b5_events.csv").open(newline="") as stream:
        for r in csv.DictReader(stream):
            aid, t = int(r["agent"]), int(r["second"])
            if r["kind"] == "tail":
                arrivals[t][aid] = int(r["side"]), int(r["target"])
            elif r["kind"] == "exit":
                exits[aid] = t
            elif r["kind"] == "external":
                births[aid] = t
    with sqlite3.connect(archive.as_uri()+"?mode=ro", uri=True) as con:
        changes = [] if hall else json.loads(Path(job["floor_intervals"]).read_text(encoding="utf8"))
        levels = {n:i for i,n in con.execute("select ObjectID,ObjectName from ObjectDB")}
    level_names = ["LowerPromenade", "MainPlatform"]
    if hall:
        bound = cfg["grid_rows"]*cfg["grid_spacing_m"]/2+15-cfg["receiver_strip_depth_m"]
    else:
        layout=json.loads((Path(job["config"]).parent/"geometry/behavior_layout.json").read_text(encoding="utf8"))
        centers={(ch,s):layout["portals"][layout["events"]["channel_"+str(ch)][k]]["position"]
                 for ch in cfg["channels"] for s,k in enumerate(("low","high"))}
        floors=[levels[n] for n in level_names]
        radius=cfg["b5"]["tail_radius_m"]
    rows, previous = [], {}
    checked = missing = physical_misses = floor_misses = 0
    maximum_error = 0.
    pos, current_floor = 0, {}
    db = mm.Database.open(str(archive))
    try:
        if db.get_frame_rate()!=1 or db.get_last_frame()+1 < end:
            raise ValueError("Archive time base mismatch")
        for sec in range(1,end+1):
            while pos<len(changes) and changes[pos][0]<sec:
                _, aid, floor = changes[pos]; current_floor[aid]=floor; pos+=1
            sampled = not hall and sec>cut and (sec-cut)%job["sample_step_s"]==0
            need_stocks = hall and sec>=cut
            tail = arrivals.get(sec,{})
            if not (sampled or need_stocks or tail):
                continue
            data=db.get_frame_data(sec-1)
            bins=[Counter(),Counter()]
            live={}
            floor_after={}
            after=pos
            while after<len(changes) and changes[after][0]==sec:
                _,aid,f=changes[after]; floor_after[aid]=f; after+=1
            seen=set()
            for agent in data:
                aid=agent.get_agent_id()
                if not (sampled or need_stocks or aid in tail):
                    continue
                point=agent.get_position(); x,z=point.get_x(),point.get_z()
                if aid in tail:
                    side, edge=tail[aid]; seen.add(aid); checked+=1
                    if hall:
                        error=max(0., bound-(1 if side==0 else -1)*z)
                    else:
                        xyz=centers[edge,side]
                        error=max(0.,math.hypot(x-xyz[0],z-xyz[2])-radius)
                        floor_misses += floor_after.get(aid,current_floor.get(aid))!=floors[side]
                    maximum_error=max(maximum_error,error)
                    physical_misses += error>1e-4
                if need_stocks and births.get(aid,0)<=sec<exits.get(aid,end+1):
                    live[aid]="a" if z>=bound else ("b" if z<=-bound else "center")
                if sampled and current_floor.get(aid) in floors:
                    index=floors.index(current_floor[aid]); size=job["cell_m"]
                    bins[index][math.floor(x/size),math.floor(z/size)]+=1
            missing+=len(tail.keys()-seen)
            if need_stocks:
                flux=Counter()
                if sec>cut:
                    for aid in previous.keys()|live.keys():
                        a,b=previous.get(aid,"outside"),live.get(aid,"outside")
                        if a!=b:
                            flux[a,b]+=1
                rows.append(dict(second=sec,stocks=dict(Counter(live.values())),flux=[[a,b,n] for (a,b),n in sorted(flux.items())]))
                previous=live
            if sampled:
                rows.append([sec,*[max(c.values(),default=0) for c in bins],*[sum(c.values()) for c in bins]])
    finally:
        db.close()
    return dict(rows=rows,tail_checks=checked,absent=missing,position_misses=physical_misses,floor_misses=floor_misses,
                maximum_excess_m=maximum_error,database=job["sha256"])


job=json.loads(Path(os.environ["B5_ARCHIVE_TASK"]).read_text(encoding="utf8"))
result=measure(job)
target=Path(job["output"])
temp=target.with_suffix(".partial")
temp.write_text(json.dumps(result,allow_nan=False),encoding="utf8")
temp.replace(target)
