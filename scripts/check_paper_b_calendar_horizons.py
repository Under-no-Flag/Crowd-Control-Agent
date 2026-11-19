"""Post-score sensitivity of admissibility reversals, keeping the ranking protocol frozen."""
import argparse
import csv
from pathlib import Path

from check_paper_b_baseline_t07 import sha
from experiment_paper_b_baselines import load
from paper_b_pilot import dump


def sustained(values, limit, duration):
    streak=0
    for v in values:
        streak=streak+1 if v>limit else 0
        if streak>=duration:
            return True
    return False


def run(out):
    reg=load(out/"calendar_registration.json")
    audit=load(out/"audit.json")
    assert sha(out/"reference_cells.json")==audit["artifacts"]["reference_cells.json"]
    data=load(out/"reference_cells.json")
    queue={}
    for h,worlds in data.items():
        for w,actions in worlds.items():
            for a,cell in actions.items():
                branch=out/"evaluation"/h/w/a
                with (branch/"frames.csv").open() as f:
                    rows=list(csv.DictReader(f))[1:]
                series=[[int(r[k]) for r in rows] for k in ("q_a","q_b")]
                assert [max(s) for s in series]==cell["peaks"] and len(rows)==reg["window_s"]
                queue[h,w,a]=series
    summary=[]
    for horizon in (80,100,120,140):
        for limit in (160,180,200):
            for duration in (1,10):
                flips=0
                stable_ok=stable_violation=0
                for h,worlds in data.items():
                    for a in ("allocate_a","allocate_b"):
                        rejected=[any(sustained(q[:horizon],limit,duration) for q in queue[h,w,a]) for w in worlds]
                        flips+=len(set(rejected))==2
                        stable_ok+=not any(rejected)
                        stable_violation+=all(rejected)
                summary.append(dict(horizon=horizon,queue_limit=limit,consecutive_seconds=duration,
                                    flips=flips,always_within=stable_ok,always_violating=stable_violation))
    primary=next(r for r in summary if (r["horizon"],r["queue_limit"],r["consecutive_seconds"])==(140,180,1))
    assert primary["flips"]==audit["constraint_flips"]
    both_harm=both_acceptable=harm_flips=best_default=0
    for h,worlds in data.items():
        for table in worlds.values():
            options=[(v["J"],a) for a,v in table.items() if max(v["peaks"])<=reg["max_queue"]]
            best_default+=min(options)[1]==reg["default"]
        for a in ("allocate_a","allocate_b"):
            harms=[max(t[a]["peaks"])>reg["max_queue"] or t[a]["J"]-t[reg["default"]]["J"]>reg["material_loss"]
                   for t in worlds.values()]
            harm_flips+=len(set(harms))==2
            both_harm+=all(harms)
            both_acceptable+=not any(harms)
    dump(out/"horizon_sensitivity.json",dict(posthoc=True,summary=summary,alternative_history_pairs=2*len(data),
         composite_harm_flips=harm_flips,composite_harm_both=both_harm,composite_harm_neither=both_acceptable,
         oracle_best_default_worlds=best_default))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    run(p.parse_args().out.resolve())
