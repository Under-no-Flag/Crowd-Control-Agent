"""Independent native checks, event-weighted harm, and matched-coverage scoring."""
import argparse
from collections import Counter
from itertools import product
from pathlib import Path
from statistics import mean

from check_paper_b_baseline_t07 import sha
from compare_paper_b_clustered_endpoints import paired
from decide_paper_b_multi_history import verify
from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT,dump
from probe_paper_b_history_transfer import features
from run_paper_b_multi_history import environment
from score_paper_b_advance_commitments import check_replays,work_oracle
from score_paper_b_calendar_bridge import branch_score


def score(out):
    spec,root,parent,reg=environment(out)
    verify(out)
    actions=reg["actions"]
    work={}
    bank={}
    inventory=[]
    def measure(directory,cfg,w,a):
        v=branch_score(directory/w/a,cfg,w,a)
        inventory.append(dict(db=str(directory/w/a/"result.mmdb"),sha256=v["database_sha256"],
              minimum=v["minimum_population"],native_seconds=load(directory/w/a/"native.json")["final_second"],
              elapsed=load(directory/w/a/"process.json")["elapsed_s"]))
        return v
    for f in sorted((out/"templates").glob("*.json")):
        k=f.stem
        t=load(f)
        d=Path(t["path"])
        assert check_replays(d)[1]==t["public"]
        assert features(d/"public_positions.csv.gz")==t["features"]
        bank[k]=t["features"]
        cfg=load(d/"effective_config.json")
        assert cfg["queue_limit_per_direction_people"]==reg["queue_limit"] and cfg["admission_capacity_per_s"]==load(ROOT/reg["base"])["admission_capacity_per_s"]
        for w in t["cells"]:
            for a in actions:
                assert sha(d/w/a/"frames.csv")==t["cells"][w][a]
            work[k,int(w)]={a:measure(d,cfg,w,a) for a in actions}
    widths=load(ROOT/spec["calibration"])["widths"]
    admissions=load(out/"admissions.json")
    admitted={(r["history"],r["arm"]):r for r in admissions}
    assert len(admitted)==spec["tasks"]*len(spec["arms"])
    evaluation={}
    for task in load(out/"private_design.json"):
        h=task["id"]
        p=load(out/"public"/(h+".json"))
        probe=root/"probe"/h
        test=root/"reference"/h
        assert (out/"decisions_seal.json").stat().st_mtime_ns<=(test/"effective_config.json").stat().st_mtime_ns
        ph=check_replays(probe)
        assert check_replays(test)==ph and p["history"]==ph[1]
        local=features(probe/"public_positions.csv.gz")
        assert p["features"]==local and p["available_at"]<=p["issue"]
        cfg=load(test/"effective_config.json")
        cfg0=load(probe/"effective_config.json")
        assert cfg0["history_rates_per_side"]==cfg["history_rates_per_side"]==[v for v in task["rates"] for _ in range(10)]
        assert cfg0["seed"]==cfg["seed"]==task["seed"] and cfg["postcutoff_order_seed"]==task["order"]
        lo,hi=p["booked"][0],p["total"]-p["booked"][1]
        assert cfg["world_requests_per_s"]=={"low":[lo,p["total"]-lo],"high":[hi,p["total"]-hi]}
        assert cfg["remaining_dwell_s"]==dict(zip(("low","high"),task["delays"]))
        assert cfg["queue_limit_per_direction_people"]==reg["queue_limit"] and cfg["evaluation_s"]==reg["window_s"]
        measure(probe,cfg0,"probe","baseline")
        evaluation[h]={w:{a:measure(test,cfg,w,a) for a in actions} for w in ("low","high")}
        ds={k:max(abs(x-y)/s for x,y,s in zip(local,v,widths)) for k,v in bank.items()}
        ordered=sorted(ds,key=lambda k:(ds[k],k))
        ok=[k for k in ordered if ds[k]<=1]
        for arm,expected in (("all_strict",ok),("single_strict",[k for k in ok if k=="original"]),
                ("nearest_strict",ok[:1]),("all_coarse",ordered)):
            assert admitted[h,arm]["work_histories"]==expected and admitted[h,arm]["distances"]==ds
    signed=load(out/"decisions.json")
    membership=[]
    ambiguity=[]
    for (h,arm),r in admitted.items():
        worlds={(k,s):work[k,s] for k in r["work_histories"] for s in r["splits"]}
        oracle=work_oracle(worlds,actions,reg["queue_limit"]) if worlds else None
        membership.append(dict(history=h,arm=arm,histories=len(r["work_histories"]),work_worlds=len(worlds),oracle=oracle))
        if arm=="all_strict":
            local=[]
            for k in r["work_histories"]:
                selected={s:work[k,s] for s in r["splits"]}
                options=[a for a in actions if all(max(v[a]["peaks"])<=reg["queue_limit"] for v in selected.values())]
                local.append(dict(history=k,feasible=options,choice=work_oracle(selected,actions,reg["queue_limit"])))
            common=[a for a in actions if local and all(a in z["feasible"] for z in local)]
            ambiguity.append(dict(event=h,individual=local,common=common,choice=oracle,
                        different_feasible_sets=len({tuple(z["feasible"]) for z in local})>1,
                        different_individual_choices=len({z["choice"] for z in local})>1,
                        joint_changes_nearest=bool(local) and local[0]["choice"]!=oracle))
        for d in [v for v in signed if (v["history"],v["arm"])==(h,arm)]:
            queries=[tuple(q) for q in d["queries"]]
            assert len(queries)==len(set(queries))<=d["budget"]
            assert all((k,s) in worlds and a in actions for k,s,a in queries)
            if d["method"] in ("random","stratified","live_first","boundary"):
                if d["state"]!="undecided":
                    assert d["action"]==oracle
                if d["budget"]==27:
                    assert d["state"]!="undecided"
    thresholds=load(out/"thresholds.json")
    by_key={(r["arm"],r["method"],r["budget"],r["history"]):r for r in signed}
    performance=[]
    curve=[]
    for arm,m,budget in product(spec["arms"],spec["methods"],spec["budget"]):
        for cut in thresholds["grid"]:
            events=[]
            for h,t in evaluation.items():
                primary=by_key[arm,m,budget,h]
                passes=cut=="natural" or (cut!="none" and primary["quality"]<=cut)
                a=primary["action"] if passes else None
                actual=a or actions[0]
                loss=[v[actual]["J"]-v[actions[0]]["J"] for v in t.values()]
                violation=[max(v[actual]["peaks"])>reg["queue_limit"] for v in t.values()]
                service=[d>reg["material_person_s"] for d in loss]
                events.append(dict(history=h,direct=a is not None,action=actual,harm=mean(x or y for x,y in zip(violation,service)),
                    violation=mean(violation),service_harm=mean(service),delta=mean(loss),cells=len(primary["queries"])))
            direct=[r for r in events if r["direct"]]
            curve.append(dict(arm=arm,method=m,budget=budget,threshold=cut,direct=len(direct),coverage=len(direct)/len(events),
                    conditional_harm=mean(r["harm"] for r in direct) if direct else None,
                    **{k:mean(r[k] for r in events) for k in ("violation","service_harm","delta","cells")}))
            if cut in ("natural",thresholds["target"]):
                performance.append(dict(arm=arm,method=m,budget=budget,threshold=cut,events=events))
    pairs=[]
    for arm in spec["arms"]:
        def entries(method):
            return [r for r in curve if (r["arm"],r["method"],r["budget"])==(arm,method,spec["primary_budget"]) and r["direct"]]
        for rival in ("stratified","live_first"):
            for l,r in product(entries("boundary"),entries(rival)):
                if l["direct"]==r["direct"]:
                    pairs.append(dict(arm=arm,rival=rival,n=l["direct"],l=l["threshold"],r=r["threshold"],
                         risk_diff=l["conditional_harm"]-r["conditional_harm"],delta_loss=l["delta"]-r["delta"]))
    paired_risk=[]
    for rival in ("stratified","live_first"):
        for cut in ("natural",thresholds["target"]):
            stats=[]
            for m in ("boundary",rival):
                v=next(r for r in performance if (r["arm"],r["method"],r["budget"],r["threshold"])==
                      ("all_strict",m,spec["primary_budget"],cut))
                stats.append({r["history"]:[1,int(r["direct"]),r["harm"] if r["direct"] else 0,r["delta"]] for r in v["events"]})
            paired_risk.append(dict(rival=rival,threshold=cut,**paired(*stats)))
    outputs={"inventory.json":inventory,"reference_cells.json":evaluation,"membership.json":membership,"risk_coverage.json":curve,
             "event_performance.json":performance,"matched.json":pairs,"paired.json":paired_risk,"ambiguity.json":ambiguity}
    for name,data in outputs.items():
        dump(out/name,data)
    assert len(inventory)==3*21+spec["tasks"]*7 and len({r["db"] for r in inventory})==len(inventory)
    dump(out/"audit.json",dict(histories=len(evaluation),new_native=len(inventory)-21,reused=21,
           minimum=min(r["minimum"] for r in inventory),new_minimum=min(r["minimum"] for r in inventory if root in Path(r["db"]).parents),
           primary_budget=spec["primary_budget"],target=spec["target_coverage"],decisions=sha(out/"decisions_seal.json"),
           outputs={n:sha(out/n) for n in outputs},scorer=sha(Path(__file__)),
           full_coverage_histogram=dict(Counter(r["histories"] for r in membership if r["arm"]=="all_strict"))))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    score(p.parse_args().out.resolve())
