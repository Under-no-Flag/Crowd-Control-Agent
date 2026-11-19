"""Measure the best-case cost of the registered finite-pool stopping rule."""
import argparse
from collections import Counter
from pathlib import Path

from check_paper_b_baseline_t07 import sha
from decide_paper_b_multi_history import outcome_reader
from experiment_paper_b_baselines import load
from experiment_paper_b_native_action_budget import certificate
from paper_b_pilot import dump
from run_paper_b_t10_coverage import verify


def shortest_witness(worlds,actions,read):
    if not worlds:
        return dict(cells=0,feasible=[],state="empty",witness=[])
    all_cells={(w,a):read(w,a) for w in worlds for a in actions}
    feasible=[a for a in actions if all(max(all_cells[w,a]["g"])<=0 for w in worlds)]
    central=worlds[0]
    compulsory=[(w,actions[0]) for w in worlds]+[(central,a) for a in actions[1:]]
    cells=list(compulsory)
    if len(feasible)>=2:
        # The registered certificate only evaluates regret after exhaustive enumeration.
        cells+= [k for k in all_cells if k not in cells]
    else:
        for a in actions:
            if a in feasible:
                cells += [(w,a) for w in worlds if (w,a) not in cells]
            elif not any(act==a and max(all_cells[w,act]["g"])>0 for w,act in cells):
                cells.append(next((w,a) for w in worlds if max(all_cells[w,a]["g"])>0))
    seen={k:all_cells[k] for k in compulsory}
    for k in cells[len(compulsory):]:
        assert certificate(worlds,actions,seen)[0]=="undecided"
        seen[k]=all_cells[k]
    state,action=certificate(worlds,actions,seen)
    assert (state,action)==certificate(worlds,actions,all_cells) and len(seen)==len(cells)
    return dict(cells=len(cells),compulsory=len(compulsory),feasible=feasible,state=state,
                witness=[[h,s,a] for (h,s),a in cells])


def diagnose(out):
    _,old,reg,_=verify(out)
    templates={f.stem:load(f) for f in (old/"templates").glob("*.json")}
    read=outcome_reader(templates,reg)
    panel=[]
    for split in ("calibration","evaluation"):
        rows=load(out/(split+"_decisions.json"))
        for r in rows:
            if r["method"]!="stratified" or r["budget"]!=14:
                continue
            lo,mid,hi=r["splits"]
            worlds=[(h,s) for s in (mid,lo,hi) for h in r["sources"]]
            info=shortest_witness(worlds,reg["actions"],read)
            panel.append(dict(event=r["event"],split=split,**info))
    summary=[]
    for split in ("calibration","evaluation"):
        rows=[r for r in panel if r["split"]==split]
        summary.append(dict(split=split,events=len(rows),empty=sum(r["state"]=="empty" for r in rows),
            no_common=sum(r["state"]=="no_common" for r in rows),feasible=sum(bool(r["feasible"]) for r in rows),
            possible_at_14=sum(bool(r["feasible"]) and r["cells"]<=14 for r in rows),
            min_queries_when_feasible=dict(Counter(r["cells"] for r in rows if r["feasible"]))))
    dump(out/"certificate_costs.json",dict(analysis_code=sha(Path(__file__)),events=panel,summary=summary))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    diagnose(parser.parse_args().out.resolve())
