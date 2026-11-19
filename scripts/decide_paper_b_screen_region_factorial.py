"""Seal the two factorial contrasts and the matched-size diagnostic without reference outcomes."""
from itertools import combinations
from pathlib import Path

from check_paper_b_baseline_t07 import sha
from decide_paper_b_multi_history import choose,order_templates,outcome_reader
from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT
from run_paper_b_screen_region_factorial import context,immutable,register


def arms(order,strict,nearest):
    # Only the diagnostic learns K without learning the identities of the admitted histories.
    base=[("joint",strict),("coarse",order),("nearest",nearest)]
    for k,subset in enumerate(combinations(order,len(strict))):
        base.append(("size_"+str(k),list(subset)))
    return base


def region_reader(read,sides):
    def restricted(w,a):
        result=read(w,a)
        return dict(result,g=[result["g"][i] for i in sides])
    return restricted


def permissions(pool,splits,actions,read):
    if not pool:
        return dict.fromkeys(actions,"unknown")
    worst={a:max(max(read((h,s),a)["g"]) for h in pool for s in splits) for a in actions}
    return {a:"permit" if margin<=0 else "reject" for a,margin in worst.items()}


def signature(out):
    return dict(code=sha(Path(__file__)),design=sha(out/"design_seal.json"),
                decisions=sha(out/"policies.json"),claims=sha(out/"claims.json"),
                public={p.name:sha(p) for p in sorted((out/"public").glob("*.json"))})


def verify_decisions(out):
    assert load(out/"decision_seal.json")==signature(out)


def decide():
    cfg,work,library,reg,out,root=context()
    registered=register()
    names={h["id"] for h in registered}
    packets=sorted((out/"public").glob("*.json"))
    assert {f.stem for f in packets}==names
    templates={p.stem:load(p) for p in (work/"templates").glob("*.json")}
    widths=load(ROOT/library["calibration"])["widths"]
    fees=load(work/"probe_fees.json")
    order=cfg["order"]
    assert set(templates)==set(order)==set(fees)
    cell=reg["window_s"]+reg["cutoff_s"]
    read=outcome_reader(templates,reg)
    decisions=[]
    claims=[]
    for f in packets:
        h=f.stem
        public=load(f)
        assert public["available_at"]<=public["issue"]==reg["cutoff_s"]
        ds,passing=order_templates(public["features"],templates,widths,"all_strict")
        strict=[w for w in order if w in passing]
        nearest=sorted(strict,key=lambda w:(ds[w],order.index(w)))[:1]
        first=public["booked"][0]
        last=public["total"]-public["booked"][1]
        splits=[first,(first+last)//2,last]
        probe=root/"public"/h/"probe/baseline"
        event_s=load(probe/"native.json")["final_second"]
        event_wall=load(probe/"process.json")["elapsed_s"]
        limit=event_s+cfg["cell_allowance"]*cell
        for rule in ("maintain","rule"):
            policy=choose(rule,[],splits,reg["actions"],public["booked"],0,read,0)
            decisions.append(dict(event=h,arm=rule,region="both",pool=[],cap=0,spent=event_s,limit=limit,
                                  history_seconds=event_s,serial_native_s=event_wall,**policy))
        for arm,pool in arms(order,strict,nearest):
            screening_s=sum(v["seconds"] for v in fees.values()) if arm!="coarse" else 0
            screening_wall=sum(v["elapsed"] for v in fees.values()) if arm!="coarse" else 0
            cap=(limit-screening_s-event_s)//cell
            for region,sides in (("target",[0]),("both",[0,1])):
                lookup=region_reader(read,sides)
                policy=choose("stratified",pool,splits,reg["actions"],public["booked"],cap,lookup,0)
                spent=event_s+screening_s+cell*len(policy["queries"])
                assert spent<=limit and all(q[0] in pool and q[1] in splits for q in policy["queries"])
                decisions.append(dict(event=h,arm=arm,region=region,pool=pool,cap=cap,spent=spent,limit=limit,
                    history_seconds=screening_s+event_s,serial_native_s=event_wall+screening_wall+policy["elapsed"],**policy))
                # This separately metered full-library read cannot affect the action policy.
                full=permissions(pool,splits,reg["actions"],lookup)
                claims.append(dict(event=h,arm=arm,region=region,judgments=full,
                                   full_cells=len(pool)*len(splits)*len(reg["actions"])))
    immutable(out/"policies.json",decisions)
    immutable(out/"claims.json",claims)
    immutable(out/"decision_seal.json",signature(out))


if __name__=="__main__":
    decide()
