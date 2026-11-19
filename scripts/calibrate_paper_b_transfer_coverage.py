"""Fit a shared public-quality abstention rule and evaluate its achieved risk/coverage."""
import argparse
import math
import shutil
from pathlib import Path
from statistics import mean

from experiment_paper_b_baselines import digest,load
from experiment_paper_b_transfer_actions import predict
from paper_b_pilot import ROOT,dump


def quality(features,cal):
    return min(max(abs(x-c)/width for x,c,width in zip(features,center,cal["widths"]))
               for center in cal["centres"].values())


def fit(root):
    out=root/"coverage"
    cfg=load(ROOT/"config/paper_b_transfer_coverage.json")
    split=root/"registration.json"
    parent=load(split)
    archive=ROOT/parent["source"]
    transfer=archive/"history_transfer"
    reg=load(transfer/"registration.json")
    assert set(cfg["calibration_seeds"])==set(reg["calibration_seeds"])
    assert set(cfg["calibration_seeds"]).isdisjoint(reg["validation_seeds"])
    out.mkdir(exist_ok=False)
    dump(out/"registration.json",cfg)
    calibration=out/"calibration_work"
    public=calibration/"public"
    public.mkdir(parents=True)
    cal_file=root/"public/calibration.json"
    cal=load(cal_file)
    shutil.copyfile(cal_file,public/"calibration.json")
    shutil.copyfile(split,calibration/"registration.json")
    dump(calibration/"evaluation_design.json",{"scope":"predict only; no outcomes opened"})
    number=0
    for rate in parent["priors"]:
        for seed in cfg["calibration_seeds"]:
            number+=1
            shutil.copyfile(transfer/f"r{rate}_s{seed}"/"public_positions.csv.gz",public/f"history_{number}.csv.gz")
    predict(calibration)
    cal_rows=load(calibration/"predictions.json")
    check=load(root/"predictions.json")
    assert digest(root/"predictions.json")==load(root/"seal.json")["predictions"]
    rows=[]
    for budget in cfg["budgets"]:
        for method in parent["methods"]:
            def select(data):
                return [r for r in data if r["budget"]==budget and r["arm"]==cfg["arm"] and r["method"]==method]
            training=select(cal_rows)
            N=len(training)
            assert N==number
            direct=sorted(quality(r["features"],cal) for r in training if r["action"] is not None)
            need=math.ceil(cfg["nominal_target"]*N)
            threshold=direct[need-1] if len(direct)>=need else "natural"
            grid=["none",*sorted(set(quality(r["features"],cal) for r in training)),"natural"]
            for cutoff in grid:
                def gated(rs):
                    return {r["history"]:r["action"] if (cutoff=="natural" or
                            (cutoff!="none" and quality(r["features"],cal)<=cutoff)) else None for r in rs}
                applied=gated(training)
                rows.append(dict(method=method,budget=budget,cutoff=cutoff,chosen=cutoff==threshold,
                                 attained_in_calibration=len(direct)>=need,
                                 calibration_direct=sum(a is not None for a in applied.values()),
                                 calibration_tasks=N,actions=gated(select(check))))
    dump(out/"operating_decisions.json",rows)
    dump(out/"seal.json",dict(operating=digest(out/"operating_decisions.json"),parent=digest(root/"seal.json"),
                              gate=digest(out/"registration.json"),code=digest(Path(__file__))))


def score(root):
    out=root/"coverage"
    s=load(out/"seal.json")
    assert s==dict(operating=digest(out/"operating_decisions.json"),parent=digest(root/"seal.json"),
                   gate=digest(out/"registration.json"),code=digest(Path(__file__)))
    truth=load(root/"new_evaluator_cells.json")
    spec=load(ROOT/load(root/"registration.json")["source"]/"registration.json")
    design=load(root/"evaluation_design.json")
    clusters={r["id"]:r["seed"] for r in design["histories"]}
    results=[]
    for cell in load(out/"operating_decisions.json"):
        performance=[]
        for key,action in cell["actions"].items():
            table=truth[key]
            executed=action or spec["default_action"]
            d=[v[executed]["J"]-v[spec["default_action"]]["J"] for v in table.values()]
            v=[w[executed]["peak"]>spec["max_queue_per_side_people"] for w in table.values()]
            harm=mean(x or y>spec["material_loss_person_s"] for x,y in zip(v,d))
            performance.append(dict(cluster=clusters[key],direct=action is not None,harm=harm,violation=mean(v),delta=mean(d)))
        def summarize(data):
            direct=[r["harm"] for r in data if r["direct"]]
            return dict(n=len(data),direct=len(direct),risk=mean(direct) if direct else None,
                        all_violation=mean(r["violation"] for r in data),all_delta_J=mean(r["delta"] for r in data))
        results.append(dict(**{k:v for k,v in cell.items() if k!="actions"},**summarize(performance),
                            by_seed={seed:summarize([r for r in performance if r["cluster"]==seed])
                                     for seed in sorted(set(clusters.values()))}))
    dump(out/"curves.json",results)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase",choices=["fit","score"])
    p.add_argument("parent",type=Path)
    args=p.parse_args()
    {"fit":fit,"score":score}[args.phase](args.parent.resolve())
