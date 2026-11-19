"""Test whether prioritizing actions still potentially feasible explains the boundary result."""
import argparse
import csv
from pathlib import Path
from statistics import mean

from check_paper_b_baseline_t07 import sha
from decide_paper_b_advance_commitments import verify
from experiment_paper_b_baselines import load
from experiment_paper_b_native_action_budget import certificate
from paper_b_pilot import dump


def freeze(out):
    verify(out)
    reg=load(out/"registration.json")
    bank=Path(load(out/"design_seal.json")["database_root"])/"work"
    meter=load(out/"work_seal.json")
    rows=[]
    for primary in load(out/"decisions.json"):
        if primary["method"]!="stratified":
            continue
        actions=reg["actions"]
        worlds=primary["work_worlds"]
        cap=primary["budget"]
        seen={}
        def query(w,a):
            p=bank/str(w)/a/"frames.csv"
            assert sha(p)==meter[str(w)][a]
            with p.open() as f:
                raw=list(csv.DictReader(f))[1:]
            seen[w,a]=dict(g=[max(int(r["q_"+s]) for r in raw)-reg["queue_limit"] for s in ("a","b")],
                           J=sum(sum(int(r[k]) for k in ("approaching","walking","q_a","q_b")) for r in raw))
        for w,a in [tuple(k) for k in primary["queries"][:5]]:
            query(w,a)
        remaining=[(w,a) for a in actions[1:] for w in (worlds[0],worlds[2])]
        state,action=certificate(worlds,actions,seen)
        while state=="undecided" and len(seen)<cap:
            pool=[k for k in remaining if k not in seen]
            def already_failed(k):
                return any(max(v["g"])>0 for (_,a),v in seen.items() if a==k[1])
            query(*min(pool,key=already_failed))
            state,action=certificate(worlds,actions,seen)
        rows.append(dict(history=primary["history"],arm=primary["arm"],budget=cap,state=state,action=action,queries=list(seen)))
    file=out/"live_order.json"
    if file.exists():
        raise FileExistsError(file)
    dump(file,rows)
    dump(out/"live_order_seal.json",dict(decisions=sha(file),code=sha(Path(__file__)),parent=sha(out/"decision_seal.json")))


def score(out):
    assert load(out/"live_order_seal.json")==dict(decisions=sha(out/"live_order.json"),code=sha(Path(__file__)),
                                                parent=sha(out/"decision_seal.json"))
    reg=load(out/"registration.json")
    primary={(r["history"],r["arm"],r["budget"]):r for r in load(out/"decisions.json") if r["method"]=="boundary"}
    table=load(out/"reference_cells.json")
    groups=[]
    for arm in ("published","masked"):
        for cap in reg["budget"]:
            rows=[r for r in load(out/"live_order.json") if r["arm"]==arm and r["budget"]==cap]
            results=[]
            for r in rows:
                h=r["history"]
                other=primary[h,arm,cap]
                a=r["action"] or "baseline"
                t=list(table[h].values())
                d=[w[a]["J"]-w["baseline"]["J"] for w in t]
                harm=mean(max(w[a]["peaks"])>reg["queue_limit"] or loss>reg["material_person_s"] for w,loss in zip(t,d))
                results.append(dict(same_action=r["action"]==other["action"],same_queries=r["queries"]==other["queries"],
                                    direct=r["action"] is not None,harm=harm,loss=mean(d),cells=len(r["queries"])))
            direct=[r["harm"] for r in results if r["direct"]]
            groups.append(dict(arm=arm,cap=cap,same_decisions=sum(r["same_action"] for r in results),
                      same_query_order=sum(r["same_queries"] for r in results), mean_cells=mean(r["cells"] for r in results),
                      direct=len(direct),conditional_harm=mean(direct) if direct else None,loss=mean(r["loss"] for r in results)))
    dump(out/"live_order_results.json",groups)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase",choices=["freeze","score"])
    p.add_argument("out",type=Path)
    args=p.parse_args()
    {"freeze":freeze,"score":score}[args.phase](args.out.resolve())
