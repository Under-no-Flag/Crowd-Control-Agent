"""Open the native counterfactuals only after checking the event decisions and work budget."""
import argparse
from itertools import product
from pathlib import Path
from statistics import mean

from check_paper_b_baseline_t07 import sha
from compare_paper_b_clustered_endpoints import paired
from decide_paper_b_advance_commitments import verify
from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT, dump
from probe_paper_b_history_transfer import features
from score_paper_b_calendar_bridge import branch_score


def check_replays(directory):
    protocol=load(directory/"manifest.json")
    assert all(sha(directory/f)==digest for f,digest in protocol["frozen_sha256"].items())
    reports=load(directory/"summary.json")
    reopen=load(directory/"replay_verification.json")
    assert reopen["success"] and len(reopen["branches"])==len(reports)
    assert all(r["success"] and not r["issues"] for r in reports)
    hashes={r["full_history_sha256"] for r in reports}
    public={r["public_archive_sha256"] for r in reopen["branches"]}
    assert len(hashes)==len(public)==1
    return hashes.pop(),public.pop()


def work_oracle(table, actions, limit):
    feasible=[a for a in actions if all(max(t[a]["peaks"])<=limit for t in table.values())]
    if not feasible:
        return None
    best={w:min(v["J"] for v in t.values() if max(v["peaks"])<=limit) for w,t in table.items()}
    return min(feasible,key=lambda a:max(t[a]["J"]-best[w] for w,t in table.items()))


def score(out):
    verify(out)
    reg=load(out/"registration.json")
    native_root=Path(load(out/"design_seal.json")["database_root"])
    actions=reg["actions"]
    work=native_root/"work"
    check_replays(work)
    work_cfg=load(work/"effective_config.json")
    base=load(ROOT/reg["base"])
    assert sha(ROOT/reg["base"])==load(out/"design_seal.json")["base"]
    def verify_protocol(cfg):
        assert cfg["admission_capacity_per_s"]==base["admission_capacity_per_s"]
        assert cfg["queue_limit_per_direction_people"]==reg["queue_limit"]
        assert cfg["cutoff_s"]==reg["cutoff_s"] and cfg["evaluation_s"]==reg["window_s"]
        assert cfg["internal_request_window_s"]==100 and cfg["minimum_active_exclusive"]==5000
    verify_protocol(work_cfg)
    assert work_cfg["world_requests_per_s"]=={str(n):[n,reg["known_total_rate"]-n] for n in reg["work_a_rates"]}
    assert work_cfg["history_rates_per_side"]==[2]*80 and all(v==0 for v in work_cfg["remaining_dwell_s"].values())
    meter=load(out/"work_seal.json")
    work_table={}
    minimums=[]
    inventory=[]
    def measured(directory, cfg, world, action):
        result=branch_score(directory/world/action,cfg,world,action)
        minimums.append(result["minimum_population"])
        inventory.append(dict(path=(directory/world/action).relative_to(native_root).as_posix(),
            sha256=result["database_sha256"],minimum=result["minimum_population"],
            elapsed=load(directory/world/action/"process.json")["elapsed_s"]))
        return result
    for w in meter:
        assert all(sha(work/w/a/"frames.csv")==meter[w][a] for a in actions)
        work_table[int(w)]={a:measured(work,work_cfg,w,a) for a in actions}
    reference={}
    correspondence=[]
    work_features=features(work/"public_positions.csv.gz")
    widths=load(ROOT/reg["public_calibration"])["widths"]
    for index,task in enumerate(reg["tasks"]):
        h=task["id"]
        p=load(out/"public"/(h+".json"))
        directory=native_root/"reference"/h
        assert (out/"decision_seal.json").stat().st_mtime_ns<=(directory/"effective_config.json").stat().st_mtime_ns
        cfg=load(directory/"effective_config.json")
        verify_protocol(cfg)
        probe=native_root/"probe"/h
        probe_cfg=load(probe/"effective_config.json")
        probe_result=measured(probe,probe_cfg,"probe","baseline")
        assert probe_result["minimum_population"]>5000 and probe_cfg["evaluation_s"]==1
        assert check_replays(directory)==check_replays(probe)
        assert check_replays(probe)[1]==p["history_sha256"]
        local=features(probe/"public_positions.csv.gz")
        assert local==p["local_features"] and p["available_at"]<=p["issue_time"]==cfg["cutoff_s"]
        correspondence.append(dict(history=h,work_history_distance=max(abs(x-y)/s for x,y,s in zip(local,work_features,widths))))
        rates=cfg["world_requests_per_s"]
        lo,hi=p["confirmed_minimum_rates"]
        total=p["total_scheduled_rate"]
        assert rates=={"low":[lo,total-lo],"high":[total-hi,hi]}
        assert cfg["remaining_dwell_s"]==dict(zip(("low","high"),(4,16) if index<3 else (16,4)))
        assert cfg["history_rates_per_side"]==[n for n in task["history"] for _ in range(20)]
        assert cfg["seed"]==task["seed"] and cfg["postcutoff_order_seed"]==task["order"]
        reference[h]={w:{a:measured(directory,cfg,w,a) for a in actions} for w in rates}
    rows=[]
    for r in load(out/"decisions.json"):
        h,method,arm,cap=r["history"],r["method"],r["arm"],r["budget"]
        worlds=r["work_worlds"]
        queries=[tuple(q) for q in r["queries"]]
        assert len(set(queries))==len(queries)<=cap
        assert all(w in worlds and a in actions for w,a in queries)
        if method in ("stratified","random","boundary"):
            assert queries[:5]==[(w,actions[0]) for w in worlds]+[(worlds[1],a) for a in actions[1:]]
            oracle=work_oracle({w:work_table[w] for w in worlds},actions,reg["queue_limit"])
            if r["state"]!="undecided":
                assert r["action"]==oracle
            if cap==9:
                assert r["state"]!="undecided"
        for mode,field in (("natural","action"),("quality","quality_gated")):
            selected=r[field]
            executed=selected or actions[0]
            effects=[]
            for w,t in reference[h].items():
                delta=t[executed]["J"]-t[actions[0]]["J"]
                violation=max(t[executed]["peaks"])>reg["queue_limit"]
                effects.append(dict(world=w,delta=delta,violation=violation,
                    service_harm=delta>reg["material_person_s"],harm=violation or delta>reg["material_person_s"]))
            rows.append(dict(history=h,method=method,arm=arm,cap=cap,mode=mode,direct=selected is not None,
                 action=executed,queries=len(queries),work_elapsed=r["cost_s"],effects=effects,
                 **{k:mean(x[k] for x in effects) for k in ("delta","violation","service_harm","harm")}))
    groups=[]
    for arm,method,cap,mode in product(("masked","published"),reg["methods"],reg["budget"],("natural","quality")):
        group=[r for r in rows if (r["arm"],r["method"],r["cap"],r["mode"])==(arm,method,cap,mode)]
        assert len(group)==len(reference)
        direct=[r for r in group if r["direct"]]
        groups.append(dict(arm=arm,method=method,cap=cap,mode=mode,direct=len(direct),coverage=len(direct)/len(group),
            conditional_harm=mean(r["harm"] for r in direct) if direct else None,
            **{k:mean(r[k] for r in group) for k in ("delta","violation","service_harm","harm","queries","work_elapsed")}))
    paired_rows=[]
    for arm,cap,mode in product(("masked","published"),reg["budget"],("natural","quality")):
        sides=[]
        for method in ("boundary","stratified"):
            sides.append({r["history"]:[1,int(r["direct"]),r["harm"] if r["direct"] else 0,r["delta"]]
                          for r in rows if (r["method"],r["arm"],r["cap"],r["mode"])==(method,arm,cap,mode)})
        paired_rows.append(dict(arm=arm,cap=cap,mode=mode,**paired(*sides)))
    oracle_rows=[]
    for h,table in reference.items():
        for w,t in table.items():
            feasible=[a for a in actions if max(t[a]["peaks"])<=reg["queue_limit"]]
            best=min(feasible,key=lambda a:t[a]["J"]) if feasible else None
            oracle_rows.append(dict(history=h,world=w,best=best,default_feasible=actions[0] in feasible,
                best_minus_default=t[best]["J"]-t[actions[0]]["J"] if best else None))
    # Supplement: test the actual selected work replay against each public packet.
    # A match to a former calibration centre need not imply a match to this specific replay.
    matched={r["history"] for r in correspondence if r["work_history_distance"]<=1}
    strict=[]
    for arm,method in product(("masked","published"),reg["methods"]):
        direct=[]
        losses=[]
        violations=[]
        for r in rows:
            if (r["arm"],r["method"],r["cap"],r["mode"])!=(arm,method,reg["primary_budget"],"natural"):
                continue
            if r["history"] in matched and r["direct"]:
                direct.append(r["harm"])
                losses.append(r["delta"])
                violations.append(r["violation"])
            else:
                losses.append(0)
                violations.append(mean(max(w["baseline"]["peaks"])>reg["queue_limit"] for w in reference[r["history"]].values()))
        strict.append(dict(arm=arm,method=method,work_matches=sorted(matched),direct=len(direct),
                           conditional_harm=mean(direct) if direct else None, all_delta=mean(losses),
                           all_violation=mean(violations)))
    assert len(inventory)==63 and min(minimums)>5000
    outputs={"reference_cells.json":reference,"work_cells.json":work_table,"results.json":rows,"summary.json":groups,
             "paired.json":paired_rows,"oracle.json":oracle_rows,"observations.json":correspondence,"inventory.json":inventory,
             "actual_work_compatibility.json":strict}
    for name,value in outputs.items():
        dump(out/name,value)
    dump(out/"audit.json",dict(native_runs=len(inventory),work=21,probes=6,references=36,events=len(reference),
         minimum_population=min(minimums),scorer=sha(Path(__file__)),branch_scorer=sha(ROOT/"scripts/score_paper_b_calendar_bridge.py"),
         decisions=sha(out/"decision_seal.json"),outputs={name:sha(out/name) for name in outputs}))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    score(p.parse_args().out.resolve())
