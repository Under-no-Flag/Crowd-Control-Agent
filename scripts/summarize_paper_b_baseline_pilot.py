"""Summarize development evidence without pooling world branches as independent tasks."""
import argparse
import csv
import statistics
from pathlib import Path

from experiment_paper_b_baselines import digest, load, native_cell
from paper_b_pilot import dump


def regions(folder):
    with (folder/"region_counts.csv").open() as f:
        return {int(r["second"]):{k:int(r[k]) for k in ("receiver_b","buffer_b","central_aisle","buffer_a","receiver_a")}
                for r in csv.DictReader(f)}


def summarize(out):
    spec=load(out/"registration.json")
    costs=[]
    for split in ("work","evaluation","prior"):
        for layer in sorted((out/split).iterdir()):
            history=load(layer/"public_history_certificate.json")
            cfg=load(layer/"effective_config.json")
            assert history["accepted"]==(split!="prior")
            root_hash=load(layer/"manifest.json")["frozen_sha256"]
            assert all(digest(layer/file)==sha for file,sha in root_hash.items())
            for r in load(layer/"summary.json"):
                branch=layer/r["world"]/r["measure"]
                process=load(branch/"process.json")
                assert process["exit_code"]==0 and r["min_active"]>5000
                costs.append(dict(split=split,layer=layer.name,world=r["world"],action=r["measure"],
                     seed=cfg["seed"],order_seed=cfg.get("postcutoff_order_seed"),seconds=process["elapsed_s"],
                     minimum=r["min_active"],peak=r["peak_queue"],native_steps=r["final_second"]))
    with (out/"native_branch_costs.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=costs[0].keys())
        w.writeheader()
        w.writerows(costs)
    charged={(c["split"],c["layer"],c["world"],c["action"]):c for c in costs}
    by_method=[]
    for prediction in load(out/"decisions/native/predictions.json"):
        cells=[]
        for query in prediction["queries"]:
            family,world=query if isinstance(query,list) else ("matched",query)
            split="prior" if family=="alternative" else "work"
            cells.extend(charged[split,prediction["task"],world,a] for a in spec["action_order"])
        assert len(cells)==prediction["branch_queries"]
        by_method.append(dict(task=prediction["task"],arm=prediction["arm"],method=prediction["method"],
            world_budget=prediction["world_budget"],charged_branches=len(cells),
            measured_branch_s_sum=sum(c["seconds"] for c in cells),simulated_s_sum=sum(c["native_steps"] for c in cells)))
    with (out/"method_query_costs.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=by_method[0].keys())
        w.writeheader()
        w.writerows(by_method)
    shifts=[]
    layer=out/"evaluation/L2"
    cfg=load(layer/"effective_config.json")
    for world in cfg["world_requests_per_s"]:
        base=regions(layer/world/"baseline")
        for action in spec["action_order"]:
            this=regions(layer/world/action)
            times=range(cfg["cutoff_s"]+1,cfg["cutoff_s"]+cfg["evaluation_s"]+1)
            for region in this[cfg["cutoff_s"]]:
                changes=[this[t][region]-base[t][region] for t in times]
                shifts.append(dict(world=world,action=action,region=region,
                     signed_change_person_s=sum(changes),positive_change_person_s=sum(max(v,0) for v in changes),
                     maximum_concurrent_increase=max(0,max(changes))))
    with (out/"region_comparisons.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=shifts[0].keys())
        w.writeheader()
        w.writerows(shifts)
    reference=load(out/"decisions/native/evaluator_cells.json")
    admissibility=[]
    for layer in spec["layers"]:
        for arm in ("full","target_only","coarse_prior"):
            if arm=="coarse_prior" and layer!="L1":
                continue
            families=["work","prior"] if arm=="coarse_prior" else ["work"]
            for action in spec["action_order"]:
                accepted=True
                for family in families:
                    d=out/family/layer
                    cfg=load(d/"effective_config.json")
                    for world in cfg["world_requests_per_s"]:
                        g=native_cell(d/world/action,cfg,action,spec)["g"]
                        accepted &= (g[0] if arm=="target_only" else max(g))<=0
                flags=[v[action]["valid"] for v in reference[layer].values()]
                admissibility.append(dict(layer=layer,arm=arm,action=action,certified_by_work=int(accepted),
                    common_in_score_realization=int(all(flags)),violating_reference_worlds=flags.count(False),
                    reference_worlds=len(flags)))
    with (out/"admissible_actions.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=admissibility[0].keys())
        w.writeheader()
        w.writerows(admissibility)
    windows=[]
    for layer in spec["layers"]:
        d=out/"evaluation"/layer
        cfg=load(d/"effective_config.json")
        for world in cfg["world_requests_per_s"]:
            for action in spec["action_order"]:
                with (d/world/action/"frames.csv").open() as f:
                    frames=list(csv.DictReader(f))[1:]
                for limit in (60,100,140):
                    prefix=frames[:limit]
                    assert len(prefix)==limit
                    peaks=[max(int(r["q_"+side]) for r in prefix) for side in ("a","b")]
                    windows.append(dict(layer=layer,world=world,action=action,horizon=limit,peak_a=peaks[0],peak_b=peaks[1],
                                 exceeds=int(max(peaks)>cfg["queue_limit_per_direction_people"])))
    with (out/"window_checks.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=windows[0].keys())
        w.writeheader()
        w.writerows(windows)
    for kind in ("analytic","native"):
        d=out/"decisions"/kind
        assert digest(d/"predictions.json")==load(d/"seal.json")["sha256"]
    dump(out/"pilot_closeout.json",dict(split="development",formal_task_count=0,native_anonymous_branches=len(costs),
         lowest_active=min(c["minimum"] for c in costs),elapsed_branch_s_sum=sum(c["seconds"] for c in costs),
         median_branch_s=statistics.median(c["seconds"] for c in costs),region_rows=len(shifts),
         t07=load(out/"T07/paired_evidence.json"),score_hashes={k:digest(out/"decisions"/k/"scores.csv") for k in ("analytic","native")}))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    summarize(p.parse_args().out.resolve())
