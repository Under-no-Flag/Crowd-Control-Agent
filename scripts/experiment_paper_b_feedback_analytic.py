"""Closed-loop, delayed-observation development check on anonymous queues."""
import argparse
import csv
from pathlib import Path

from experiment_paper_b_baselines import load
from paper_b_baseline_decisions import decide
from paper_b_pilot import ROOT,dump


def step(q,demand,capacity):
    available=[n+d for n,d in zip(q,demand)]
    served=[min(n,c) for n,c in zip(available,capacity)]
    result=[n-v for n,v in zip(available,served)]
    assert sum(q)+sum(demand)==sum(result)+sum(served)
    return result


def demand_at(pattern,t,steps):
    return pattern[min(len(pattern)-1,t*len(pattern)//steps)]


def reconstruct(cfg,visible,controls):
    result={}
    for w,pattern in cfg["work_patterns"].items():
        q=cfg["initial_queue"]
        path=[q]
        for t,a in enumerate(controls):
            q=step(q,demand_at(pattern,t,cfg["steps"]),cfg["actions"][a])
            path.append(q)
        if all(path[t]==v for t,v in visible):
            result[w]=q
    return result


def policy(cfg,t,visible,executed,current,method):
    default=cfg["empty_pool_default"]
    if method=="maintain":
        return default,0,"fixed"
    if method=="rule":
        a,b=visible[-1][1]
        return ("assist_a" if a>b else "assist_b" if b>a else default),0,"feedback"
    candidates=reconstruct(cfg,visible,executed)
    if not candidates:
        return default,0,"empty"
    def query(world):
        outcomes={}
        for a in cfg["actions"]:
            q=candidates[world]
            peak=[0,0]
            cost=cfg["switch_charge"]*int(a!=current)
            for k in range(t,min(cfg["steps"],t+1+cfg["forecast_steps"])):
                u=current if k==t else a
                q=step(q,demand_at(cfg["work_patterns"][world],k,cfg["steps"]),cfg["actions"][u])
                peak=[max(x,y) for x,y in zip(peak,q)]
                cost+=sum(q)
            outcomes[a]=dict(J=cost,g=[v-cfg["queue_limit"] for v in peak])
        return outcomes
    pool=list(candidates)
    # Stable public ordering is fixed in configuration. A full-pool budget checks
    # the equivalence of standard and adaptive rolling rules before budget cuts.
    r=decide(pool,list(cfg["actions"]),query,method,[0,1],
             min(cfg["world_budget_per_decision"],len(pool)),default)
    return r["action"] or default,r["branch_queries"],r["state"]


def run(out):
    reg=load(ROOT/"config/paper_b_baseline_feedback_analytic.json")
    dest=out/"feedback_analytic"
    dest.mkdir(exist_ok=False)
    dump(dest/"registration.json",reg)
    cfg={k:v for k,v in reg.items() if k!="score_patterns"}
    assert cfg["sensor_lag_steps"]==cfg["action_delay_steps"]==1
    audit=[]
    summary=[]
    for truth,pattern in reg["score_patterns"].items():
        for method in ("maintain","rule","point","stratified","boundary"):
            path=[cfg["initial_queue"]]
            controls=[]
            current=cfg["empty_pool_default"]
            switches=calls=empty=pending=0
            for t in range(cfg["steps"]):
                visible=list(enumerate(path[:max(1,t)]))
                assert visible[-1][0]==max(t-1,0)
                if t+1<cfg["steps"]:
                    new,n,state=policy(cfg,t,visible,controls,current,method)
                else:
                    new,n,state=current,0,"end"
                q=step(path[-1],demand_at(pattern,t,cfg["steps"]),cfg["actions"][current])
                path.append(q)
                controls.append(current)
                switches+=int(new!=current)
                calls+=n
                empty+=int(state=="empty")
                pending+=sum(q)
                audit.append(dict(reference=truth,method=method,step=t,latest_released_step=visible[-1][0],
                         visible_queue=visible[-1][1],executed=current,decision_for_next=new,reason=state,
                         charged_cells=n,private_queue_after=q))
                current=new
            peak=max(max(q) for q in path)
            summary.append(dict(reference=truth,method=method,peak=peak,exceeded=int(peak>cfg["queue_limit"]),
                     uncompleted_person_ticks=pending,switches=switches,total_loss=pending+cfg["switch_charge"]*switches,
                     query_cells=calls,empty_pool_decisions=empty))
    dump(dest/"evaluation_trace.json",audit)
    with (dest/"scores.csv").open("x",newline="") as f:
        w=csv.DictWriter(f,fieldnames=summary[0].keys())
        w.writeheader()
        w.writerows(summary)
    for truth in reg["score_patterns"]:
        rows=[r for r in audit if r["reference"]==truth]
        assert [r["executed"] for r in rows if r["method"]=="stratified"]==[
            r["executed"] for r in rows if r["method"]=="boundary"]


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path)
    run(p.parse_args().output.resolve())
