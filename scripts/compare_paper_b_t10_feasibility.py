"""Check finite work-set conclusions against the two independent reference futures."""
import argparse
from collections import Counter
from pathlib import Path
from statistics import mean

from check_paper_b_baseline_t07 import sha
from decide_paper_b_multi_history import outcome_reader
from decide_paper_b_t10_coverage import passes
from paper_b_pilot import dump
from experiment_paper_b_baselines import load
from run_paper_b_t10_coverage import verify


def compare(out):
    _,old,reg,_=verify(out)
    truth=load(out/"reference.json")
    assert sha(out/"reference.json")==load(out/"audit.json")["outputs"]["reference"]
    templates={p.stem:load(p) for p in (old/"templates").glob("*.json")}
    read=outcome_reader(templates,reg)
    cells=[]
    events=[]
    private_best={}
    for r in load(out/"evaluation_decisions.json"):
        if (r["method"],r["budget"])!=("stratified",14):
            continue
        h=r["event"]
        work={k:{a:all(max(read((k,s),a)["g"])<=0 for s in r["splits"]) for a in reg["actions"]} for k in r["sources"]}
        disagreement=any(len({v[a] for v in work.values()})>1 for a in reg["actions"])
        menus={}
        for w,v in truth[h].items():
            menus[w]=[a for a in reg["actions"] if max(v[a]["peaks"])<=reg["queue_limit"]]
            private_best[h,w]=min((v[a]["J"] for a in menus[w]),default=None)
        joint=[a for a in reg["actions"] if all(a in menu for menu in menus.values())]
        costs={a:max(v[a]["J"]-private_best[h,w] for w,v in truth[h].items()) for a in joint}
        events.append(dict(event=h,sources=len(work),templates_disagree=disagreement,
                    private_feasible=menus,reference_common=joint,
                    reference_minimax=min(costs,key=costs.get) if costs else None,
                    reference_minimax_regret=min(costs.values()) if costs else None))
        for a in reg["actions"]:
            futures=list(truth[h].values())
            safe=[max(w[a]["peaks"])<=reg["queue_limit"] for w in futures]
            harms=[not good or w[a]["J"]-w[reg["actions"][0]]["J"]>reg["material_person_s"] for good,w in zip(safe,futures)]
            cells.append(dict(event=h,action=a,work_joint=all(v[a] for v in work.values()) if work else None,
                work_nearest=next(iter(work.values()))[a] if work else None,
                reference_both_pass=all(safe),reference_constraint_flip=safe[0]!=safe[1],
                reference_harm_flip=harms[0]!=harms[1]))
    tables={}
    for k in ("work_joint","work_nearest"):
        tables[k]=dict(Counter(("missing" if r[k] is None else "accept" if r[k] else "reject")+" / "+
            ("both_pass" if r["reference_both_pass"] else "violation") for r in cells))
    regret=[]
    signed=load(out/"evaluation_decisions.json")
    original=load(out/"operating.json")["original"]
    for cut in (original,"natural"):
        for method in {r["method"] for r in signed}:
            safe=[]
            unsafe=unavoidable=0
            for r in signed:
                if (r["method"],r["budget"])!=(method,14):
                    continue
                h=r["event"]
                act=(r["action"] if passes(r["quality"],cut) else None) or reg["actions"][0]
                for w,t in truth[h].items():
                    if private_best[h,w] is None:
                        unavoidable+=1
                    elif max(t[act]["peaks"])>reg["queue_limit"]:
                        unsafe+=1
                    else:
                        diff=t[act]["J"]-private_best[h,w]
                        assert diff>=0
                        safe.append(diff)
            assert len(safe)+unsafe+unavoidable==2*len(truth)
            regret.append(dict(cut=cut,method=method,acceptable=len(safe),unsafe_with_feasible_alternative=unsafe,
                     no_feasible_action=unavoidable,mean_regret_when_safe=mean(safe) if safe else None,
                     material_regret_when_safe=sum(v>reg["material_person_s"] for v in safe)))
    dump(out/"feasibility_check.json",dict(events=events,action_pairs=cells,tables=tables,
        regret=sorted(regret,key=lambda r:(str(r["cut"]),r["method"])),
        constraint_changes=sum(r["reference_constraint_flip"] for r in cells),harm_changes=sum(r["reference_harm_flip"] for r in cells)))


def compare_windows(out):
    _,_,reg,_=verify(out)
    rows=load(out/"window_cells.json")
    assert sha(out/"window_cells.json")==load(out/"clearance_audit.json")["outputs"]["window_cells"]
    completion=load(out/"completion_cells.json")
    assert sha(out/"completion_cells.json")==load(out/"completion_audit.json")["cells"]
    terminal={(r["event"],r["world"],r["action"]):r for r in completion}
    for (h,w,a),r in terminal.items():
        delta=r["J"]-terminal[h,w,"baseline"]["J"]
        rows.append(dict(event=h,world=w,action=a,t=900,violation=r["violation"],delta=delta,
                         harm=r["violation"] or delta>reg["material_person_s"]))
    events=sorted({r["event"] for r in rows})
    table={(r["event"],r["world"],r["action"],r["t"]):r for r in rows}
    horizons=sorted({r["t"] for r in rows})
    signed=[r for r in load(out/"evaluation_decisions.json") if r["event"] in events and r["budget"]==14]
    menus=[]
    policies=[]
    for t in horizons:
        for h in events:
            sets={w:[a for a in reg["actions"] if not table[h,w,a,t]["violation"]] for w in ("low","high")}
            menus.append(dict(event=h,t=t,worlds=sets,common=[a for a in reg["actions"] if all(a in menu for menu in sets.values())]))
        for cut in (load(out/"operating.json")["original"],"natural"):
            for m in sorted({r["method"] for r in signed}):
                selected={r["event"]:r["action"] if passes(r["quality"],cut) else None for r in signed if r["method"]==m}
                assert len(selected)==len(events)
                executed=[table[h,w,a or "baseline",t] for h,a in selected.items() for w in ("low","high")]
                policies.append(dict(method=m,t=t,cut=cut,events=len(selected),direct=sum(a is not None for a in selected.values()),
                    violations=sum(x["violation"] for x in executed),harmed=sum(x["harm"] for x in executed),
                    delta=mean(x["delta"] for x in executed)))
    dump(out/"window_decisions.json",dict(feasible=menus,policies=policies))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    p.add_argument("--windows",action="store_true")
    args=p.parse_args()
    (compare_windows if args.windows else compare)(args.out.resolve())
