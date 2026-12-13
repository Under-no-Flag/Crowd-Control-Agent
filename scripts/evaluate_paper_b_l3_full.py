"""Read frozen L3 inputs and extract native outcomes for holdout scoring."""
import json
import os
import sqlite3
import subprocess
from pathlib import Path

from paper_b_pilot import CONSOLE,ROOT,sha
from run_paper_b_bund_direction import load
from run_paper_b_l3_order_bank import SPEC,paths
from run_paper_b_l3_service_factorial import read_cell
from run_paper_b_l3_shared_service import unchanged


FULL,PANEL,OUT,RAW=paths()
D=ROOT/PANEL["dwell_panel"]
T=ROOT/PANEL["timing_panel"]
F=ROOT/PANEL["out"]
A=PANEL["actions"]
W=FULL["worlds"]
LIMIT=FULL["research_limit_people"]
BAND=FULL["material_person_s"]
READER=ROOT/"scripts/read_paper_b_l3_floor_peaks_sdk.py"
WORK=ROOT/FULL["work_panel"]
PROTO=load(ROOT/FULL["parent"])


def branches(role,h):
    orders=[FULL["reference_order"]] if role=="reference" else FULL[role+"_orders"]
    return {(w,a,i):RAW/role/h/str(o)/w/"reference"/a for i,o in enumerate(orders) for w in W for a in A}


def occupancy(folders,group):
    cache=OUT/"floor_peaks"
    cache.mkdir(parents=True,exist_ok=True)
    todo=[]
    outputs={}
    for f in dict.fromkeys(folders):
        cfg=load(f.parent.parent/"effective_config.json")
        db=f/"behavior.mmdb"
        digest=sha(db)
        output=cache/(digest+".json")
        # A post-step second t corresponds to archived coordinates at frame t-1.
        frames=list(range(cfg["cutoff_s"]+FULL["sample_step_s"]-1,cfg["cutoff_s"]+FULL["horizon_s"],FULL["sample_step_s"]))
        task=dict(database=str(db.resolve()),sha256=digest,frames=frames,cell_m=FULL["cell_m"],output=str(output))
        if not output.exists():
            changes=cache/(digest+"_floor_changes.json")
            with sqlite3.connect(db.resolve().as_uri()+"?mode=ro",uri=True) as conn:
                transitions=conn.execute("select AgentID,FirstFrame,CurrentFloor from CurrentFloorStatesRTree order by FirstFrame")
                changes.write_text(json.dumps([[int(v) for v in r] for r in transitions]),encoding="utf8")
            task["floor_changes"]=str(changes)
            todo.append(task)
        outputs[f]=(output,task)
    if todo:
        req=cache/(group+"_request.json")
        req.write_text(json.dumps(todo),encoding="utf8")
        with (cache/(group+".log")).open("wb") as log:
            subprocess.run([str(CONSOLE),"--project",str(CONSOLE.parent/"Examples/Journey_Simple.mm"),"--scriptfile",str(READER)],
                           env=dict(os.environ,L3_FLOOR_PEAK_TASK=str(req)),stdout=log,stderr=subprocess.STDOUT,check=True)
    result={}
    for f,(path,task) in outputs.items():
        v=load(path)
        if v["source"]!=task["sha256"] or v["cell_m"]!=task["cell_m"] or [r[0] for r in v["rows"]]!=task["frames"]:
            raise ValueError("Occupancy audit does not match the frozen frame grid")
        result[f]=v["rows"]
    return result


def work_archive():
    return ROOT/load(WORK/"registration.json")["archive"]


def reference_prefix(h):
    if h==FULL["working_template"]:
        return work_archive()/h/"reference"/A[0]
    return D/"native"/h/"ready"/"reference"/A[0]


def collect(mapping,h,group):
    peaks=occupancy(mapping.values(),group)
    cells={}
    for key,folder in mapping.items():
        c=read_cell(folder,reference_prefix(h),key[1],dict(horizon=FULL["horizon_s"],switch=FULL["switch_person_s"]))
        c["peaks"]=[max(r[j] for r in peaks[folder]) for j in (1,2)]
        c["total_J"]=c["J"]+FULL["terminal_s"]*c["pending"]
        c["g"]=[p-LIMIT for p in c["peaks"]]
        cells[key]=c
    return cells


def verify(file):
    for p,h in load(file).items():
        path = Path(p)
        if not path.is_file() or sha(path) != h:
            raise ValueError(f"Frozen input changed or missing: {p}; use the original code snapshot")
