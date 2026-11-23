"""Sensitivity only: project already frozen anonymous queue forecasts onto nonnegative counts."""
import argparse
from pathlib import Path

import numpy as np

from audit_paper_b_residual_predictions import compare
from build_paper_b_residual_bank import publish
from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT, sha
from paper_b_residual_search import _posterior_output
from run_paper_b_residual_boundary import CONFIG, frozen_kernel
from score_paper_b_residual_validation import require, verify_hash


def project(margin, limit):
    return max(-limit, margin)


def freeze(spec):
    out = ROOT/spec["output"]
    raw_seal = load(out/"forecast_seal.json")
    verify_hash(out/"predictions.json",raw_seal["predictions_sha256"])
    seal_path = out/"projection_seal.json"
    if not seal_path.exists():
        require(not any((out/name).exists() for name in ("verified_cells.json","result.json")), "Held-out output already scored")
        require(not list(Path(spec["database_root"]).glob("*/replay_verification.json")), "Held-out replay already reopened")
    predictions = load(out/"predictions.json")
    parent = load(ROOT/spec["parent_config"])
    folder = ROOT/parent["output"]
    decisions = [r for r in load(folder/"decisions.json") if
                 (r["panel"],r["method"],r["budget_name"])==("mechanism","residual","primary")]
    require(len(decisions)==1, "No unique parent trace")
    trace_path = folder/decisions[0]["trace"]
    verify_hash(trace_path,raw_seal["parent_trace"])
    trace = load(trace_path)["search"]
    design = load(ROOT/parent["bank"]/"design.json")
    original = raw_seal["kernel_scaling_worlds"]
    new = list(raw_seal["worlds"])
    old_trend = load(folder/"physical.json")["cells"]
    settings = trace["settings"]
    kernel = frozen_kernel([design["worlds"][w] for w in original], list(raw_seal["worlds"].values()),settings["length_scale"])
    limit = parent["risk"]["queue_limit_people"]
    values = {method:{w:{} for w in new} for method in predictions}
    for method, forecast in predictions.items():
        for a in design["actions"]:
            idx = [i for i,w in enumerate(original) if a in trace["cells"][w]]
            measured = [trace["cells"][original[i]][a] for i in idx]
            for j in (0,1):
                if method != "coarse":
                    trend = ([old_trend[w][a]["g"][j] for w in original] +
                             [predictions["coarse"][w][a]["g"][j] for w in new]) if method=="residual" else np.zeros(len(kernel))
                    mu, _, hi, _, _ = _posterior_output(kernel,idx,[v["g"][j] for v in measured],
                        [v["g_se"][j] for v in measured],trend,settings["g_prior_sd"],settings["beta"])
                for i,w in enumerate(new,start=len(original)):
                    g = forecast[w][a]["g"][j]
                    upper = None if method=="coarse" else float(hi[i])
                    if method != "coarse":
                        require(np.isclose(float(mu[i]),g,atol=1e-7), "Projected source forecast changed")
                    cell = values[method][w].setdefault(a,[])
                    cell.append(dict(raw_g=g,projected_g=project(g,limit),raw_ucb=upper,
                                     projected_ucb=None if upper is None else project(upper,limit)))
    publish(out/"projection_forecasts.json",values)
    publish(seal_path,dict(raw_forecast_seal=sha(out/"forecast_seal.json"), source=sha(Path(__file__)),
            projected=sha(out/"projection_forecasts.json"),queue_limit_people=limit,
            scope="Secondary mean and upper-bound sensitivity only; no decision or certificate uses projected values."))


def score(spec):
    out = ROOT/spec["output"]
    seal=load(out/"projection_seal.json")
    verify_hash(out/"projection_forecasts.json",seal["projected"])
    result=load(out/"result.json")
    require((out/"projection_seal.json").stat().st_mtime_ns<=(out/"result.json").stat().st_mtime_ns, "Late projection freeze")
    for seed in result["order_seeds"]:
        require((out/"projection_seal.json").stat().st_mtime_ns <=
                (Path(spec["database_root"])/str(seed)/"replay_verification.json").stat().st_mtime_ns,
                "Projection freeze postdates reopened future")
    metrics={}
    for method, worldset in load(out/"projection_forecasts.json").items():
        metrics[method]={}
        for j,side in enumerate(("g_A","g_B")):
            rows=[(result["heldout_mean"][w][a]["g"][j],v[j]) for w,cells in worldset.items() for a,v in cells.items()]
            region={}
            for key in ("raw_g","projected_g","raw_ucb","projected_ucb"):
                pairs=[(truth,pred[key]) for truth,pred in rows if pred[key] is not None]
                region[key]=compare(pairs,0,spec["near_redline_people"]) if pairs else None
            for val in ("g","ucb"):
                region["changed_"+val]=sum(pred["raw_"+val]!=pred["projected_"+val] for truth,pred in rows)
                require(all((pred["raw_"+val]>0)==(pred["projected_"+val]>0)
                        for truth,pred in rows if pred["raw_"+val] is not None), "Threshold sign changed")
            metrics[method][side]=region
    publish(out/"projection_result.json",dict(projection_seal=sha(out/"projection_seal.json"),reference=sha(out/"result.json"),
                                              metrics=metrics,scope=seal["scope"]))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase",choices=["freeze","score"])
    phase=p.parse_args().phase
    (freeze if phase=="freeze" else score)(load(CONFIG))
