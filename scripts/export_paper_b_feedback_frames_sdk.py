"""Export only registered short windows from the archived trajectory of each executed policy."""
import csv
import json
import os
from pathlib import Path
import traceback
import massmotion_11_0 as mm

base=Path(os.environ["PAPER_B_FEEDBACK_WINDOWS"])
report={"success":False,"windows":[]}
try:
    for branch in json.loads((base/"sources.json").read_text(encoding="utf8")):
        db=mm.Database.open(branch["database"])
        try:
            for w in branch["windows"]:
                dest=Path(w["folder"])
                end=w["observed_end"]
                assert 1<=end-w["history_s"]-1 and end-1<=db.get_last_frame()
                with (dest/"trajectories.csv").open("w",newline="") as f:
                    writer=csv.writer(f)
                    writer.writerow(["time_s","agent_id","x_m","y_m","z_m"])
                    for t in range(end-w["history_s"]-1,end+1):
                        # SDK position frame zero is the state after the first native step.
                        agents=sorted(db.get_frame_data(t-1),key=lambda a:a.get_agent_id())
                        for a in agents:
                            p=a.get_position()
                            writer.writerow([t,a.get_agent_id(),p.get_x(),p.get_y(),p.get_z()])
                report["windows"].append(str(dest))
        finally:
            db.close()
    report["success"]=True
except Exception:
    report["error"]=traceback.format_exc()
(base/"archive_export.json").write_text(json.dumps(report),encoding="utf8")
