"""Audit native histories and score the paired T10 coverage protocol on private outcomes."""
import argparse
from collections import Counter
from pathlib import Path
from statistics import mean

from analyze_paper_b_t10_risk import quantify
from check_paper_b_baseline_t07 import sha
from decide_paper_b_multi_history import order_templates
from decide_paper_b_t10_coverage import PRIMARY,passes,verify_decisions
from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT,dump
from probe_paper_b_history_transfer import features
from run_paper_b_t10_coverage import design,settings,verify
from score_paper_b_advance_commitments import check_replays,work_oracle
from score_paper_b_calendar_bridge import branch_score


def verify_native(out):
    spec,old,reg,root=verify(out)
    verify_decisions(out)
    tasks=load(out/"events.json")
    assert tasks==design(spec)
    parents=load(old/"registration.json")
    widths=load(ROOT/parents["calibration"])["widths"]
    templates={f.stem:load(f) for f in (old/"templates").glob("*.json")}
    work={}
    inventory=[]
    def measure(path,cfg,w,a,series,h):
        z=branch_score(path/w/a,cfg,w,a)
        inventory.append(dict(series=series,event=h,world=w,action=a,database=str(path/w/a/"result.mmdb"),
            sha256=z["database_sha256"],minimum=z["minimum_population"],elapsed=load(path/w/a/"process.json")["elapsed_s"]))
        return z
    for name,t in templates.items():
        p=Path(t["path"])
        assert check_replays(p)[1]==t["public"] and t["features"]==features(p/"public_positions.csv.gz")
        cfg=load(p/"effective_config.json")
        for split,items in t["cells"].items():
            assert all(sha(p/split/a/"frames.csv")==digest for a,digest in items.items())
            work[name,int(split)]={a:measure(p,cfg,split,a,"existing_work",name) for a in reg["actions"]}
    truth={}
    validations=[]
    decisions={s:load(out/(s+"_decisions.json")) for s in ("calibration","evaluation")}
    for h in tasks:
        split=h["split"]
        event=h["id"]
        packet=load(out/"public"/split/(event+".json"))
        assert packet["booked"]==reg["envelopes"][h["envelope"]] and packet["total"]==reg["known_total_rate"]
        assert packet["issue"]==reg["cutoff_s"] and packet["available_at"]<=packet["issue"]
        probe=root/split/event
        pcfg=settings(h,reg,True)
        assert load(probe/"effective_config.json")==pcfg
        original=check_replays(probe)
        assert packet["history"]==original[1] and packet["features"]==features(probe/"public_positions.csv.gz")
        measure(probe,pcfg,"probe","baseline",split+"_probe",event)
        ds,pool=order_templates(packet["features"],templates,widths,"all_strict")
        low,high=packet["booked"][0],packet["total"]-packet["booked"][1]
        allowed=[low,(low+high)//2,high]
        table={(k,i):work[k,i] for k in pool for i in allowed}
        oracle=work_oracle(table,reg["actions"],reg["queue_limit"]) if table else None
        rows=[r for r in decisions[split] if r["event"]==event]
        assert {(r["method"],r["budget"]) for r in rows}=={(m,b) for m in parents["methods"] for b in parents["budget"]}
        assert len(rows)==len(parents["methods"])*len(parents["budget"])
        for r in rows:
            assert r["sources"]==pool and r["splits"]==allowed and r["quality"]==min(ds.values())
            queries=[tuple(x) for x in r["queries"]]
            assert len(set(queries))==len(queries)<=r["budget"]
            assert all((k,i) in table and a in reg["actions"] for k,i,a in queries)
            if r["method"] in (*PRIMARY,"random","live_first"):
                if r["state"]!="undecided":
                    assert r["action"]==oracle
                if len(table)*len(reg["actions"])<=r["budget"]:
                    assert r["state"]!="undecided"
        validations.append(dict(split=split,event=event,admitted=len(pool),oracle=oracle,
                                budget14={r["method"]:r["state"] for r in rows if r["budget"]==14}))
        if split=="evaluation":
            path=root/"reference"/event
            cfg=settings(h,reg,False)
            assert load(path/"effective_config.json")==cfg and check_replays(path)==original
            assert (out/"evaluation_seal.json").stat().st_mtime_ns<=(path/"effective_config.json").stat().st_mtime_ns
            truth[event]={w:{a:measure(path,cfg,w,a,"reference",event) for a in reg["actions"]} for w in ("low","high")}
    assert len({r["database"] for r in inventory})==len(inventory)
    return inventory,validations,truth


def consequences(row,cut,table,reg):
    action=row["action"] if passes(row["quality"],cut) else None
    actual=action or reg["actions"][0]
    z=[w[actual] for w in table.values()]
    loss=[w[actual]["J"]-w[reg["actions"][0]]["J"] for w in table.values()]
    violation=[max(v["peaks"])>reg["queue_limit"] for v in z]
    service=[v>reg["material_person_s"] for v in loss]
    return dict(action=action,actual=actual,loss=mean(loss),violation=mean(violation),service=mean(service),
                harm=mean(v or s for v,s in zip(violation,service)),cells=len(row["queries"]),elapsed=row["elapsed"])


def summary(events):
    direct=[v for v in events.values() if v["action"] is not None]
    return dict(n=len(events),direct=len(direct),risk=mean(v["harm"] for v in direct) if direct else None,
        direct_violation=mean(v["violation"] for v in direct) if direct else None,
        direct_service=mean(v["service"] for v in direct) if direct else None,
        **{k:mean(v[k] for v in events.values()) for k in ("violation","service","harm","loss","cells","elapsed")})


def score(out):
    spec,old,reg,root=verify(out)
    inventory,membership,truth=verify_native(out)
    parents=load(old/"registration.json")
    operating=load(out/"operating.json")
    signed=load(out/"evaluation_decisions.json")
    cap=parents["primary_budget"]
    strata={r["id"]:(r["envelope"],r["level"]) for r in load(out/"events.json") if r["split"]=="evaluation"}
    assert len(strata)==len(truth) and len(set(strata.values()))==6
    def events(method,budget,cut):
        return {r["event"]:consequences(r,cut,truth[r["event"]],reg) for r in signed if (r["method"],r["budget"])==(method,budget)}
    curve=[]
    for m in parents["methods"]:
        for b in parents["budget"]:
            for cut in operating["grid"]:
                curve.append(dict(method=m,budget=b,cut=cut,**summary(events(m,b,cut))))
    endpoint=[]
    pairs=[]
    direct_events=[]
    for rival in ("stratified","live_first"):
        for label,cuts in [("original",dict.fromkeys(PRIMARY,operating["original"])),
                           ("calibrated_nominal",operating["nominal_cuts"]),("calibrated_reachable",operating["selected_cuts"]),
                           ("natural",dict.fromkeys(PRIMARY,"natural"))]:
            if cuts is None:
                endpoint.append(dict(rival=rival,label=label,defined_at_nominal=False,reason="not_attained_in_calibration"))
                continue
            l=events("boundary",cap,cuts["boundary"])
            # For the order-only ablation use the SAME public gate as boundary.
            rivalcut=cuts["stratified"] if rival=="stratified" else cuts["boundary"]
            r=events(rival,cap,rivalcut)
            ls,rs=summary(l),summary(r)
            u=quantify(l,r,strata)
            nominal=ls["direct"]==rs["direct"]==operating["nominal_count"]
            endpoint.append(dict(label=label,rival=rival,left_cut=cuts["boundary"],right_cut=rivalcut,left=ls,right=rs,
                defined_at_nominal=nominal,target_delta=u["delta"] if nominal else None,uncertainty=u))
            direct_events.append(dict(label=label,rival=rival,boundary=l,comparison=r))
        def points(m):
            return {r["direct"]:r for r in curve if r["method"]==m and r["budget"]==cap and r["direct"]}
        left,right=points("boundary"),points(rival)
        for n in sorted(left.keys()&right.keys()):
            l,r=left[n],right[n]
            le,re=events("boundary",cap,l["cut"]),events(rival,cap,r["cut"])
            parts=Counter()
            samples=Counter()
            for h in le:
                a,b=le[h]["action"],re[h]["action"]
                if a is not None and b is not None:
                    group="both_same" if a==b else "both_different"
                else:
                    group={(True,False):"left_only",(False,True):"right_only",(False,False):"neither"}[a is not None,b is not None]
                samples[group]+=1
                parts[group]+=((le[h]["harm"] if a else 0)-(re[h]["harm"] if b else 0))/n
            assert abs(sum(parts.values())-(l["risk"]-r["risk"]))<1e-12
            pairs.append(dict(rival=rival,count=n,left_cut=l["cut"],right_cut=r["cut"],risk_diff=l["risk"]-r["risk"],
                              loss_diff=l["loss"]-r["loss"],events_by_overlap=dict(samples),contributions=dict(parts)))
    outputs=dict(inventory=inventory,membership=membership,reference=truth,curve=curve,endpoints=endpoint,
                 matched=pairs,operating_events=direct_events)
    for name,data in outputs.items():
        dump(out/(name+".json"),data)
    new=[r for r in inventory if r["series"]!="existing_work"]
    assert len(new)==len(truth)*8 and len(inventory)-len(new)==63
    dump(out/"audit.json",dict(events=len(truth),new_native=len(new),work_reused=len(inventory)-len(new),
         minimum=min(r["minimum"] for r in new),series=dict(Counter(r["series"] for r in inventory)),
         scores=sha(Path(__file__)),statistics=sha(Path(__file__).with_name("analyze_paper_b_t10_risk.py")),
         frozen=sha(out/"evaluation_seal.json"),outputs={n:sha(out/(n+".json")) for n in outputs}))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    score(parser.parse_args().out.resolve())
