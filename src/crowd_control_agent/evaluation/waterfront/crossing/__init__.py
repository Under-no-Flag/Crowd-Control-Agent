"""Audit native R3 controls, then classify entire registered groups without selecting rows."""
from concurrent.futures import ThreadPoolExecutor
import itertools
import os
from pathlib import Path
import numpy as np

from ....provenance import digest, freeze, read, sha
from ....simulation.waterfront.crossing import MENU
from ....simulation.waterfront.rules import admission
from ...urban_oracle_v2 import classify_panel_v2
from ..audit import verify, require, roll
from ..measures import SAMPLES, grid_metrics, lookup, measure
from ..replay import CHANNELS


def spatial(folder, job, raw, cfg, original):
    entries, floors, _ = raw
    data = np.memmap(folder/"samples.bin",dtype=SAMPLES,mode="r")
    cut=job["prefix"]*job["fps"]
    data=data[data["frame"]>=cut]
    names=cfg["grid_surfaces"]
    ids={n:i+1 for i,n in enumerate(names)}
    current=lookup(data,floors,entries,ids,cut+job["duration"]*job["fps"]+2)
    seconds=(data["frame"]-cut)//job["fps"]
    stats={n:grid_metrics(data,current==ids[n],seconds,cfg) for n in names}
    require(stats["MainPlatform"]==original,"Grid alignment mismatch")
    return stats


def inspect(out, key, job, cfg):
    from ....experiments.waterfront.runner import PRODUCTS
    p=out/key
    s,events,raw=verify(p,job,PRODUCTS)
    s["clean"]=not (s["failed"] or s["alive"] or s["outside"] or any(s["anomalies"].values()))
    if key=="checks/open":
        require(len(events)==len(job["rows"]) and all(job["rows"][i]["group"]=="check"+ch
                and d==i%2 for i,ch,d,_,_ in events), "Failed OD check")
        return s,events
    s["flows"]={n:roll(events,5,job["duration"],n) for n in CHANNELS}
    s.update(measure(p,job,events,raw))
    s["surface"]=spatial(p,job,raw,cfg,s["platform"])
    s["peak_ratio"]=max(v["peak"]/cfg["service_reference_60s"][n] for n,v in s["flows"].items())
    s["density_s"]=max(v["sustained"] for v in s["surface"].values())
    s["spill_s"]=max(v["spill_s"] for v in s["queues"].values())
    s["crossings"]=[sum(s["control_counts"][n+d] for n in ("N","S")) for d in ("0","1")]
    s["cycles_both"]=sum(all(sum(c[12+j::2])>0 for j in (0,1)) for c in s["cycles"])
    return s,events


def margin(row,cfg,factor=1):
    return max(row["peak_ratio"]/factor-1,
               (max(row["density_s"],row["spill_s"])-cfg["persistence_s"]+.5)/cfg["persistence_s"])


def classify(rows, members, cfg):
    groups=["w"+str(i) for i in members]
    amounts={a:v*cfg["person_seconds_per_unit"] for a,v in cfg["resource_units"].items()}
    def panel(factor,terminal):
        out={}
        for w in groups:
            out[w]={}
            for a in MENU:
                r=rows[w+"/"+a]
                out[w][a]=dict(margin=margin(r,cfg,factor),effective=r["effective"],
                               J=r["travel_s"]+terminal*(r["alive"]+r["outside"]))
        return out
    # Complete branches are required, so the terminal coefficient has zero contribution.
    valid=all(rows[w+"/"+a]["clean"] and not rows[w+"/"+a]["alive"] and
              not rows[w+"/"+a]["outside"] for w in groups for a in MENU)
    valid=valid and all(rows[w+"/u0"]["cycles_both"]>=2 for w in groups)
    reports={}
    if valid:
        for factor,terminal in itertools.product(cfg["service_multipliers"],cfg["terminal_s"]):
            reports[f"{factor:g}_{terminal}"]=classify_panel_v2(
                panel(factor,terminal),MENU,amounts,groups[0],{},cfg["conditional_fraction"],
                expected_worlds=len(groups))
    result=reports.get("1_"+str(cfg["primary_terminal_s"]))
    return dict(members=members,qualified=valid,diagnostic=result,
                sensitivity={k:r["regime"] for k,r in reports.items()})


def evaluate(out,plan,jobs):
    cfg=plan["protocol"]
    preset=plan["preset"]
    with ThreadPoolExecutor(max_workers=2 if os.name=="nt" else 5) as pool:
        outputs=dict(zip(jobs,pool.map(lambda k:inspect(out,k,jobs[k],cfg),jobs)))
    rows={k:r for k,(r,_) in outputs.items()}
    active=[k for k in jobs if k.startswith("w")]
    require(len({rows[k]["prefix_sha256"] for k in active})==1 and
            len({digest(rows[k]["visible"]) for k in active})==1 and
            len({digest(rows[k]["at_issue"]) for k in active})==1 and
            sum(rows[active[0]]["at_issue"].values())==480,"Mismatched history")
    for i,coords in enumerate(preset["worlds"]):
        w=f"w{i}/"
        require(len({digest(jobs[w+a]["rows"]) for a in MENU})==1,"Unpaired roster")
        base=outputs[w+"u0"][1]
        for a in MENU:
            r,events=outputs[w+a]
            require(r["people"]==sum(coords[:2])+480,"Demand mismatch")
            prohibited={j for j,n,d,t,end in base if 0<=t<3000 and not admission(a,n,d,t/5)}
            added={j for j,n,d,t,end in events if 0<=t<3000 and not admission("u0",n,d,t/5)}
            r["affected"]=len(prohibited)
            r["additional_opening_used"]=len(added)
            r["effective"]=bool(prohibited and not r["anomalies"].get("closed")
                                and cfg["resource_units"][a]<=cfg["resource_budget"]
                                and (a not in ("east40","west40") or added))
            r["margin"]=margin(r,cfg)
            r["J"]=r["travel_s"]+cfg["primary_terminal_s"]*(r["alive"]+r["outside"])
            r["eligible"]=bool(r["effective"] and r["margin"]<=0 and
                 (rows[w+"u0"]["margin"]>0 or rows[w+"u0"]["J"]-r["J"]>
                  cfg["person_seconds_per_unit"]*cfg["resource_units"][a]))
    commissioning=preset["stage"]=="validation"
    reports={} if commissioning else {n:classify(rows,ix,cfg) for n,ix in preset["groups"].items()}
    status=dict(clean=sum(r["clean"] for r in rows.values()),count=len(rows),
                common_history=True,paired=True,classes={n:(r["diagnostic"] or {}).get("regime")
                                                         for n,r in reports.items()})
    if commissioning:
        require(status["clean"]==status["count"] and rows["w0/u0"]["cycles_both"]>=2 and
                all(rows["w0/"+k]["effective"] for k in ("east40","west40")), "Commissioning failed")
    folder=Path(__file__).resolve().parent
    sources=[Path(__file__),folder.parent/"audit.py",folder.parent/"measures.py",
             folder.parent/"replay.py",folder.parents[1]/"urban_oracle_v2.py"]
    report=dict(status=status,groups=reports,branches=rows,plan_sha256=digest(plan),
                evaluation_sources={f.name:sha(f) for f in sources},
                track=plan["summary"]["track"],formal_benchmark_allowed=False,included_in_main_denominator=False)
    freeze(out/"results.json",report)
    return {**status,"result_sha256":sha(out/"results.json")}
