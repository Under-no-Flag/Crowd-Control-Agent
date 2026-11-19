"""Verify unchanged 140-second prefixes and measure horizon sensitivity and censoring."""
import argparse
import csv
from pathlib import Path
from statistics import mean

from check_paper_b_baseline_t07 import sha
from decide_paper_b_t10_coverage import passes
from experiment_paper_b_baselines import load
from paper_b_pilot import dump
from run_paper_b_t10_clearance import inputs
from score_paper_b_advance_commitments import check_replays
from score_paper_b_calendar_bridge import branch_score


def frames(path):
    with path.open(newline="") as f:
        return [{k:int(v) for k,v in row.items()} for row in csv.DictReader(f)]


def score(out):
    spec,root,cases,seal=inputs(out)
    assert load(out/"clearance_seal.json")==seal
    sealed_table=load(out/"reference.json")
    assert sha(out/"reference.json")==load(out/"audit.json")["outputs"]["reference"]
    cells=[]
    inventory=[]
    for event,cfg in cases.items():
        d=root/"clearance"/event
        ref=root/"reference"/event
        assert (out/"clearance_seal.json").stat().st_mtime_ns<=(d/"effective_config.json").stat().st_mtime_ns
        assert cfg==load(d/"effective_config.json")==dict(load(ref/"effective_config.json"),evaluation_s=max(spec["windows"]))
        assert check_replays(d)==check_replays(ref)
        for w in cfg["world_requests_per_s"]:
            for a in cfg["admission_capacity_per_s"]:
                branch=d/w/a
                full=branch_score(branch,cfg,w,a)
                r=frames(branch/"frames.csv")
                short=frames(ref/w/a/"frames.csv")
                assert len(short)==141 and r[:141]==short
                pending=[x["requests_a"]+x["requests_b"]-x["completed_a"]-x["completed_b"] for x in r]
                last=max(cfg["external_arrival_window_s"],cfg["remaining_dwell_s"][w]+cfg["internal_request_window_s"])
                cleared=next((i for i in range(last,len(pending)) if pending[i]==0),None)
                assert cleared is None or max(pending[cleared:])==0
                assert full["minimum_population"]>=5080
                inventory.append(dict(event=event,world=w,action=a,database=str(branch/"result.mmdb"),sha256=full["database_sha256"],
                               minimum=full["minimum_population"],clearance_second=cleared,
                               elapsed=load(branch/"process.json")["elapsed_s"],prefix_rows=len(short),pending_last=pending[-1],
                               completed_in_final_60s=pending[-61]-pending[-1],
                               end_stages={k:r[-1][k] for k in ("approaching","q_a","q_b","walking")}))
                for t in spec["windows"]:
                    x=r[1:t+1]
                    maximum=max(max(v["q_a"],v["q_b"]) for v in x)
                    loss=sum(pending[1:t+1])
                    if t==140:
                        original=sealed_table[event][w][a]
                        assert (maximum,loss,pending[t])==(max(original["peaks"]),original["J"],original["pending_at_end"])
                    cells.append(dict(event=event,world=w,action=a,t=t,peak=maximum,
                                      violation=maximum>cfg["queue_limit_per_direction_people"],loss=loss,pending=pending[t],
                                      cleared=cleared is not None and cleared<=t))
    table={(r["event"],r["world"],r["action"],r["t"]):r for r in cells}
    base="baseline"
    for r in cells:
        r["delta"]=r["loss"]-table[r["event"],r["world"],base,r["t"]]["loss"]
        r["harm"]=r["violation"] or r["delta"]>1400
    windows=[]
    for t in spec["windows"]:
        x=[r for r in cells if r["t"]==t]
        def band(d):
            return int(d>1400)-int(d< -1400)
        flips=sum(band(r["delta"])!=band(table[r["event"],r["world"],r["action"],140]["delta"])
                  for r in x if r["action"]!=base)
        windows.append(dict(t=t,branches=len(x),violations=sum(r["violation"] for r in x),
                    harmed=sum(r["harm"] for r in x),new_violations_since_primary=sum(r["violation"] and
                        not table[r["event"],r["world"],r["action"],140]["violation"] for r in x),
                    changed_material_service_class_vs_140=flips,
                    cleared=sum(r["cleared"] for r in x),pending_range=[min(r["pending"] for r in x),max(r["pending"] for r in x)]))
    policies=[]
    gate=load(out/"operating.json")["original"]
    for m in ("maintain","rule","point","stratified","boundary","live_first"):
        ds=[r for r in load(out/"evaluation_decisions.json") if r["event"] in cases and (r["method"],r["budget"])==(m,14)]
        for t in spec["windows"]:
            chosen=[table[r["event"],w,(r["action"] if passes(r["quality"],gate) else None) or base,t] for r in ds for w in ("low","high")]
            policies.append(dict(method=m,t=t,direct=sum(r["action"] is not None and passes(r["quality"],gate) for r in ds),
                worlds=len(chosen),violations=sum(r["violation"] for r in chosen),harm=sum(r["harm"] for r in chosen),
                mean_delta=mean(r["delta"] for r in chosen)))
    outputs=dict(clearance_inventory=inventory,window_cells=cells,window_summary=windows,window_policies=policies)
    for n,data in outputs.items():
        dump(out/(n+".json"),data)
    dump(out/"clearance_audit.json",dict(extended=len(inventory),events=len(cases),minimum=min(r["minimum"] for r in inventory),
         seal=sha(out/"clearance_seal.json"),code=sha(Path(__file__)),outputs={n:sha(out/(n+".json")) for n in outputs}))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    score(p.parse_args().out.resolve())
