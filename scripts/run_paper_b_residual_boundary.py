"""Freeze forecasts for a new anonymous threshold grid, simulate three fresh orders and score."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import mean

import numpy as np

from audit_paper_b_residual_predictions import compare
from build_paper_b_residual_bank import measure, publish
from experiment_paper_b_baselines import load
from paper_b_physical_queue import predict_queue
from paper_b_pilot import ROOT, sha
from paper_b_residual_search import _posterior_output
from run_paper_b_advance_commitments import native, sources
from score_paper_b_residual_validation import require, verify_hash


CONFIG = ROOT / "config/paper_b_residual_boundary.json"


def grid(spec):
    return {f"w{i+1:02d}_{d:02d}": dict(rates=row["rates"], dwell_s=d)
            for i, row in enumerate(spec["rates_and_dwells"]) for d in row["dwells"]}


def frozen_kernel(original, targets, length_scale):
    """Feature scaling must equal the signed ten-world fit, even for out-of-range targets."""
    x = np.array([[*s["rates"], s["dwell_s"]] for s in original + targets], dtype=float)
    lower = x[:len(original)].min(axis=0)
    extent = np.ptp(x[:len(original)], axis=0)
    scaled = (x - lower) / np.where(extent > 0, extent, 1)
    distances = np.sum((scaled[:, None, :] - scaled[None, :, :])**2, axis=2)
    return np.exp(-distances / (2*length_scale**2))


def forecasts(old, old_names, new, actions, search, physics, config, terminal):
    names = old_names + list(new)
    cfg = dict(config, world_requests_per_s={w: p["rates"] for w,p in new.items()},
               remaining_dwell_s={w: p["dwell_s"] for w,p in new.items()})
    physical = dict(physics)
    for w in new:
        physical[w] = {}
        for a in actions:
            value = predict_queue(cfg, w, a)
            physical[w][a] = dict(g=value["g"], J=value["J"] + terminal*value["pending"])
    settings = search["settings"]
    kernel = frozen_kernel([old[w] for w in old_names], list(new.values()), settings["length_scale"])
    result = {m: {w: {} for w in new} for m in ("coarse", "residual", "blackbox_same_work")}
    for a in actions:
        idx = [i for i,w in enumerate(old_names) if a in search["cells"][w]]
        measured = [search["cells"][old_names[i]][a] for i in idx]
        for field, channel in (("g",0), ("g",1), ("dJ",None)):
            reference = ([physical[w][a]["g"][channel] for w in names] if field == "g" else
                         [physical[w][a]["J"]-physical[w][actions[0]]["J"] for w in names])
            def obs(key):
                return [c[key] if channel is None else c[key][channel] for c in measured]
            for method in result:
                if method == "coarse" or (field == "dJ" and a == actions[0]):
                    values = reference
                else:
                    trend = reference if method == "residual" else np.zeros(len(names))
                    values = _posterior_output(kernel, idx, obs(field), obs(field+"_se"), trend,
                                               settings[field+"_prior_sd"], settings["beta"])[0]
                for i,w in enumerate(names):
                    if i < len(old_names):
                        if method == "residual":
                            signed = search["posterior"][w][a][field]
                            signed = signed if channel is None else signed[channel]
                            require(np.isclose(values[i],signed,atol=1e-7), "Parent signed posterior does not reproduce")
                        continue
                    cell = result[method][w].setdefault(a, {"g": [None,None]})
                    if field == "g":
                        cell["g"][channel] = float(values[i])
                    else:
                        cell["dJ"] = float(values[i])
    return result


def register(spec):
    out = ROOT / spec["output"]
    parent = load(ROOT / spec["parent_config"])
    folder = ROOT / parent["output"]
    bank = ROOT / parent["bank"]
    seal = load(folder/"decision_seal.json")
    verify_hash(bank/"design.json", seal["inputs"][(bank/"design.json").relative_to(ROOT).as_posix()])
    for key in ("decisions", "physical"):
        verify_hash(folder/(key+".json"), seal[key])
    design = load(bank/"design.json")
    rows = [r for r in load(folder/"decisions.json") if (r["panel"],r["budget_name"],r["method"]) ==
            ("mechanism","primary","residual")]
    require(len(rows)==1, "Missing unique signed parent fit")
    row = rows[0]
    verify_hash(folder/row["trace"],seal["traces"][row["trace"]])
    search = load(folder/row["trace"])["search"]
    new = grid(spec)
    old_features = {(tuple(w["rates"]),w["dwell_s"]) for w in design["worlds"].values()}
    new_features = {(tuple(w["rates"]),w["dwell_s"]) for w in new.values()}
    seeds = spec["postcutoff_order_seeds"]
    exclude = set(design["search_seeds"] + design["confirmation_seeds"] + [e["order"] for e in parent["prospective"]])
    require(len(new_features)==len(new)==10 and not old_features & new_features, "Duplicate scenario features")
    require(len(seeds)==len(set(seeds))==3 and not exclude.intersection(seeds), "Orders overlap")
    require(search["used"]==18 and set(row["worlds"])==set(design["worlds"]), "Unexpected parent fit")
    stamp = dict(worlds=new, actions=design["actions"], order_seeds=seeds, native_sources=sources(),
                 history_sha256=design["predecision_history_sha256"], parent_seal=sha(folder/"decision_seal.json"),
                 parent_trace=sha(folder/row["trace"]), registration=sha(CONFIG), parent_config=sha(ROOT/spec["parent_config"]),
                 forecast_source=sha(Path(__file__)), search_source=sha(ROOT/"scripts/paper_b_residual_search.py"),
                 physical_source=sha(ROOT/"scripts/paper_b_physical_queue.py"), kernel_scaling_worlds=row["worlds"],
                 parent_search_calls=search["used"], target=spec["target"])
    out.mkdir(exist_ok=True, parents=True)
    seal_path = out/"forecast_seal.json"
    if not seal_path.exists():
        require(not Path(spec["database_root"]).exists(), "New native runs predate the forecast seal")
    predictions = forecasts(design["worlds"],row["worlds"],new,design["actions"],search,
                            load(folder/"physical.json")["cells"],design["physical_config"],parent["loss"]["terminal_pending_s"])
    publish(out/"predictions.json",predictions)
    publish(seal_path,dict(stamp, predictions_sha256=sha(out/"predictions.json")))
    return design, parent, new


def batch_config(design, worlds, seed):
    return dict(design["physical_config"], postcutoff_order_seed=seed,
                world_requests_per_s={w:v["rates"] for w,v in worlds.items()},
                remaining_dwell_s={w:v["dwell_s"] for w,v in worlds.items()})


def run(spec, design, new):
    import msvcrt
    out = ROOT/spec["output"]
    root = Path(spec["database_root"])
    root.mkdir(parents=True,exist_ok=True)
    def batch(seed):
        folder = root / str(seed)
        cfg = batch_config(design,new,seed)
        require(native(folder,cfg)==design["predecision_history_sha256"], "Public history differs")
        require((out/"forecast_seal.json").stat().st_mtime_ns <= (folder/"effective_config.json").stat().st_mtime_ns,
                "Forecast freeze postdates new native output")
    with (out/"native.lock").open("a+b") as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        # Each runner buys at most two concurrent branches, so three order batches yield up to six.
        with ThreadPoolExecutor(max_workers=3) as workers:
            list(workers.map(batch,spec["postcutoff_order_seeds"]))


def score(spec, design, parent, new):
    out = ROOT/spec["output"]
    frozen = load(out/"forecast_seal.json")
    verify_hash(out/"predictions.json",frozen["predictions_sha256"])
    rows = []
    for i,seed in enumerate(frozen["order_seeds"]):
        folder = Path(spec["database_root"]) / str(seed)
        require((out/"forecast_seal.json").stat().st_mtime_ns <= (folder/"effective_config.json").stat().st_mtime_ns,
                "Native run predates forecast")
        rows.extend(measure(folder,batch_config(design,new,seed),"boundary",i,{"public":frozen["history_sha256"]},False))
    expected = {(w,a,s) for w in new for a in frozen["actions"] for s in frozen["order_seeds"]}
    indexed = {(r["world"],r["action"],r["order_seed"]):r for r in rows}
    require(set(indexed)==expected and len(rows)==len(expected)==90, "Missing, extra or duplicate native results")
    require(len({r["full_history_sha256"] for r in rows})==1,"Microscopic initial history drifted")
    publish(out/"verified_cells.json",rows)
    terminal = parent["loss"]["terminal_pending_s"]
    def cost(r):
        return r["J"]+terminal*r["pending_at_end"]
    actual = {w:{} for w in new}
    base = frozen["actions"][0]
    for w in new:
        for a in frozen["actions"]:
            rs = [indexed[w,a,s] for s in frozen["order_seeds"]]
            actual[w][a] = dict(g=[mean(r["g"][j] for r in rs) for j in (0,1)],
                                g_runs=[r["g"] for r in rs], dJ=mean(cost(r)-cost(indexed[w,base,r["order_seed"]]) for r in rs))
    metrics = {}
    near_cells = {}
    band = spec["near_redline_people"]
    for side, label in enumerate(("g_A","g_B")):
        near_cells[label] = [{"world":w,"action":a,"held_g":v["g"][side],"runs":[g[side] for g in v["g_runs"]]}
                             for w in new for a,v in actual[w].items() if abs(v["g"][side])<=band]
    for method, forecast in load(out/"predictions.json").items():
        scores = {}
        for j,label in enumerate(("g_A","g_B")):
            vals = [(v["g"][j],forecast[w][a]["g"][j]) for w in new for a,v in actual[w].items()]
            scores[label] = compare(vals,0,band)
        delta = [(v["dJ"],forecast[w][a]["dJ"]) for w in new for a,v in actual[w].items() if a!=base]
        tol = parent["loss"]["material_person_s"]
        scores["dJ"] = compare(delta,tol,0.1*tol)
        metrics[method] = scores
    publish(out/"result.json",dict(forecast_seal_sha256=sha(out/"forecast_seal.json"),
            cells_sha256=sha(out/"verified_cells.json"),native_branches=len(rows),minimum_population=min(r["minimum_population"] for r in rows),
            independent_predecision_histories=1,order_seeds=frozen["order_seeds"],heldout_mean=actual,
            reference_near_cells=near_cells,metrics=metrics,interpretation=spec["target"]))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase",choices=["freeze","simulate","score","all"])
    phase=p.parse_args().phase
    spec=load(CONFIG)
    design,parent,new=register(spec)
    if phase in ("simulate","all"):
        run(spec,design,new)
    if phase in ("score","all"):
        score(spec,design,parent,new)
