"""Read the study's regional camera and both observation horizons from archived coordinates."""
import csv
import json
import math
import os
from collections import Counter, defaultdict
from pathlib import Path
import traceback

import massmotion_11_0 as mm


def measure(job, out):
    cfg = job["config"]
    cut = cfg["issue_s"]
    layout = json.loads(Path(job["layout"]).read_bytes())
    floors = defaultdict(list)
    for aid,frame,surface in json.loads((out/"archive_states.json").read_bytes())["floors"]:
        floors[frame].append((aid,surface))
    db = mm.Database.open(str(out/"waterfront.mmdb"))
    if db.get_frame_rate()!=1 or db.get_last_frame()<job["horizons"][-1]-1:
        raise ValueError("Incomplete native recovery window")
    spot = layout["portals"][job["panorama_portal"]]
    center = spot["position"]
    threshold = cfg["cell_m"]**2 * cfg["service_reference_people_per_m2"]
    surfaces, streak, maxima, windows = {}, {}, Counter(), {}
    with (out/"archive_counts.csv").open() as archive, (out/"panorama.csv").open("w",newline="") as stream:
        writer=csv.writer(stream)
        writer.writerow(["second","panorama","lower_landing","upper_landing"])
        for k,r in enumerate(csv.DictReader(archive)):
            t=k+1
            if int(r["second"])!=t:
                raise ValueError("Nonconsecutive archive")
            surfaces.update(floors[k])
            visible=0
            cells=Counter()
            for person in db.get_frame_data(k):
                floor=surfaces[person.get_agent_id()]
                point=person.get_position()
                x,z=point.get_x(),point.get_z()
                if t<=cut and floor==spot["floor"] and (x-center[0])**2+(z-center[2])**2<=job["radius_m"]**2:
                    visible+=1
                cells[floor,math.floor(x/cfg["cell_m"]),math.floor(z/cfg["cell_m"])]+=1
            if sum(cells.values())!=int(r["live"]) or max(cells.values(),default=0)!=int(r["peak_cell"]):
                raise ValueError("Replay and audited population or occupancy disagree")
            if t<=cut:
                if t%2==0 and t+job["lag_s"]<=cut:
                    writer.writerow([t,visible,r["lower_landing"],r["upper_landing"]])
            else:
                streak={key:streak.get(key,0)+1 for key,count in cells.items() if count>threshold}
                for key,length in streak.items():
                    region={"MainPlatform":"upper","LowerPromenade":"lower"}.get(key[0],"other")
                    maxima[region]=max(maxima[region],length)
            if t in job["horizons"]:
                windows[str(t)]={name:maxima[name] for name in ("upper","lower","other")}
    if len(windows)!=len(job["horizons"]):
        raise ValueError("Missing regional observation window")
    return {"success":True,"windows":windows}


path=Path(os.environ["BUND_PANORAMA_JOB"])
try:
    result=measure(json.loads(path.read_bytes()),path.parent)
except Exception:
    result={"success":False,"error":traceback.format_exc()}
(path.parent/"panorama_receipt.json").write_text(json.dumps(result,indent=2),encoding="utf8")
