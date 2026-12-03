"""Read 1 Hz service costs in sealed MassMotion 11.0.12 archives."""
import csv
from collections import defaultdict
from contextlib import closing
import hashlib
import sqlite3

import numpy as np

from crowd_control_agent.provenance import read, sha
from .bund_queue import entrance_queue


FRAME = np.dtype([("id","<i4"),("x","<f4"),("y","<f4"),("z","<f4"),("speed","<f4"),("tail","V24")])
PACKED = np.dtype(FRAME.descr[:5])


def records(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def signature(frame):
    out = np.empty(len(frame), dtype=PACKED)
    for name in PACKED.names:
        out[name] = frame[name]
    return hashlib.sha256(np.sort(out, order="id").tobytes()).hexdigest()


def sdk_samples(db, expected):
    properties = dict(db.execute("SELECT * FROM MMProperties"))
    if tuple(properties[k] for k in ("MMVersion","FrameDataVersion","FrameDataVersionMinor")) != ("11.0.12.0","7","0"):
        raise ValueError("Frame data version requires validation")
    for t, check in expected.items():
        blob = db.execute("SELECT FrameBlob FROM Frames WHERE FrameNumber=?", (int(t),)).fetchone()[0]
        if signature(np.frombuffer(blob or b"", dtype=FRAME)) != check:
            raise ValueError(f"Frame fields disagree with the MassMotion SDK at {t}")


def frame_states(db, table, field, names):
    changes = defaultdict(list)
    for frame, aid, obj in db.execute(f"""SELECT s.FirstFrame,s.AgentID,o.ObjectName FROM {table} s
            JOIN ObjectDB o ON o.ObjectID=s.{field} ORDER BY s.FirstFrame"""):
        changes[int(frame)].append((int(aid), names.get(obj, 0)))
    return changes


def state_array(changes, size):
    current = np.zeros(size, dtype=np.int32)
    updates = {frame:np.asarray(rows).T for frame, rows in changes.items()}
    return current, updates


def other_channels(layout):
    network = layout["network"]
    outside = {name:int(n) for n, row in network["channel_passages"].items() if n not in ("5","6","7")
               for name in row["connections"]}
    channels, lines, codes = {}, {}, {}
    for row in network["connections"]:
        name = row["name"]
        if name in outside and row.get("explicit_goal_lines"):
            code = len(codes)+1
            codes[name] = code
            channels[code] = outside[name]
            ordered = sorted(row["explicit_goal_lines"], key=lambda line:sum(p[1] for p in line)/len(line))
            lines[code] = [[(p[0],p[2]) for p in line] for line in ordered]
    return codes, channels, lines


def offsite_queue(frame, floors, targets, begun, left, t, geometry, cfg):
    ids = frame["id"]
    eligible = (floors>0) & (targets>0) & ~((begun[ids]<=t) & (t<left[ids])) & (frame["speed"]<=cfg["shuffling_mps"])
    indices = np.flatnonzero(eligible)
    groups = defaultdict(list)
    for i in indices:
        person = frame[i]
        groups[targets[i], floors[i]==2].append((int(ids[i]),float(person["x"]),float(person["z"]),float(person["speed"])))
    counts = defaultdict(int)
    _, channels, lines = geometry
    for (code,down), agents in groups.items():
        blocked, _ = entrance_queue(agents, lines[code][int(down)], cfg)
        counts[str(channels[code])+("_down" if down else "_up")] += len(blocked)
    return counts


def exposure(folder, site, database, signatures, spec, windows, geometry):
    cfg = read(folder/"run_job.json")["config"]
    first, end = windows[site]
    # Integrals use one right-endpoint sample per elapsed second.
    fps = cfg.get("fps", 1)
    names = {"station":{"WestTicketHall":1,"EastTicketHall":2,"DistributionConcourse":3},
             "gorge":{"EntryPlaza":1},
             "bund_waterfront":{"LowerPromenade":1,"MainPlatform":2}}[site]
    targets = {"station":{"WestStair":1,"EastStair":2,"WestMainLane":3,"WestReserveLane":3,
                          "EastMainLane":4,"EastReserveLane":4},
               "gorge":{"EntryGate":1}, "bund_waterfront":geometry[0]}[site]
    native = read(folder/"run_files.json")
    stage = read(folder/("sensors_files.json" if site=="station" else "audit_files.json"))
    dbfile = {"station":"station","gorge":"gorge","bund_waterfront":"waterfront"}[site]+".mmdb"
    needed = {"station":["frames.csv"],"gorge":["archive_counts.csv","frames.csv","return_samples.csv"],
              "bund_waterfront":["archive_counts.csv","events.csv","audit_receipt.json"]}[site]
    if sha(folder/dbfile) != database or native[dbfile] != database:
        raise ValueError(f"Changed database {folder}")
    hashes = {**native,**stage}
    if any(sha(folder/name) != hashes[name] for name in needed):
        raise ValueError(f"Changed native measurement {folder}")
    counts = {}
    if site=="bund_waterfront":
        counts = {int(r["second"]):r for r in records(folder/"archive_counts.csv")}
        audit = read(folder/"audit_receipt.json")
        events = records(folder/"events.csv")
        viewed = {int(r["id"]) for r in events if r["event"]=="leave_view" and int(r["second"])<=end}
        exits = {int(r["id"]) for r in events if r["event"]=="exit" and int(r["second"])<=end}
        completed_visits = len(viewed & exits)
    else:
        counts = {int(r["second"]):r for r in records(folder/"frames.csv")}
    feet = {int(r["second"]):int(r["deck_stair_foot"]) for r in records(folder/"return_samples.csv")} if site=="gorge" else {}
    queue_sum = excess_sum = last_q = queue_peak = hall_sum = stair_sum = 0
    other_peaks = defaultdict(int)
    with closing(sqlite3.connect((folder/dbfile).as_uri()+"?mode=ro", uri=True)) as db:
        sdk_samples(db, signatures)
        size = int(db.execute("SELECT MAX(AgentID) FROM AgentLifetimes").fetchone()[0])+1
        floors, floor_updates = state_array(frame_states(db,"CurrentFloorStatesRTree","CurrentFloor",names),size)
        goals, goal_updates = state_array(frame_states(db,"TargetActorStatesRTree","TargetActorID",targets),size)
        if site=="gorge":
            # New visitors must visit the deck before leaving. Keep their initial plaza
            # residence even if a gate closure temporarily changes their route target.
            plaza_until = np.full(size, -1, dtype=int)
            sql = """SELECT f.AgentID,f.LastFrame FROM CurrentFloorStatesRTree f
                     JOIN ObjectDB o ON f.CurrentFloor=o.ObjectID
                     JOIN AgentLifetimes a ON a.AgentID=f.AgentID AND a.FirstFrame=f.FirstFrame
                     WHERE o.ObjectName='EntryPlaza'"""
            for aid, last in db.execute(sql):
                plaza_until[int(aid)] = int(last)
        if site=="bund_waterfront":
            begun, left = np.full(size,end+1), np.full(size,end+1)
            for event in events:
                if event["event"] in ("view","leave_view"):
                    (begun if event["event"]=="view" else left)[int(event["id"])]=int(event["second"])
        for updates, arr in ((floor_updates,floors),(goal_updates,goals)):
            for k in sorted(i for i in updates if i < first*fps-1):
                indices, values = updates[k]
                arr[indices] = values
        last_frame = first*fps-2
        sql = """SELECT f.FrameNumber,f.FrameBlob,p.PopulationCount FROM Frames f JOIN Population p
                 ON p.FrameNumber=f.FrameNumber WHERE f.FrameNumber BETWEEN ? AND ?
                 AND (f.FrameNumber+1)%?=0 ORDER BY f.FrameNumber"""
        seen = 0
        for k, blob, population in db.execute(sql, (first*fps-1,end*fps-1,fps)):
            for tick in range(last_frame+1,k+1):
                for updates, arr in ((floor_updates,floors),(goal_updates,goals)):
                    if tick in updates:
                        indices, values = updates[tick]
                        arr[indices] = values
            last_frame = k
            t = (k+1)//fps
            frame = np.frombuffer(blob or b"", dtype=FRAME)
            if len(frame)!=population or t!=first+seen:
                raise ValueError(f"Broken frame clock or population at {folder} {k}")
            seen += 1
            ids = frame["id"]
            surfaces, destinations = floors[ids], goals[ids]
            slow = frame["speed"] <= spec["slow_mps"]
            if site=="station":
                x,z = np.abs(frame["x"]),np.abs(frame["z"])
                hall = ((surfaces==1)|(surfaces==2)) & (x>=50) & (x<56)
                if any(np.count_nonzero(hall & (surfaces==code))!=int(counts[t][side])
                       for code,side in ((1,"west"),(2,"east"))):
                    raise ValueError(f"Station frame differs from the sealed cameras at {folder} {t}")
                lo,hi = spec["stair_approach_abs_x_m"]
                stair = (surfaces==3) & ((destinations==1)|(destinations==2)) & (x>=lo) & (x<=hi)
                h, st = int(np.sum(hall & slow)),int(np.sum(stair & slow))
                q = h+st
                if t>first:
                    hall_sum += h
                    stair_sum += st
            elif site=="gorge":
                q = int(np.sum((surfaces==1) & (plaza_until[ids]>=k) & slow))
                bridge = (np.abs(frame["z"])<=1) & (frame["x"]>=-12.5) & (frame["x"]<12.5)
                if int(np.sum(bridge))!=sum(int(counts[t][f"cell{i}"]) for i in range(5)):
                    raise ValueError(f"Bridge frame differs from the sealed cells at {folder} {t}")
                if t>first:
                    excess_sum += sum(max(0,int(counts[t][f"cell{i}"])-20) for i in range(5))+max(0,feet[t]-32)
            else:
                if t==first:
                    continue
                omitted = offsite_queue(frame,surfaces,destinations,begun,left,k,geometry,cfg)
                q = int(counts[t]["blocked"])-sum(omitted.values())
                if q<0:
                    raise ValueError("Outside-channel subtraction exceeds the native total")
                for name,n in omitted.items():
                    other_peaks[name]=max(other_peaks[name],n)
                if int(counts[t]["peak_cell"])>100:
                    upper = frame[surfaces==2]
                    coords = np.stack((np.floor(upper["x"]/5),np.floor(upper["z"]/5)),axis=1)
                    occupancies = np.unique(coords,axis=0,return_counts=True)[1]
                    excess_sum += int(np.maximum(0,occupancies-100).sum())
            if t>first:
                queue_sum += q
            queue_peak = max(queue_peak,q)
            last_q = q
        if seen!=end-first+1:
            raise ValueError(f"Incomplete service window at {folder}")
    if site=="bund_waterfront":
        for name,n in audit["entrance_queue_peaks"].items():
            if name.split("_")[0] not in ("5","6","7") and n != other_peaks[name]:
                raise ValueError(f"Non-study entrance count disagrees at {folder} {name}")
        completed = int(counts[end]["exits"])
    else:
        completed = int(counts[end]["completed"])
    remaining = int(counts[end]["live"]) if site=="gorge" else last_q
    return dict(queue_s=queue_sum, excess_s=excess_sum, terminal=remaining, queue_peak=queue_peak,
                hall_queue_s=hall_sum, stair_queue_s=stair_sum, completed=completed,
                completed_visits=completed_visits if site=="bund_waterfront" else None,
                unserved_900=int(counts[900]["created"])-int(counts[900]["completed"]) if site=="gorge" else None)
