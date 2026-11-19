"""Recompute delayed-release forecasts and time-bin targets independently from the date extracts."""
import argparse
import csv
import math
from collections import defaultdict
from datetime import datetime,timedelta
from pathlib import Path
from statistics import median

from experiment_paper_b_baselines import load,digest
from paper_b_pilot import dump


def verify(out):
    cfg=load(out/"registration.json")
    source=cfg["source_mapping"]
    predictions=load(out/"predictions.json")
    errors=load(out/"cell_errors.json")
    expected={(k,s,h) for k in load(out/"tasks.json") for s in source for h in cfg["horizons_minutes"]}
    assert set((r["key"],r["series"],r["horizon"]) for r in predictions)==expected
    assert len(errors)==len(predictions)==len(expected)
    scored={(r["key"],r["series"],r["horizon"]):r for r in errors}
    assert scored.keys()==expected
    date_arrays={}
    for day in cfg["days"]:
        with (out/"days"/day/"evaluator/observations.csv").open(newline="") as f:
            date_arrays[day]=[(r["series"],datetime.fromisoformat(r["record_reference_time"]),
                               datetime.fromisoformat(r["available_at_proxy"]),int(r["people"])) for r in csv.DictReader(f)]
    irreversible_late=0
    masked=0
    checks=0
    for p in predictions:
        key,s,h=p["key"],p["series"],p["horizon"]
        issue=datetime.fromisoformat(p["issue"])
        end=issue+timedelta(minutes=h)
        day=issue.date().isoformat()
        seen=defaultdict(list)
        target=defaultdict(list)
        for label,t,a,n in date_arrays[day]:
            if label!=s:
                continue
            if issue-timedelta(minutes=cfg["history_minutes"])<=t<=issue:
                if a<=issue:
                    seen[t].append((a,n))
                else:
                    irreversible_late+=1
            if end-timedelta(minutes=cfg["target_window_minutes"])<t<=end:
                target[t].append((a,n))
        def earliest_version(items):
            earliest=min(a for a,_ in items)
            return median(n for a,n in items if a==earliest)
        history={t:earliest_version(v) for t,v in seen.items()}
        truth=earliest_version(target[max(target)]) if target else None
        cell=scored[key,s,h]
        assert cell["truth"]==truth
        if truth is None:
            masked+=1
        persistence=history[max(history)] if history else None
        assert persistence==p["predictions"]["persistence"]
        width=cfg["trend_block_minutes"]
        # Match (start,end] in reference time: in nonnegative age this is [low, high).
        groups=[[(t,n) for t,n in history.items() if low<=(issue-t).total_seconds()/60<high]
                for low,high in [(width,2*width),(0,width)]]
        estimate=None
        if all(groups):
            v1,v2=[median(n for _,n in g) for g in groups]
            age1,age2=[median((issue-t).total_seconds()/60 for t,_ in g) for g in groups]
            estimate=max(0,v2+(v2-v1)*(age2+h)/(age1-age2))
        got=p["predictions"]["two_block_trend"]
        assert got is None and estimate is None or got is not None and math.isclose(got,estimate,abs_tol=1e-7)
        for m,v in p["predictions"].items():
            e=cell[m]
            if v is None or truth is None:
                assert e is None
            else:
                assert math.isclose(e,abs(v-truth))
            checks+=1
    dump(out/"verification.json",dict(cells=len(expected),checked_method_errors=checks,absent_truth_cells=masked,
              late_history_row_occurrences_across_forecast_horizons=irreversible_late,verified_day_extracts=len(date_arrays),
              forecast_seal_sha256=digest(out/"seal.json")))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path)
    verify(p.parse_args().output.resolve())
