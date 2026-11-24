"""Frozen public decisions, native budget receipts and holdout scoring for the L3 research endpoint."""
import argparse
import csv
import json
import os
import sqlite3
import subprocess
from pathlib import Path
from statistics import mean

from decide_paper_b_branch_families import receipts
from paper_b_pilot import CONSOLE,ROOT,sha
from run_paper_b_bund_direction import load
from run_paper_b_l3_order_bank import SPEC,paths
from run_paper_b_l3_service_factorial import read_cell
from run_paper_b_l3_shared_service import unchanged
from run_paper_b_residual_validation import METHODS,run_policy
from score_paper_b_branch_families import assess_worlds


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
ARCHIVE=ROOT/load(WORK/"registration.json")["archive"]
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


def reference_prefix(h):
    if h==FULL["working_template"]:
        return ARCHIVE/h/"reference"/A[0]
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


class Bank:
    def __init__(self,rows):
        self.rows=rows
        self.seeds=sorted({i for w,a,i in rows})

    def query(self,w,a,i):
        c=self.rows[w,a,i]
        return dict(J=c["total_J"],g=c["g"])


def coarse():
    # Fit a per-second transfer fraction and a floor concentration factor only on disjoint development runs.
    h=FULL["coarse_calibration"]
    old={a:(ARCHIVE if a==A[0] else WORK)/h/"reference"/a for a in A}
    peak=occupancy(old.values(),"calibration")
    params={}
    for a,folder in old.items():
        cfg=load(folder.parent.parent/"effective_config.json")
        cut=cfg["cutoff_s"]
        with (folder/"frames.csv").open(newline="") as f:
            rows=[{k:int(v) for k,v in r.items()} for r in csv.DictReader(f) if cut<=int(r["second"])<=cut+FULL["horizon_s"]]
        rates=[]
        for side in ("up","down"):
            pending=sum(r[side+"_requests"]-r[side+"_arrivals"] for r in rows[:-1])
            rates.append((rows[-1][side+"_arrivals"]-rows[0][side+"_arrivals"])/pending)
        concentration=[max(r[j]/max(1,r[j+2]) for r in peak[folder]) for j in (1,2)]
        params[a]=dict(rates=rates,concentration=concentration,source=sha(folder/"frames.csv"),database=sha(folder/"behavior.mmdb"))
    work=load(WORK/FULL["working_template"]/"effective_config.json")
    cut=work["cutoff_s"]
    results={}
    for w in W:
        results[w]={}
        for a in A:
            demand=[0,0]; started=[0,0]; completed=[0.,0.]
            observed=[0.,0.]; burden=0.
            for t in range(cut+FULL["horizon_s"]):
                dt=t-cut
                phase=a if 0<=dt<work["control_s"] else A[0]
                rates=[0,0]
                if 1<=t<=work["warmup_requests"]["duration_s"]:
                    rates=[work["warmup_requests"]["per_level_per_s"]]*2
                elif 0<=dt<2*work["request_block_s"]:
                    rates=[10,10] if w=="ready" else [12,8]
                    if dt>=work["request_block_s"]:
                        rates=rates[::-1]
                for j in range(2):
                    demand[j]+=rates[j]
                    if not (w=="both" and 0<=dt<30):
                        started[j]=demand[j]
                    completed[j]+=params[phase]["rates"][j]*(started[j]-completed[j])
                if dt>=0:
                    pending=sum(demand)-sum(completed)
                    burden+=pending
                    if (dt+1)%FULL["sample_step_s"]==0:
                        for j in range(2):
                            population=work["initial_per_level"]-completed[j]+completed[1-j]
                            observed[j]=max(observed[j],population*params[phase]["concentration"][j])
            J=burden+FULL["terminal_s"]*pending+2*FULL["switch_person_s"]*int(a!=A[0])
            results[w][a]=dict(g=[v-LIMIT for v in observed],J=J)
    return dict(calibration=params,grid=results)


def q1(table,worlds,method):
    if not worlds:
        return dict(menu=[],action=None)
    use=worlds[:1] if method=="point" else worlds
    menu=[]
    bounds={}
    for a in A:
        bound=max(table[w][a]["J"]-table[w][A[0]]["J"] for w in use)
        if method=="unpaired" and a!=A[0]:
            bound=max(table[w][a]["J"] for w in use)-min(table[w][A[0]]["J"] for w in use)
        bounds[a]=bound
        if bound<=BAND and all(max(table[w][a]["g"])<=0 for w in use):
            menu.append(a)
    def regret(a):
        return max(table[w][a]["J"]-min(table[w][b]["J"] for b in A if max(table[w][b]["g"])<=0) for w in use)
    return dict(menu=menu,action=min(menu,key=regret) if menu else None,bounds=bounds)


def freeze():
    OUT.mkdir(parents=True,exist_ok=True)
    source=[SPEC,ROOT/FULL["factorial"],ROOT/FULL["parent"],READER,Path(__file__),
            F/"registration.json",F/"public.json",D/"policies.json",ROOT/"scripts/run_paper_b_l3_order_bank.py",
            *(ROOT/"scripts"/s for s in ["paper_b_bund_direction_sdk.py","paper_b_certify_actions.py","run_paper_b_residual_validation.py","paper_b_residual_search.py"])]
    unchanged(OUT/"coarse.json",coarse())
    source.append(OUT/"coarse.json")
    unchanged(OUT/"design_seal.json", {str(p.resolve()):sha(p) for p in source})


def verify(file):
    for p,h in load(file).items():
        if sha(Path(p))!=h:
            raise ValueError("Frozen input changed: "+p)


def decide():
    verify(OUT/"design_seal.json")
    h=FULL["working_template"]
    tables={}
    for role in ("search","confirmation"):
        rows=collect(branches(role,h),h,role)
        unchanged(OUT/(role+".json"),[dict(world=w,action=a,replicate=i,**v) for (w,a,i),v in rows.items()])
        tables[role]=Bank(rows)
    bank,final=tables["search"],tables["confirmation"]
    design=dict(actions=A,worlds=dict(ready=dict(rates=[10,10],dwell_s=0),both=dict(rates=[12,8],dwell_s=30)))
    grid=load(OUT/"coarse.json")["grid"]
    proofs={w:{a:[dict(certified_overflow=False)]*2 for a in A} for w in W}
    risk=dict(PROTO["risk"],queue_limit_people=LIMIT)
    settings=dict(PROTO["search"],epsilon_loss=BAND,z=risk["z"]); settings.pop("method")
    table={w:{a:dict(J=mean(final.query(w,a,i)["J"] for i in final.seeds),
                     g=[mean(final.query(w,a,i)["g"][j] for i in final.seeds) for j in range(2)]) for a in A} for w in W}
    policies=[]; diagnostics=[]
    for p in load(D/"policies.json"):
        if p["method"]!="calibrated":
            continue
        worlds=W if h in p["pool"] else []
        for method in ("point","unpaired","paired"):
            diagnostics.append(dict(history=p["seed"],method=method,**q1(table,worlds,method)))
        for budget in PROTO["budgets"]:
            for m in METHODS:
                d,tr=run_policy(m,worlds,dict(booked=[8,8]),design,grid,proofs,bank,final,settings,budget,risk)
                count=receipts(tr,bank,final,budget,m in ("rule","point","mean","blackbox"))
                trace=OUT/"traces"/(p["seed"]+"_"+budget["name"]+"_"+m+".json")
                unchanged(trace,tr)
                policies.append(dict(history=p["seed"],method=m,budget=budget["name"],decision=d,calls=count,
                                     trace=str(trace),digest=sha(trace)))
    unchanged(OUT/"q1_decisions.json",diagnostics)
    unchanged(OUT/"decisions.json",policies)
    unchanged(OUT/"decision_seal.json",{str(p):sha(p) for p in (OUT/n for n in
              ("design_seal.json","decisions.json","q1_decisions.json","search.json","confirmation.json"))})


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("phase",choices=["freeze","decide"])
    args=parser.parse_args()
    (freeze if args.phase=="freeze" else decide)()
