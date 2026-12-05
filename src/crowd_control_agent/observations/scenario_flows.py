"""Directional counts on visible transects, released with the camera lag."""
from collections import Counter
from contextlib import closing
import csv
import sqlite3

import numpy as np

from ..analysis.decision_exposure import FRAME
from ..provenance import read, sha


def verify_counts(folder,site,registration,samples):
    database_name = ("waterfront" if site=="bund_waterfront" else site)+".mmdb"
    native = read(folder/"run_files.json")
    if native[database_name]!=registration["database_sha256"] or sha(folder/database_name)!=native[database_name]:
        raise ValueError("Camera prefix is attached to a different simulation")
    if site!="station":
        audit = read(folder/"audit_files.json")
        if (sha(folder/"audit_receipt.json")!=audit["audit_receipt.json"] or
            read(folder/"audit_receipt.json")["different"]!=0):
            raise ValueError("Native camera audit failed")
        return
    with closing(sqlite3.connect((folder/database_name).as_uri()+"?mode=ro",uri=True)) as db:
        expected = {(t,s):n for t,_,s,n in samples}
        for frame,blob in db.execute("SELECT FrameNumber,FrameBlob FROM Frames ORDER BY FrameNumber"):
            t = frame+1
            if (t,"west") not in expected:
                continue
            hall = dict(db.execute("""SELECT f.AgentID,o.ObjectName FROM CurrentFloorStatesRTree f
                JOIN ObjectDB o ON o.ObjectID=f.CurrentFloor WHERE ? BETWEEN f.FirstFrame AND f.LastFrame
                AND o.ObjectName IN ('WestTicketHall','EastTicketHall')""",(frame,)))
            counts = Counter(hall.get(int(p["id"])) for p in np.frombuffer(blob or b"",dtype=FRAME)
                             if 50<=abs(float(p["x"]))<56)
            for side in ("west","east"):
                if counts[side.title()+"TicketHall"]!=expected[t,side]:
                    raise ValueError("Archived station position disagrees with the issued camera count")


def counts(folder, site, times, lag, period):
    flows = Counter()
    if site == "bund_waterfront":
        sections = ["ramp7_up","ramp7_down"]
        with (folder/"crossings.csv").open(newline="",encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                if r["channel"]=="7":
                    flows[int(r["second"]),"ramp7_"+r["side"]] += 1
    else:
        # x normal to each line; evaluate height and transverse position at intersection.
        gates = ([("west",-53,5,7),("east",53,5,7)] if site=="station" else [("bridge_center",0,4,1)])
        sections = [name+"_"+sign for name,*_ in gates for sign in ("x_plus","x_minus")]
        fps = 1 if site=="station" else 5
        with closing(sqlite3.connect((folder/(site+".mmdb")).as_uri()+"?mode=ro",uri=True)) as db:
            properties = dict(db.execute("SELECT * FROM MMProperties"))
            if properties["FrameDataVersion"]!="7" or properties["FrameDataVersionMinor"]!="0":
                raise ValueError("Unverified native position format")
            previous = {}
            for frame,blob in db.execute("SELECT FrameNumber,FrameBlob FROM Frames WHERE FrameNumber<? ORDER BY FrameNumber",
                                         (max(times)*fps,)):
                people = np.frombuffer(blob or b"",dtype=FRAME)
                current = {int(p["id"]):(float(p["x"]),float(p["y"]),float(p["z"])) for p in people}
                for aid in previous.keys() & current.keys():
                    x0,y0,z0 = previous[aid]
                    x1,y1,z1 = current[aid]
                    for name,line,height,width in gates:
                        if (x0<line)==(x1<line):
                            continue
                        frac = (line-x0)/(x1-x0)
                        if abs(y0+frac*(y1-y0)-height)<=.6 and abs(z0+frac*(z1-z0))<=width:
                            flows[frame//fps+1,name+("_x_plus" if x1>x0 else "_x_minus")] += 1
                previous = current
    return dict(columns=["from_exclusive_s","through_s","available_s",*sections],
                rows=[[max(0,t-period),t,t+lag,*[sum(flows[k,s] for k in range(max(1,t-period+1),t+1))
                                                for s in sections]] for t in sorted(times)])
