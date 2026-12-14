"""Reconcile per-frame native population, transitions, admissions and successful exits."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from contextlib import closing
import csv
import sqlite3

import numpy as np

from ...provenance import read, digest, sha
from ...simulation.waterfront.rules import controlled, admission


def require(condition, message):
    if not condition:
        raise ValueError(message)


def intervals(db, table, column):
    sql = (f"SELECT AgentID,FirstFrame,LastFrame,ObjectName FROM {table} "
           f"JOIN ObjectDB ON {column}=ObjectID ORDER BY AgentID,FirstFrame")
    return [(int(a),int(lo),int(hi),n) for a,lo,hi,n in db.execute(sql)]


def verify(path, job, files):
    seal = read(path/"gate1_files.json")
    receipt = read(path/"gate1_receipt.json")
    proc = read(path/"gate1_process.json")
    require(set(seal) == {*files,"gate1_receipt.json"} and
            all(sha(path/k)==val for k,val in seal.items()) and
            receipt["native_database_sha256"] == seal["people.mmdb"] and
            digest(read(path/"gate1_job.json")) == digest(job), f"Seal mismatch {path}")
    require(proc["exit_code"] == 0 and proc["threads"] == job["simulation_threads"] ==
            receipt["simulation_threads"] and receipt["success"] and not receipt["issues"], f"Engine {path}")
    if proc["threads"] == 1:
        limit = proc.get("host_slot_limit")
        require(len(proc["affinity"]["last_mask"])==1 and type(limit) is int and 1 <= limit <= 48, "Affinity")
    events = list(csv.DictReader((path/"events.csv").open(encoding="utf8")))
    entries = {int(e["agent"]): (int(e["index"]), int(e["frame"])) for e in events if e["event"]=="in"}
    exits = {int(e["agent"]):int(e["frame"]) for e in events if e["event"]=="out"}
    rows = job["rows"]
    fps, action = job["fps"], job["action"]
    cut = job["prefix"]*fps
    end = cut+job["duration"]*fps
    failed = sum(e["event"]=="failed" for e in events)
    require(len(entries)==receipt["born"] and failed==receipt["failed"] and
            len(exits)+failed==receipt["exits"] and len(set(i for i,_ in entries.values()))==len(entries),
            "Duplicate or missing native events")
    frames = np.loadtxt(path/"frames.csv",skiprows=1,delimiter=",",dtype=int,ndmin=2)
    k,due,born,gone,queue,live,held = frames.T
    def cumulative(items):
        return np.bincount(list(items), minlength=end).cumsum()
    require(np.array_equal(k,np.arange(end)) and np.array_equal(due,cumulative(r["at"] for r in rows))
            and np.array_equal(born,cumulative(t for _,t in entries.values()))
            and np.array_equal(gone,cumulative(int(e["frame"]) for e in events if e["event"] in ("out","failed")))
            and (due == queue + live + gone).all() and (live == born-gone).all()
            and (queue>=0).all() and (live>=held).all(), "Broken ledger")
    dbfile = path/"people.mmdb"
    with closing(sqlite3.connect(dbfile.resolve().as_uri()+"?mode=ro",uri=True)) as db:
        require(db.execute("PRAGMA quick_check").fetchone()==("ok",),"SQLite")
        counts = db.execute("SELECT FrameNumber,PopulationCount FROM Population ORDER BY FrameNumber").fetchall()
        # DB frames include the people who exit on the corresponding step.
        require(np.array_equal(np.asarray(counts[:end]),np.column_stack((k,born-np.r_[0,gone[:-1]]))),
                "Native population differs")
        distance = dict(db.execute("SELECT AgentID,DistanceTraveled FROM AgentInfo"))
        require(set(entries)==set(distance),"Agent identities")
        floors = intervals(db,"CurrentFloorStatesRTree","CurrentFloor")
        targets = intervals(db,"TargetActorStatesRTree","TargetActorID")
        for side in ("Ball","Box"):
            by_object = defaultdict(list)
            for n,lo,hi,value in db.execute(f"SELECT ObjectName,FirstFrame,LastFrame,GateState FROM "
                                           f"{side}GateStatesRTree JOIN ObjectDB USING(ObjectID) ORDER BY FirstFrame"):
                by_object[n].append((int(lo),int(hi),int(value)))
            for key,direction in receipt["gate_ends"].items():
                if direction != side:
                    continue
                name = key[:-1]
                actual = np.full(end,-1,dtype=np.int8)
                for lo,hi,v in by_object[name]:
                    actual[lo:hi+1] = v
                commands = np.repeat([2*admission(action,job["channels"][name],int(key[-1]),sec)
                                      for sec in range(-job["prefix"],job["duration"])],fps)
                require(np.array_equal(commands,actual),"Gate state mismatch "+key)
    require(receipt["gate_checks"]==16*end and len(receipt["gate_ends"])==16,"Gate coverage")
    paths, snapshots = defaultdict(list), defaultdict(set)
    stamps = sorted(int(k) for k in receipt["snapshots"])
    prefix_floor = Counter()
    for a,lo,hi,n in floors:
        paths[a].append((lo,hi,n))
        if lo<=cut-1<=hi:
            prefix_floor[n]+=1
        if n in job["edges"]:
            # A floor occupied after move_agents(k) is logged in database frame k+1.
            for t in stamps[bisect_left(stamps,lo-1):bisect_right(stamps,hi-1)]:
                snapshots[t,n].add(a)
    for frame,d in receipt["snapshots"].items():
        for edge,agents in d.items():
            require(set(agents)==snapshots[int(frame),edge],"Runtime vs database clock")
    passages, issues, visits = [], Counter(), {}
    for a,seq in paths.items():
        idx,at = entries[a]
        row = rows[idx]
        require(seq[0][0]==at and seq[0][2]==row["floor"] and at>=row["at"],"Origin mismatch")
        if a in exits:
            require(seq[-1][1]==exits[a] and seq[-1][2]==job["targets"][row["goal"]]["floor"],"Exit floor")
        active = {}
        for old,(lo,hi,n),new in zip(seq,seq[1:],seq[2:]):
            if n not in job["edges"]:
                continue
            edge = job["edges"][n]
            require(old[1]+1==lo and hi+1==new[0] and old[2] in edge["ends"] and new[2] in edge["ends"],
                    "Invalid transition "+str((old,n,new)))
            ch = job["channels"].get(n)
            if not ch:
                continue
            side = edge["ends"].index(old[2])
            frame = lo-1-cut
            if old[2] == new[2]:
                issues["reversals"] += 1
                continue
            if controlled(ch,n,side) and not admission(action,ch,side,frame/fps):
                issues["closed"] += 1
            if ch in ("3","7","10"):
                chain = [k for k,v in job["channels"].items() if v==ch]
                if side:
                    chain.reverse()
                if n == chain[0]:
                    active[ch,side]=frame
                if n != chain[-1]:
                    continue
                if (ch,side) not in active:
                    issues["partial"]+=1
                    continue
                frame = active.pop((ch,side))
            passages.append([idx,ch,side,frame,hi-cut])
        issues["partial"]+=len(active)
    for a,lo,hi,n in targets:
        if n.startswith("WT_"):
            visits.setdefault(a,[]).append(n)
    for a in exits:
        row = rows[entries[a][0]]
        if row["goal"] not in visits.get(a,[]):
            issues["missing_goal"]+=1
        for n in row.get("via",[]):
            if n not in visits.get(a,[]):
                issues["missing_visit"]+=1
    result = dict(people=len(rows), born=int(born[-1]), exits=len(exits), outside=int(queue[-1]), alive=int(live[-1]),
                  failed=failed, anomalies=dict(issues), gate_checks=receipt["gate_checks"],
                  prefix_sha256=receipt["prefix_sha256"], at_issue=dict(prefix_floor),
                  queue_max=int(queue.max()), last_exit_s=(max(exits.values(),default=cut)-cut+1)/fps,
                  dwell_s=int(held[cut:].sum())/fps, travel_s=int((live[cut:]+queue[cut:]-held[cut:]).sum())/fps,
                  distance_m=round(sum(distance.values()),2), control_end=int(live[cut+600*fps-1]) if cut else None,
                  frames=end, runtime_s=round((proc["finished_unix_ns"]-proc["started_unix_ns"])/1e9,3),
                  core=proc.get("affinity",{}).get("last_mask"), threads=proc["threads"],
                  db_sha256=seal["people.mmdb"], seal_sha256=sha(path/"gate1_files.json"))
    return result, passages, (entries, floors, targets)


def roll(passages, fps, duration, ch, direction=None):
    frames = [t for _,name,d,t,_ in passages if name==ch and t>=0 and (direction is None or direction==d)]
    total = np.r_[0,np.bincount(frames,minlength=duration*fps).cumsum()]
    flow = total[60*fps:]-total[:-60*fps]
    i = int(np.argmax(flow))
    return dict(peak=int(flow[i]), start=i/fps, pre=int(flow[:max(1,540*fps+1)].max()),
                post=int(flow[600*fps:].max()) if duration>=660 else None,
                one_second=int(np.diff(total[::fps]).max()))
