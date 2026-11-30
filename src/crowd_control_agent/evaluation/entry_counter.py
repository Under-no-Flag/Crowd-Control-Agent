"""Reconstruct the scenic entrance counter from native birth frames at the entrance plaza."""
from bisect import bisect_left
from contextlib import closing
import sqlite3

from crowd_control_agent.provenance import read


def verified_entry_prefix(folder):
    fps = read(folder/"run_job.json")["config"]["fps"]
    with closing(sqlite3.connect((folder/"gorge.mmdb").resolve().as_uri()+"?mode=ro",uri=True)) as db:
        births = [int(r[0]) for r in db.execute("""
            WITH b AS (SELECT AgentID, MIN(FirstFrame) AS born FROM CurrentFloorStatesRTree GROUP BY AgentID)
            SELECT b.born FROM b JOIN CurrentFloorStatesRTree f ON f.AgentID=b.AgentID AND f.FirstFrame=b.born
            JOIN ObjectDB o ON o.ObjectID=f.CurrentFloor WHERE o.ObjectName='EntryPlaza' ORDER BY b.born
        """)]
    packets = [r for r in read(folder/"observations.json")["0"] if r[2]=="plaza_admitted"]
    if not packets or any(bisect_left(births,r[0]*fps)!=r[3] for r in packets):
        raise ValueError(f"Public entrance counter disagrees with native births at {folder}")
    return packets
