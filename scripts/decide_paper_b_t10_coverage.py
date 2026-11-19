"""Calibrate on public histories and sign recommendations before native evaluation."""
import argparse
from pathlib import Path

from check_paper_b_baseline_t07 import sha
from decide_paper_b_multi_history import choose,order_templates,outcome_reader
from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT,dump
from run_paper_b_t10_coverage import verify


PRIMARY=("boundary","stratified")


def passes(quality, cut):
    return cut=="natural" or (cut!="none" and quality<=cut)


def predictions(out,split):
    spec,old,reg,_=verify(out)
    protocol=load(old/"registration.json")
    templates={f.stem:load(f) for f in (old/"templates").glob("*.json")}
    widths=load(ROOT/protocol["calibration"])["widths"]
    reader=outcome_reader(templates,reg)
    results=[]
    packets=sorted((out/"public"/split).glob("*.json"))
    assert len(packets)==len(spec["envelopes"])*2*spec["events_per_stratum"]
    for i,f in enumerate(packets):
        p=load(f)
        assert p["available_at"]<=p["issue"]==reg["cutoff_s"]
        distances,pool=order_templates(p["features"],templates,widths,"all_strict")
        lo,hi=p["booked"][0],p["total"]-p["booked"][1]
        splits=[lo,(lo+hi)//2,hi]
        for budget in protocol["budget"]:
            for method in protocol["methods"]:
                d=choose(method,pool,splits,reg["actions"],p["booked"],budget,reader,263950+i)
                results.append(dict(event=f.stem,method=method,budget=budget,sources=pool,splits=splits,
                    quality=min(distances.values()),**d))
    return results


def select_cuts(rows,grid,cap,target_count):
    by_method={}
    for m in PRIMARY:
        policies=[r for r in rows if (r["method"],r["budget"])==(m,cap)]
        counts={}
        for q in grid:
            n=sum(r["action"] is not None and passes(r["quality"],q) for r in policies)
            counts[n]=q
        by_method[m]=counts
    common=sorted(set.intersection(*(set(v) for v in by_method.values())))
    available=[n for n in common if 0<n<=target_count]
    count=max(available) if available else None
    return dict(reachable=by_method,common=common,nominal_count=target_count,selected_count=count,
                nominal_cuts=({m:by_method[m][target_count] for m in PRIMARY} if target_count in common else None),
                selected_cuts=({m:by_method[m][count] for m in PRIMARY} if count is not None else None))


def signature(out,split):
    names=["registration.json","seal.json","calibration_decisions.json","operating.json"]
    if split=="evaluation":
        names+=["calibration_seal.json","evaluation_decisions.json"]
    return dict(code=sha(Path(__file__)),files={n:sha(out/n) for n in names},
                packets={p.name:sha(p) for p in sorted((out/"public"/split).glob("*.json"))})


def verify_decisions(out):
    verify(out)
    assert load(out/"calibration_seal.json")==signature(out,"calibration")
    assert load(out/"evaluation_seal.json")==signature(out,"evaluation")


def run(out,split):
    _,old,_,_=verify(out)
    path=out/(split+"_decisions.json")
    if path.exists():
        raise FileExistsError(path)
    if split=="evaluation":
        assert load(out/"calibration_seal.json")==signature(out,"calibration")
    rows=predictions(out,split)
    if split=="calibration":
        old_cuts=load(old/"thresholds.json")
        grid=["none",*sorted({r["quality"] for r in rows}|{x for x in old_cuts["grid"] if isinstance(x,(int,float))}),"natural"]
        cfg=load(old/"registration.json")
        n=len({r["event"] for r in rows})
        cuts=select_cuts(rows,grid,cfg["primary_budget"],round(n*cfg["target_coverage"]))
        dump(out/"operating.json",dict(grid=grid,original=old_cuts["target"],**cuts))
    dump(path,rows)
    dump(out/(split+"_seal.json"),signature(out,split))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split",choices=("calibration","evaluation"))
    parser.add_argument("out",type=Path)
    args=parser.parse_args()
    run(args.out.resolve(),args.split)
