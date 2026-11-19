"""Predict using work simulations, then score sealed decisions in a separate process."""
import argparse
import csv
import hashlib
import json
import shutil
import sqlite3
from pathlib import Path

from build_paper_b_analytic_scenes import candidate_splits
from paper_b_baseline_decisions import decide
from paper_b_pilot import ROOT, dump


METHODS=("maintain","rule","point","mean","random","stratified","boundary")


def load(path):
    return json.loads(path.read_text(encoding="utf8"))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def decision_grid(task, pool, actions, query, rule, regions, arm):
    records=[]
    for method in METHODS:
        budgets=range(1,len(pool)+1) if method in ("random","stratified","boundary") else [len(pool)]
        for budget in budgets:
            result=decide(pool,actions,query,method,regions,budget,rule)
            records.append(dict(task=task,arm=arm,method=method,**result))
    return records


def analytic_predictions(bank):
    records=[]
    for folder in sorted((bank/"L0").glob("load_*")):
        public=load(folder/"public/observation_bundle.json")
        assert all(r["observed_at"]<=r["available_at"]<=public["issue_time"] for r in public["history"])
        splits=candidate_splits(public["history"])
        pool=[a for a,b in splits]
        n=sum(splits[0])
        controls=public["controls"]
        def query(a):
            out={}
            for name,(sa,sb) in controls.items():
                # Signed margins permit testing an average-constraint rule as well.
                g=[a-sa,n-a-sb]
                out[name]={"g":g,"J":sum(max(v,0) for v in g)}
            return out
        def run(task,worlds,regions,arm):
            return decision_grid(task,worlds,list(controls),query,"balanced",regions,arm)
        records+=run(folder.name,pool,[0,1],"full")
        records+=run(folder.name,pool,[0],"target_only")
        # A declared supplementary noiseless count band, available at the decision.
        # Emit every possible band; no hidden realization is read in prediction.
        for band in sorted({a//2 for a in pool}):
            task=f"{folder.name}_bin_{band}"
            compatible=[a for a in pool if a//2==band]
            records+=run(task,pool,[0,1],"coarse")
            records+=run(task,compatible,[0,1],"history_filtered")
    return records


def native_cell(branch, cfg, control, spec):
    run=load(branch/"native.json")
    assert run["success"] and run["min_active"]>5000
    assert load(branch/"process.json")["exit_code"]==0
    with (branch/"frames.csv").open() as f:
        rows=[{k:int(v) for k,v in row.items()} for row in csv.DictReader(f)]
    assert [r["second"] for r in rows]==list(range(cfg["cutoff_s"],cfg["cutoff_s"]+cfg["evaluation_s"]+1))
    rows=rows[1:]
    assert all([r["service_limit_a"],r["service_limit_b"]]==spec["controls"][control] for r in rows)
    peak=[max(r["q_"+s] for r in rows) for s in ("a","b")]
    pending=[r["requests_a"]+r["requests_b"]-r["completed_a"]-r["completed_b"] for r in rows]
    assert all(n==r["q_a"]+r["q_b"]+r["walking"]+r["approaching"] for n,r in zip(pending,rows))
    return {"g":[q-spec["max_queue_per_side_people"] for q in peak],"J":sum(pending)}


def native_pool(cfg):
    if cfg.get("remaining_dwell_s"):
        return sorted(cfg["world_requests_per_s"],key=cfg["remaining_dwell_s"].get)
    return sorted(cfg["world_requests_per_s"],key=lambda w:sum(cfg["world_requests_per_s"][w]))


def native_predictions(out,bank,spec):
    records=[]
    for level in spec["layers"]:
        layer=out/"work"/level
        cfg=load(layer/"effective_config.json")
        history=load(bank/level/"public/contract.json")
        with (bank/level/"public/O1_counts.csv").open() as f:
            obs=list(csv.DictReader(f))
        assert max(int(r["available_at_s"]) for r in obs)==history["issue_s"]==cfg["cutoff_s"]
        flow=[sum(int(r[k]) for r in obs) for k in ("negative_to_positive","positive_to_negative")]
        rule="baseline" if abs(flow[0]-flow[1])<=0.2*sum(flow) else ("allocate_a" if flow[0]>flow[1] else "allocate_b")
        assert load(layer/"public_history_certificate.json")["accepted"]
        def query(world):
            answer={}
            for a in spec["action_order"]:
                branch=layer/world/a
                answer[a]=native_cell(branch,cfg,a,spec)
            return answer
        for arm,regions in [("full",[0,1]),("target_only",[0])]:
            records+=decision_grid(level,native_pool(cfg),spec["action_order"],query,rule,regions,arm)
        if level=="L1":
            alternative=out/"prior"/level
            assert not load(alternative/"public_history_certificate.json")["accepted"]
            both=[(rate,w) for rate in ("alternative","matched") for w in native_pool(cfg)]
            def prior_query(pair):
                family,w=pair
                if family=="matched":
                    return query(w)
                alternative_cfg=load(alternative/"effective_config.json")
                return {a:native_cell(alternative/w/a,alternative_cfg,a,spec) for a in spec["action_order"]}
            result=decide(both,spec["action_order"],prior_query,"stratified",[0,1],len(both),rule)
            records.append(dict(task=level,arm="coarse_prior",method="stratified",**result))
    return records


def analytic_truth(bank,task):
    name,_,band=task.partition("_bin_")
    with (bank/"L0"/name/"evaluator/oracle.csv").open() as f:
        table={}
        for row in csv.DictReader(f):
            w=int(row["waiting_a"])
            if band and w//2!=int(band):
                continue
            table.setdefault(w,{})[row["control"]]={"valid":bool(int(row["feasible"])),
                "J":int(row["left_a"])+int(row["left_b"])}
    return table


def native_truth(out,spec,level):
    base=out/"evaluation"/level
    summary=load(base/"summary.json")
    cfg=load(base/"effective_config.json")
    truth={}
    work=load(out/"work"/level/"summary.json")
    expected={(r["world"],r["measure"]):r["full_history_sha256"] for r in work}
    for row in summary:
        w,a=row["world"],row["measure"]
        branch=base/w/a
        assert load(branch/"native.json")["full_history_sha256"]==expected[w,a]
        with (branch/"frames.csv").open() as f:
            rows=list(csv.DictReader(f))[1:]
        with sqlite3.connect((branch/"result.mmdb").as_uri()+"?mode=ro",uri=True) as db:
            states=dict(db.execute("SELECT EndState,count(*) FROM AgentInfo GROUP BY EndState"))
            min_pop,n=db.execute("SELECT min(PopulationCount),count(*) FROM Population").fetchone()
        assert n==cfg["cutoff_s"]+cfg["evaluation_s"] and min_pop>5000
        assert states=={0:int(rows[-1]["active"]),1:sum(int(rows[-1]["completed_"+s]) for s in ("a","b"))}
        assert load(branch/"process.json")["exit_code"]==0
        assert all([int(r["service_limit_a"]),int(r["service_limit_b"])]==spec["controls"][a] for r in rows)
        # Independent accounting identity for the evaluator's person-second loss.
        loss=sum(sum(int(r[k]) for k in ("approaching","walking","q_a","q_b")) for r in rows)
        peak=max(max(int(r["q_a"]),int(r["q_b"])) for r in rows)
        assert peak==row["peak_queue"]
        truth.setdefault(w,{})[a]={"valid":peak<=cfg["queue_limit_per_direction_people"],"J":loss,
                                  "peak":peak,"min_native":min_pop}
    return truth


def score(out,bank,spec,kind,predictions):
    tables={}
    scores=[]
    default="balanced" if kind=="analytic" else "baseline"
    delta=0 if kind=="analytic" else spec["material_loss_person_s"]
    for r in predictions:
        task=r["task"]
        if task not in tables:
            tables[task]=analytic_truth(bank,task) if kind=="analytic" else native_truth(out,spec,task)
        table=tables[task]
        action=r["action"] or default
        selected=[row[action] for row in table.values()]
        changes=[row[action]["J"]-row[default]["J"] for row in table.values()]
        count=len(selected)
        violations=sum(not c["valid"] for c in selected)
        material=sum(d>delta for d in changes)
        harmful=sum(not c["valid"] or d>delta for c,d in zip(selected,changes))
        scores.append(dict(task=task,arm=r["arm"],method=r["method"],budget=r["world_budget"],state=r["state"],
                           action=r["action"],direct=int(r["action"] is not None),branch_queries=r["branch_queries"],
                           worlds=count,harm_given_direct=harmful/count if r["action"] else None,
                           executed_violation=violations/count,executed_material_worsening=material/count,
                           executed_mean_delta_J=sum(changes)/count,executed_mean_J=sum(c["J"] for c in selected)/count))
    if kind=="analytic":
        for r in predictions:
            if r["method"] not in ("random","stratified","boundary") or r["arm"]!="full":
                continue
            table=tables[r["task"]]
            if r["world_budget"]==len(table):
                expected=load(bank/"L0"/r["task"]/"evaluator/checks.json")
                assert r["state"]==expected["classification"]
                assert not r["action"] or r["action"] in expected["common_actions"]
    return scores,tables


def main(out,kind,phase):
    spec=load(out/"registration.json")
    bank=ROOT/spec["scene_bank"]
    dest=out/"decisions"/kind
    pred=dest/"predictions.json"
    seal=dest/"seal.json"
    if phase=="predict":
        dest.mkdir(parents=True,exist_ok=False)
        data=analytic_predictions(bank) if kind=="analytic" else native_predictions(out,bank,spec)
        dump(pred,data)
        dump(seal,{"sha256":digest(pred),"registration_sha256":digest(out/"registration.json"),
                   "code_sha256":{name:digest(ROOT/"scripts"/name) for name in
                   ["paper_b_baseline_decisions.py","experiment_paper_b_baselines.py"]}})
        snap=dest/"source_snapshot"
        snap.mkdir()
        for name in load(seal)["code_sha256"]:
            shutil.copyfile(ROOT/"scripts"/name,snap/name)
    else:
        seal_data=load(seal)
        assert digest(pred)==seal_data["sha256"] and digest(out/"registration.json")==seal_data["registration_sha256"]
        scores,tables=score(out,bank,spec,kind,load(pred))
        with (dest/"scores.csv").open("x",newline="",encoding="utf8") as f:
            writer=csv.DictWriter(f,fieldnames=list(scores[0]))
            writer.writeheader()
            writer.writerows(scores)
        dump(dest/"evaluator_cells.json",tables)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path)
    p.add_argument("kind",choices=["analytic","native"])
    p.add_argument("phase",choices=["predict","score"])
    args=p.parse_args()
    main(args.output.resolve(),args.kind,args.phase)
