"""Causal local measurements and attainable integer packet supports at a deployment clock."""
from collections import Counter
from contextlib import closing
import csv
from math import ceil, floor
from pathlib import Path
import random
import sqlite3

from crowd_control_agent.provenance import digest, exclusive, read, sha
from crowd_control_agent.simulation.massmotion import run_native_job


def series(root, cache, folder, site, spec, end_s):
    name = "archive_counts.csv" if site == "bund_waterfront" else "frames.csv"
    manifest = "audit_files.json" if site == "bund_waterfront" else "run_files.json"
    if read(folder/manifest)[name] != sha(folder/name):
        raise ValueError(f"Camera source changed at {folder}")
    frames = {}
    original = {"station":("west","east"), "gorge":("west_mouth","east_mouth"),
                "bund_waterfront":("lower_landing","upper_landing")}[site]
    requested = (*original, *spec["sites"][site]["upstream"])
    with (folder/name).open(newline="") as stream:
        for row in csv.DictReader(stream):
            second = int(row["second"])
            if second > end_s:
                break
            frames[second] = {k:int(row[k]) for k in requested if k in row}
    if set(frames) != set(range(1,end_s+1)):
        raise ValueError(f"Incomplete camera trace at {folder}")
    if site == "gorge":
        return frames
    dbname = "station.mmdb" if site == "station" else "waterfront.mmdb"
    database = folder/dbname
    dbhash = sha(database)
    if dbhash != read(folder/"run_files.json")[dbname]:
        raise ValueError("Camera source database changed")
    width = spec["flow_window_s"]
    with closing(sqlite3.connect(database.as_uri()+"?mode=ro",uri=True)) as db:
        if site == "station":
            entries = Counter()
            sql = """SELECT o.ObjectName, CAST(d.FirstFrame AS INT)+1
                FROM CurrentFloorStatesRTree d JOIN ObjectDB o ON o.ObjectID=d.CurrentFloor
                JOIN CurrentFloorStatesRTree p ON p.AgentID=d.AgentID AND p.LastFrame+1=d.FirstFrame
                JOIN ObjectDB prev ON prev.ObjectID=p.CurrentFloor
                WHERE o.ObjectName IN ('WestStair','EastStair') AND prev.ObjectName='DistributionConcourse'
                AND d.FirstFrame<?"""
            for side, second in db.execute(sql,(end_s,)):
                entries[side,second] += 1
            for t, row in frames.items():
                for side, channel in (("WestStair","west_stair_entries"),("EastStair","east_stair_entries")):
                    row[channel] = sum(entries[side,i] for i in range(t-width+1,t+1))
            return frames
        floors = db.execute("""SELECT CAST(d.FirstFrame AS INT),d.AgentID,o.ObjectName
            FROM CurrentFloorStatesRTree d JOIN ObjectDB o ON o.ObjectID=d.CurrentFloor
            WHERE d.FirstFrame<? ORDER BY d.FirstFrame,d.AgentID""",(end_s,)).fetchall()
    config = read(folder/"run_job.json")
    ports = read(root/"config/geometry/bund_behavior_layout.json")["portals"]
    camera = spec["sites"][site]["camera"]
    worker = Path(__file__).with_name("bund_inspection_camera.py")
    job = dict(mode="probe",database=str(database),database_sha256=dbhash,end_s=end_s,
               worker_sha256=sha(worker),camera=camera,flow_window_s=width,view=ports[camera["view_portal"]],
               receiving=ports[camera["receiving_portal"]],floor_changes=[list(r) for r in floors])
    if config["config"]["issue_s"] < 1 or camera["visible_radius_m"] <= camera["inner_radius_m"]:
        raise ValueError("Invalid field of view or waterfront observation clock")
    probe = cache/digest(job)
    with exclusive(probe):
        run_native_job(probe,job,["counts.json"],worker,"INSPECTION_CAMERA_JOB")
    extra = read(probe/"counts.json")
    if set(map(int,extra)) != set(frames):
        raise ValueError("Different native and replay camera clocks")
    for t,row in frames.items():
        row.update(extra[str(t)])
    return frames


def packet(frames, seed, now, lag, original, upstream, offsets, variant, error=0):
    if variant == "issue":
        return []
    latest = now-lag
    if variant in ("original_single","original_five"):
        requests = [(latest+d,original) for d in (offsets if variant=="original_five" else [0])]
    elif variant in ("upstream_single","upstream_five"):
        requests = [(latest,original)] + [(latest+d,upstream) for d in (offsets if variant=="upstream_five" else [0])]
    else:
        raise ValueError("Unknown inspection camera option")
    result = []
    for t,names in requests:
        if t+lag > now:
            raise ValueError("Packet uses a future report")
        for sensor in names:
            n = frames[t][sensor]
            noise = random.Random(f"{seed}/{t}/{sensor}").uniform(-error,error)
            result.append([t,t+lag,sensor,round(n*(1+noise))])
    return result


def integer_bounds(n, error):
    return max(0,ceil(n*(1-error)-0.5)),floor(n*(1+error)+0.5)


def attainable_supports(packets, error, released=None):
    """Exact nonempty joint supports of integer readings, without enumerating packet products."""
    if not packets:
        raise ValueError("Empty physical support")
    if any([r[:3] for r in p] != [r[:3] for r in packets[0]] for p in packets):
        raise ValueError("Sensor or timestamp mismatch")
    masks = {frozenset(range(len(packets)))}
    for column in zip(*packets):
        intervals = [integer_bounds(r[-1],error) for r in column]
        key = tuple(column[0][:3])
        edges = ({released[key]} if released and key in released else
                 {v for lo,hi in intervals for v in (lo,hi+1)})
        axis = {frozenset(i for i,(lo,hi) in enumerate(intervals) if lo<=v<=hi) for v in edges}
        masks = {left & right for left in masks for right in axis if left & right}
    return masks
