"""Complete the L3 service factorial using the original native project and unchanged SDK."""
import csv
import shutil
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from check_paper_b_residual_l3 import public_decisions
from paper_b_pilot import ROOT, sha
from run_paper_b_bund_direction import load, run_one
from run_paper_b_l3_shared_service import unchanged


SPEC = ROOT / "config/paper_b_l3_service_factorial.json"


def register():
    cfg = load(SPEC)
    dwell, timing, out = [ROOT / cfg[k] for k in ("dwell_panel","timing_panel","out")]
    parent = load(ROOT/"config/paper_b_l3_dwell_action_cross.json")
    histories = load(ROOT/parent["histories"])
    seal = {k.replace(chr(92),"/"):v for k,v in load(dwell/"seal.json").items()}
    public = public_decisions(parent,histories,dwell,seal)
    out.mkdir(parents=True,exist_ok=True)
    unchanged(out/"public.json",public)
    sources = [SPEC,Path(__file__),out/"public.json",dwell/"verification.json",timing/"verification.json",
               ROOT/"scripts/paper_b_bund_direction_sdk.py"]
    for panel in (dwell,timing):
        for name,digest in load(panel/"verification.json")["files"].items():
            if sha(panel/name)!=digest:
                raise ValueError(f"Changed parent archive {name}")
    tasks=[]
    for h in public["histories"]:
        seed = h["seed"]
        base = timing/"native"/seed
        delayed = dwell/"native"/seed/"remaining_dwell"
        model = load(base/"effective_config.json")
        model["remaining_dwell_at_cutoff_s"]=load(delayed/"effective_config.json")["remaining_dwell_at_cutoff_s"]
        folder=Path(cfg["native"])/seed
        for rel in ("geometry/visitors.json","geometry/behavior_layout.json","source_snapshot/paper_b_bund_direction_sdk.py"):
            src=base/rel
            if sha(src)!=sha(delayed/rel):
                raise ValueError("Parent geometry, population or simulator differs")
            dest=folder/rel
            dest.parent.mkdir(parents=True,exist_ok=True)
            if not dest.exists():
                shutil.copyfile(src,dest)
            if sha(src)!=sha(dest):
                raise ValueError("Staged native input differs")
            sources.append(dest)
        unchanged(folder/"effective_config.json",model)
        sources.extend([folder/"effective_config.json", ROOT/model["source_project"]])
        for a in cfg["actions"]:
            target=folder/"reference"/a/"run_config.json"
            original=load(base/"reference"/a/"run_config.json")
            unchanged(target,dict(original,output_dir=str(target.parent)))
            sources.append(target)
            tasks.append((folder,target))
    unchanged(out/"registration.json",dict(config=cfg,horizon=parent["horizon"],band=parent["material"],
              switch=parent["switch_cost"],sources={str(p):sha(p) for p in set(sources)}))
    return cfg,out,tasks


def execute(task):
    folder,path=task
    if not (path.parent/"process_report.json").exists():
        run_one(folder,path)
    if load(path.parent/"process_report.json")["exit_code"] or not load(path.parent/"run_report.json")["success"]:
        raise ValueError(f"Unsuccessful replay {path}")


def read_cell(folder,reference,action,registered):
    rep=load(folder/"run_report.json")
    if not(rep["native_done"] and rep["success"] and not rep["issues"] and rep["observed_gate_violations"]==0
           and rep["history_sha256"]==load(reference/"run_report.json")["history_sha256"]
           and sha(folder/"trajectories.csv")==sha(reference/"trajectories.csv")):
        raise ValueError(f"Unmatched native branch {folder}")
    cfg=load(folder.parent.parent/"effective_config.json")
    cut=cfg["cutoff_s"]
    end=cut+registered["horizon"]
    with (folder/"frames.csv").open(newline="") as f:
        frames=[{k:int(v) for k,v in r.items()} for r in csv.DictReader(f) if cut<int(r["second"])<=end]
    if [r["second"] for r in frames]!=list(range(cut+1,end+1)):
        raise ValueError("Incomplete service window")
    for r in frames:
        if r["unfinished_first_trips"]!=sum(r[s+"_requests"]-r[s+"_arrivals"] for s in ("up","down")):
            raise ValueError("Broken service ledger")
    db=folder/"behavior.mmdb"
    with sqlite3.connect(db.resolve().as_uri()+"?mode=ro",uri=True) as con:
        minimum,n=con.execute("select min(PopulationCount),count(*) from Population").fetchone()
    if minimum<=5000 or n!=rep["final_second"]:
        raise ValueError("Native population/time gate failed")
    return dict(J=sum(r["unfinished_first_trips"] for r in frames)+2*registered["switch"]*int(action!="two_way"),
                minimum=minimum,pending=frames[-1]["unfinished_first_trips"],database=str(db),sha256=sha(db))


if __name__=="__main__":
    cfg,out,tasks=register()
    with ThreadPoolExecutor(max_workers=6) as pool:
        list(pool.map(execute,tasks))
