"""Read sampled maximum 5 m cell occupancy per floor, without storing cell locations."""
import collections
import json
import math
import os
import sqlite3
from pathlib import Path

import massmotion_11_0 as mm


def measure(task):
    path=Path(task["database"])
    with sqlite3.connect(path.as_uri()+"?mode=ro",uri=True) as conn:
        levels=[conn.execute("select ObjectID from ObjectDB where ObjectName=?",(name,)).fetchone()[0]
                for name in ("LowerPromenade","MainPlatform")]
        changes=json.loads(Path(task["floor_changes"]).read_text(encoding="utf8"))
        population=dict(conn.execute("select FrameNumber,PopulationCount from Population"))
    db=mm.Database.open(str(path))
    try:
        assert db.get_frame_rate()==1 and min(population.values())>5000
        current={}
        position=0
        rows=[]
        for frame in task["frames"]:
            while position<len(changes) and changes[position][1]<=frame:
                agent,_,level=changes[position]
                current[int(agent)]=int(level)
                position+=1
            bins=[collections.Counter(),collections.Counter()]
            people=db.get_frame_data(frame)
            assert len(people)==population[frame]
            for person in people:
                floor=current[person.get_agent_id()]
                if floor in levels:
                    p=person.get_position()
                    bins[levels.index(floor)][math.floor(p.get_x()/task["cell_m"]),math.floor(p.get_z()/task["cell_m"])]+=1
            rows.append([frame,*[max(c.values(),default=0) for c in bins],*[sum(c.values()) for c in bins]])
        return dict(rows=rows,minimum=min(population.values()))
    finally:
        db.close()


req=Path(os.environ["L3_FLOOR_PEAK_TASK"])
for entry in json.loads(req.read_text(encoding="utf8")):
    target=Path(entry["output"])
    data=measure(entry)
    temp=target.with_suffix(".partial")
    temp.write_text(json.dumps(dict(**data,source=entry["sha256"],cell_m=entry["cell_m"])),encoding="utf8")
    temp.replace(target)
