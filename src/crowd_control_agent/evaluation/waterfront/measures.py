"""Development-only one-second diagnostics and complete 60-second throughputs."""
from collections import Counter
import csv
import itertools
from pathlib import Path

import numpy as np

from ...provenance import digest, read, sha
from ...simulation.waterfront.geometry import UP
from ...simulation.waterfront.rules import ACTIONS, controlled, admission
from ..urban_oracle_v2 import classify_panel_v2
from .audit import require
from .replay import CHANNELS

SAMPLES = np.dtype([("frame","<i4"),("idx","<u4"),("x","<f4"),("y","<f4"),("z","<f4"),
                    ("speed","<f4"),("dwell","u1")])
DIRECTIONS = [ch+str(d) for ch in CHANNELS for d in range(2)]


def longest(mask):
    starts = np.flatnonzero(np.diff(np.r_[False,mask,False].astype(int))==1)
    ends = np.flatnonzero(np.diff(np.r_[False,mask,False].astype(int))==-1)
    return int((ends-starts).max(initial=0))


def lookup(samples, intervals, entries, ids, size):
    # Agent IDs need not correspond to the row order at simultaneous births.
    times = np.array([entries[a][0]*size+t for a,t,_,_ in intervals],dtype=np.int64)
    values = np.array([ids.get(n,0) for _,_,_,n in intervals],dtype=np.int16)
    order = times.argsort()
    at = samples["idx"].astype(np.int64)*size+samples["frame"]+1
    ix = np.searchsorted(times[order],at,side="right")-1
    return values[order[ix]]


def grid_metrics(sample, upper, sec, cfg):
    width = cfg["platform_cell_m"]
    points = sample[upper]
    if not len(points):
        return dict(peak=0,sustained=0)
    # Count each person exactly once on the named floor. Do not combine
    # disconnected upper and lower surfaces at the same X/Z point.
    x,z = [np.floor(points[k]/width).astype(np.int64) for k in ("x","z")]
    groups = (x*2048 + z+1024)*10000 + sec[upper]
    keys,rev,n = np.unique(groups,return_inverse=True,return_counts=True)
    slow = np.bincount(rev,weights=(points["speed"]<cfg["slow_m_s"]) & (points["dwell"]==0))
    bad = keys[(n > width*width*cfg["platform_density_per_m2"]) & (slow>=n*cfg["platform_slow_fraction"])]
    runs = np.diff(np.r_[0,np.flatnonzero(np.diff(bad)!=1)+1,len(bad)])
    result = dict(peak=int(n.max()),sustained=int(runs.max(initial=0)),bad_cell_seconds=len(bad))
    if cfg.get("episode_timing") and len(bad):
        # Consecutive keys belong to one cell. Union qualifying seconds
        # across cells without combining short episodes on different cells.
        keep = np.repeat(runs >= cfg["persistence_s"], runs)
        seconds = np.unique(bad[keep] % 10000)
        if len(seconds):
            result.update(first_s=int(seconds[0]), qualified_s=len(seconds))
    return result


UPPER_FK_ZONES = (
    ("F", -78.3, 40.4),
    ("G", 40.4, 55.5),
    ("H", 55.5, 207.9),
    ("I", 207.9, 247.8),
    ("J", 247.8, 436.9),
    ("K", 436.9, 472.2),
)


def fk_grid_metrics(sample, upper, sec, cfg):
    """Evaluate upper-deck F-K fine grid (default 5 m x 5 m) overall and per zone."""
    fk_mask = upper & (sample["z"] >= UPPER_FK_ZONES[0][1]) & (sample["z"] <= UPPER_FK_ZONES[-1][2])
    overall = grid_metrics(sample, fk_mask, sec, cfg)
    by_zone = {
        name: grid_metrics(sample, upper & (sample["z"] >= zlo) & (sample["z"] < zhi), sec, cfg)
        for name, zlo, zhi in UPPER_FK_ZONES
    }
    return dict(overall, cell_m=cfg["platform_cell_m"], by_zone=by_zone)


def queue_metrics(sample, sec, floor, target, ids, job, cfg):
    # Group slow visitors by their next native connection and origin floor.
    # Count a queue only when it reaches the gate and its radial bands touch.
    result = {}
    waiting = np.zeros(len(sec),bool)
    slow = (sample["speed"]<cfg["slow_m_s"]) & (sample["dwell"]==0)
    for name,item in job["edges"].items():
        ch = job["channels"].get(name)
        for side,src in enumerate(item["ends"]):
            if not controlled(ch,name,side):
                continue
            idx = np.flatnonzero(slow & (floor==ids[src]) & (target==ids[name]))
            seconds = sec[idx]
            x,_,z = item["centers"][side]
            radius = np.hypot(sample["x"][idx]-x,sample["z"][idx]-z)
            bound = cfg["approach_radius_m"]
            keep = radius<=bound
            seconds,idx,radius = seconds[keep],idx[keep],radius[keep]
            bins = (radius/5).astype(int)
            occ = np.zeros((job["duration"],bound//5+1),np.int32)
            np.add.at(occ,(seconds,bins),1)
            in_line = np.logical_and.accumulate(occ>0,axis=1)[seconds,bins]
            count = np.bincount(seconds[in_line],minlength=job["duration"])
            in_line &= count[seconds]>=cfg["queue_minimum"]
            tail = np.zeros(job["duration"])
            np.maximum.at(tail,seconds[in_line],radius[in_line])
            waiting[idx[in_line]]=True
            result[ch+str(side)] = dict(max_waiting=int(count.max()),peak_tail=round(float(tail.max()),2),
                                        spill_s=longest(tail>cfg["queue_tail_m"]),waiting_s=int(in_line.sum()))
            if cfg.get("episode_timing"):
                spill = tail > cfg["queue_tail_m"]
                result[ch+str(side)].update(first_s=int(np.argmax(spill)) if spill.any() else None,
                                           cumulative_s=int(spill.sum()))
    return result,waiting


def measure(path,job,passages,raw):
    cfg = read(path.parents[1]/"probe_plan.json")["protocol"]
    return _measure_branch(path, job, passages, raw, cfg)


def _measure_branch(path, job, passages, raw, cfg):
    entries,floors,targets = raw
    sample = np.fromfile(path/"samples.bin",SAMPLES)
    fps,cut = job["fps"],job["prefix"]*job["fps"]
    size = (job["duration"]+job["prefix"])*fps+2
    require(((sample["frame"]+1)%fps==0).all(),"Observation clock")
    counts = np.loadtxt(path/"frames.csv",delimiter=",",skiprows=1,dtype=int)
    require(np.array_equal(np.bincount(sample["frame"],minlength=size)[:len(counts)][fps-1::fps],
                           counts[fps-1::fps,5]),"Missing sample")
    names = sorted({n for *_,n in floors} | set(job["edges"]) |
                   {v for r in job["edges"].values() for v in r["ends"]})
    ids = {k:i+1 for i,k in enumerate(names)}
    floor = lookup(sample,floors,entries,ids,size)
    target = lookup(sample,targets,entries,ids,size)
    obs = []
    for t in (-15,0):
        observed = (sample["frame"]==(t*fps+cut-1)) & (floor==ids[UP])
        # Synthetic field of view. Uncovered platform areas remain unknown.
        n = int((observed & (sample["z"]>=0) & (sample["z"]<100)).sum())
        obs.append(dict(observed_at=t,available_at=t,issue_time=0,visible_viewers=n,
                        west_in=sum(1 for i,c,d,k,_ in passages if c in ("N","S") and d==0 and
                                    (t-15)*fps<=k<t*fps),unobserved_platform=None))
    keep = sample["frame"]>=cut
    sample, floor, target = sample[keep],floor[keep],target[keep]
    sec = (sample["frame"]-cut)//fps
    platform = grid_metrics(sample, floor==ids[UP],sec,cfg)
    queues,waiting = queue_metrics(sample,sec,floor,target,ids,job,cfg)
    flows = np.zeros((job["duration"],len(DIRECTIONS)),np.int32)
    for _,ch,d,t,_ in passages:
        if t>=0 and ch in CHANNELS:
            flows[t//fps,DIRECTIONS.index(ch+str(d))]+=1
    nonvoluntary = sample["dwell"]==0
    slow = (sample["speed"]<cfg["slow_m_s"]) & nonvoluntary & ~waiting
    tick = np.arange(job["duration"])
    per_s = np.column_stack((tick, np.bincount(sec,minlength=len(tick)),
                             np.bincount(sec[waiting],minlength=len(tick)),flows))
    np.savetxt(path/"service.csv",per_s,fmt="%d",delimiter=",",comments="",
               header="second,live,queue,"+",".join(DIRECTIONS))
    with (path/"passages.csv").open("w",newline="") as f:
        w=csv.writer(f)
        w.writerow(["roster","link","side","entry_frame_relative","finish_frame_relative"])
        w.writerows(passages)
    # Independent check for persistent stationary visitors at the 6-down landing.
    near6 = ((floor == ids[UP]) & (target == ids["Stair06"]) & (sample["speed"] < .1) &
             (np.hypot(sample["x"]-48.7,sample["z"]-55.3)<3) & nonvoluntary)
    times = np.sort(sample["idx"][near6].astype(np.int64)*10000+sec[near6])
    stuck = int(np.diff(np.r_[0,np.flatnonzero(np.diff(times)!=1)+1,len(times)]).max(initial=0))
    obs15 = np.column_stack((np.arange(15,job["duration"]+1,15),per_s[14::15,1:3],
                             flows.reshape((-1,15,flows.shape[1])).sum(axis=1)))
    np.savetxt(path/"counts15.csv",obs15,fmt="%d",delimiter=",",comments="",
               header="end_s,live,queue,"+",".join(DIRECTIONS))
    return dict(queues=queues,platform=platform,visible=obs,queue_s=int(waiting.sum()),
                stationary_6down_s=stuck, counts15_sha256=sha(path/"counts15.csv"),
                other_slow_s=int(slow.sum()), samples=len(sample),
                control_counts=dict(zip(DIRECTIONS,flows[:600].sum(axis=0).tolist())),
                cycles=[x.tolist() for x in flows[:600].reshape((5,120,-1)).sum(axis=1)],
                service_sha256=sha(path/"service.csv"),passages_sha256=sha(path/"passages.csv"))


def transfer(base, trial):
    # Match the same visitor's first upward route, and separately count all events.
    def up(data, controlled_only):
        first, total = {},Counter()
        for i,ch,d,t,finish in data:
            if not d and ch.isdigit() and 0<=t and (not controlled_only or t<3000):
                first.setdefault(i,ch)
                total[ch]+=1
        return first,total
    result = {}
    for active in (True,False):
        before,b = up(base,active)
        after,a = up(trial,active)
        subset = {i for i,v in before.items() if v=="7"}
        changes = Counter(after.get(i,"later_or_absent") for i in subset)
        result["control" if active else "all"] = dict(seven=len(subset),to_nine=changes["9"],
            to_six=changes["6"],matched=dict(changes),nine_before=b["9"],nine_after=a["9"],
            net_nine=a["9"]-b["9"],switched_ids=sorted(i for i in subset if after.get(i)=="9"))
    return result


def compare(out,jobs,outputs,plan):
    cfg = plan["protocol"]
    worlds = ["w"+str(i) for i in range(4)]
    clean = all(s["clean"] for s,_ in outputs.values())
    common = (len({s["prefix_sha256"] for s,_ in outputs.values()})==1 and
              len({digest(s["visible"]) for s,_ in outputs.values()})==1)
    m = plan["preset"]["multiplier"]
    amounts = all(s["at_issue"]=={"NJ_Ground":120*m,"MainPlatform":240*m,
                                   "LowerPromenade":210*m,"Landing09":30*m} for s,_ in outputs.values())
    paired = all(len({digest(jobs[w+"/"+a]["rows"]) for a in ACTIONS})==1 for w in worlds)
    passed = clean and common and amounts and paired
    hurdle = {k:v*cfg["person_seconds_per_unit"] for k,v in cfg["resource_units"].items()}
    transfer_log = {}
    for w in worlds:
        for a in ("u0","u3a"):
            transfer_log[w+"_"+a] = transfer(outputs[w+"/"+a][1],outputs[w+"/u4"][1])
        for a in ACTIONS:
            s,events = outputs[w+"/"+a]
            base = outputs[w+"/u0"][1]
            # Exposure to a newly prohibited direction/window is required.
            changed = {i for i,ch,d,t,_ in base if 0<=t<3000 and not admission(a,ch,d,t/5)}
            s["affected"] = len(changed)
            s["effective"] = bool(changed and not s["anomalies"].get("closed") and
                                  cfg["resource_units"][a]<=cfg["resource_budget"])
            s["sustained_platform"] = s["platform"]["sustained"]
            s["sustained_queue"] = max(v["spill_s"] for v in s["queues"].values())
            s["peak_ratio"] = max(v["peak"]/cfg["service_reference_60s"][n] for n,v in s["flows"].items())
            s["busiest"] = max(s["flows"],key=lambda n:s["flows"][n]["peak"]/cfg["service_reference_60s"][n])
    classifications = {}
    for factor,terminal in itertools.product(cfg["service_multipliers"],cfg["terminal_s"]):
        panel = {w:{} for w in worlds}
        for key,(s,_) in outputs.items():
            w,a = key.split("/")
            # A/B require persistence, C uses every full rolling 60 s window.
            margin = max(s["peak_ratio"]/factor-1,
                         (max(s["sustained_queue"],s["sustained_platform"])-cfg["persistence_s"]+.5)/
                         cfg["persistence_s"])
            j = s["travel_s"]+terminal*(s["outside"]+s["alive"])
            panel[w][a] = dict(margin=margin,J=j,effective=s["effective"])
            if factor==1 and terminal==cfg["primary_terminal_s"]:
                s.update(margin=margin,J=j)
        if passed:
            classifications[f"{factor:g}_{terminal}"] = classify_panel_v2(
                panel,ACTIONS,hurdle,"w0",{},cfg["conditional_fraction"],expected_worlds=4)
    selected = classifications.get("1_"+str(cfg["primary_terminal_s"]),{})
    return dict(summary=dict(prefix=common, at_issue=amounts, paired=paired,
                             diagnostic=selected.get("regime"), eligible_for_formal_use=False),
                transfers=transfer_log, sensitivity=classifications, evaluation_sources={
                    p.name:sha(p) for p in sorted(Path(__file__).parent.glob("*.py"))})
