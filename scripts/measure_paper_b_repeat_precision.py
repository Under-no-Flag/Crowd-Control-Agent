"""Compare matched native micro-orders and estimate the variance of paired ratio contributions."""
import argparse
import math
from pathlib import Path
from statistics import mean, variance

from check_paper_b_baseline_t07 import sha
from experiment_paper_b_baselines import load
from paper_b_pilot import dump
from repeat_paper_b_multi_history import REG
from run_paper_b_multi_history import environment
from score_paper_b_advance_commitments import check_replays
from score_paper_b_calendar_bridge import branch_score


def score(out):
    spec,root,parent,reg=environment(out)
    ext=load(REG)
    seal=load(out/"repeat_seal.json")
    assert sha(REG)==seal["registration"] and sha(out/"decisions_seal.json")==seal["parent"]
    assert sha(Path(__file__).with_name("repeat_paper_b_multi_history.py"))==seal["runner"]
    primary=load(out/"reference_cells.json")
    assert sha(out/"reference_cells.json")==load(out/"audit.json")["outputs"]["reference_cells.json"]
    repeated={}
    changes=[]
    inventory=[]
    for h,order in zip(ext["micro_repeats"],ext["repeat_orders"],strict=True):
        d=root/"repeat"/h
        orig=root/"reference"/h
        cfg=load(d/"effective_config.json")
        assert cfg==dict(load(orig/"effective_config.json"),postcutoff_order_seed=order)
        assert check_replays(d)==check_replays(orig) and (out/"repeat_seal.json").stat().st_mtime_ns<=(d/"effective_config.json").stat().st_mtime_ns
        repeated[h]={}
        for w in ("low","high"):
            t={}
            for a in reg["actions"]:
                t[a]=branch_score(d/w/a,cfg,w,a)
                assert t[a]["database_sha256"]!=primary[h][w][a]["database_sha256"]
                inventory.append(dict(history=h,world=w,action=a,db=str(d/w/a/"result.mmdb"),sha256=t[a]["database_sha256"],minimum=t[a]["minimum_population"]))
            repeated[h][w]=t
            for a in reg["actions"]:
                v=primary[h][w]
                delta=v[a]["J"]-v["baseline"]["J"]
                second=t[a]["J"]-t["baseline"]["J"]
                bad1=max(v[a]["peaks"])>reg["queue_limit"]
                bad2=max(t[a]["peaks"])>reg["queue_limit"]
                changes.append(dict(history=h,world=w,action=a,delta_first=delta,delta_second=second,
                   constraint_flip=bad1!=bad2,harm_flip=(bad1 or delta>reg["material_person_s"])!=(bad2 or second>reg["material_person_s"])))
    designs=load(out/"private_design.json")
    strata={r["id"]:(r["envelope"],sum(r["rates"])) for r in designs}
    thresholds=load(out/"thresholds.json")
    selected=[r for r in load(out/"decisions.json") if r["arm"]=="all_strict" and r["budget"]==spec["primary_budget"]]
    precision=[]
    for cut in (thresholds["target"],"natural"):
        policies={}
        for method in ("boundary",*ext["comparators"]):
            act={r["history"]:r["action"] if cut=="natural" or r["quality"]<=cut else None for r in selected if r["method"]==method}
            direct=sum(a is not None for a in act.values())
            p=direct/len(act)
            def harmful(h,a,table):
                return mean(max(v[a]["peaks"])>reg["queue_limit"] or v[a]["J"]-v["baseline"]["J"]>reg["material_person_s"]
                            for v in table[h].values())
            first={h:harmful(h,a,primary) for h,a in act.items() if a is not None}
            risk=mean(first.values()) if first else None
            policies[method]=dict(act=act,coverage=p,risk=risk,
                 first={h:((first[h]-risk)/p if a else 0) for h,a in act.items()},
                 second={h:((harmful(h,act[h],repeated)-risk)/p if act[h] else 0) for h in repeated})
        for rival in ext["comparators"]:
            l,r=policies["boundary"],policies[rival]
            summary=dict(cutoff=cut,rival=rival,left_coverage=l["coverage"],right_coverage=r["coverage"],
                 decisions_differ=sum(l["act"][h]!=r["act"][h] for h in strata),
                 both_at_nominal=min(l["coverage"],r["coverage"])>=spec["target_coverage"])
            if None in (l["risk"],r["risk"]):
                precision.append(dict(**summary,reason="undefined_conditional_risk"))
                continue
            first={h:l["first"][h]-r["first"][h] for h in strata}
            second={h:l["second"][h]-r["second"][h] for h in repeated}
            # Two events in each of six fixed design strata; the repeated subset contains one of each.
            assert len(set(strata.values()))==6 and len(set(strata[h] for h in repeated))==6
            total=mean(variance(v for h,v in first.items() if strata[h]==s) for s in set(strata.values()))
            within=mean((second[h]-first[h])**2/2 for h in repeated)
            between=max(0,total-within)
            estimates=[]
            for nr in (1,2):
                var=between+within/nr
                for width in (.05,.10,.15):
                    count=math.ceil((1.96/width)**2*var/6)*6 if var>0 else None
                    estimates.append(dict(repeats=nr,half_width=width,balanced_design_events=count))
            precision.append(dict(**summary,empirical_risk_diff=l["risk"]-r["risk"],first_seed_stratified_var=total,
                within_seed_var=within,between_var_after_truncation=between,approximate_design=estimates))
    dump(out/"repeat_reference_cells.json",repeated)
    dump(out/"micro_changes.json",changes)
    dump(out/"precision.json",precision)
    dump(out/"repeat_inventory.json",inventory)
    dump(out/"repeat_audit.json",dict(paired_extra=len(inventory),distinct_histories=len(repeated),
         minimum=min(r["minimum"] for r in inventory),constraint_changed=sum(r["constraint_flip"] for r in changes),
         harm_changed=sum(r["harm_flip"] for r in changes),scorer=sha(Path(__file__)),outputs={
         n:sha(out/n) for n in ("repeat_reference_cells.json","micro_changes.json","precision.json","repeat_inventory.json")}))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    score(p.parse_args().out.resolve())
