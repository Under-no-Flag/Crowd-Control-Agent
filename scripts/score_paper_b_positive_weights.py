"""Compare shared, strictly positive work weights with equal weights on T10."""
from itertools import product
from pathlib import Path

from analyze_paper_b_t10_weights import measure
from check_paper_b_baseline_t07 import sha
from decide_paper_b_multi_history import outcome_reader
from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT
from run_paper_b_screen_region_factorial import immutable
from run_paper_b_t10_coverage import verify


def main():
    spec = load(ROOT/"config/paper_b_t10_weight_sensitivity.json")
    source, out = (ROOT/spec[k] for k in ("source","output"))
    _, work, reg, _ = verify(source)
    templates = {p.stem:load(p) for p in (work/"templates").glob("*.json")}
    read = outcome_reader(templates,reg)
    decisions = [r for r in load(source/"evaluation_decisions.json") if r["method"]=="mean"]
    simplex = {(r["event"],r["budget"]):{x["action"] for x in r["possibilities"]}
               for r in load(out/"simplex.json")}
    # The grid is uniform in tenths, with at least one tenth on each split.
    weights = [w for w in product(range(1,9),repeat=3) if sum(w)==10]
    policies=[]
    for row in decisions:
        values={}
        for h,s,a in row["queries"]:
            c=read((h,s),a)
            values[h,s,a]=(*c["g"],c["J"])
        for triple in weights:
            eligible=[]
            if values:
                for a in reg["actions"]:
                    score=[sum(w*values[h,s,a][k] for w,s in zip(triple,row["splits"])
                               for h in row["sources"]) for k in range(3)]
                    if max(score[:2])<=0:
                        eligible.append((score[2],a))
            action=min(eligible,key=lambda pair:pair[0])[1] if eligible else None
            assert action in simplex[row["event"],row["budget"]]
            policies.append(dict(event=row["event"],budget=row["budget"],weights=list(triple),action=action))
    immutable(out/"positive_choices.json",policies)
    truth=load(source/"reference.json")
    comparison=[]
    default=reg["actions"][0]
    for budget in sorted({r["budget"] for r in decisions}):
        base={r["event"]:r["action"] for r in decisions if r["budget"]==budget}
        for w in weights:
            left={p["event"]:p["action"] for p in policies if p["budget"]==budget and tuple(p["weights"])==w}
            changed=[h for h,a in left.items() if (a or default)!=(base[h] or default)]
            comparison.append(dict(budget=budget,weights=list(w),changed=changed,**measure(left,base,truth,reg)))
    immutable(out/"positive_results.json",comparison)
    immutable(out/"positive_audit.json",dict(simplex=sha(out/"simplex.json"),code=sha(Path(__file__)),
                  decisions=sha(out/"positive_choices.json"),results=sha(out/"positive_results.json"),weight_vectors=len(weights)))


if __name__=="__main__":
    main()
