"""Audit the information actually available to a delayed-feedback baseline on three field days."""
import argparse
import csv
from datetime import datetime,timedelta
from pathlib import Path
from statistics import median

from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT,dump


def records(path):
    with path.open() as f:
        return [(r["series"],datetime.fromisoformat(r["record_reference_time"]),
                 datetime.fromisoformat(r["available_at_proxy"]),int(r["people"])) for r in csv.DictReader(f)]


def run(out):
    layer=ROOT/load(out/"registration.json")["scene_bank"]/"L4"
    rows=[]
    for day in load(layer/"effective_config.json")["days"]:
        d=layer/day
        contract=load(d/"public/contract.json")
        observed=records(d/"public/observations.csv")
        issue=datetime.fromisoformat(contract["issue_time"])
        start=datetime.fromisoformat(contract["history_start"])
        assert all(start<=t<=a<=issue for _,t,a,_ in observed)
        # The evaluator supplies field observations after the frozen persistence forecast.
        forecasts={}
        for series in contract["series"]:
            history=[r for r in observed if r[0]==series]
            forecasts[series]=max(history,key=lambda r:(r[1],r[2])) if history else None
        evaluator=records(d/"evaluator/observations.csv")
        assert observed==[r for r in evaluator if start<=r[1]<=issue and r[2]<=issue]
        for series,frozen in forecasts.items():
            history=[r for r in observed if r[0]==series]
            # Last recorded observation in each disjoint 5-minute bin, comparisons within a series only.
            for minutes in [5,15,30,60]:
                end=issue+timedelta(minutes=minutes)
                candidates=[r for r in evaluator if r[0]==series and end-timedelta(minutes=5)<r[1]<=end]
                target=max(candidates,key=lambda r:(r[1],r[2])) if candidates else None
                rows.append(dict(day=day,series=series,horizon_min=minutes,available_samples=len(history),
                    latest_reference_age_s=(issue-frozen[1]).total_seconds() if frozen else None,
                    median_availability_delay_proxy_s=median((r[2]-r[1]).total_seconds() for r in history) if history else None,
                    late_excluded=sum(r[0]==series and start<=r[1]<=issue<r[2] for r in evaluator),
                    persistence_abs_error_people=abs(frozen[3]-target[3]) if frozen and target else None,
                    target_was_available_at_horizon=target[2]<=end if target else None))
    dest=out/"field_observation_check.json"
    dump(dest,dict(days=3,intervention_effect=None,reference="reported series, not verified site population",rows=rows))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    run(p.parse_args().out.resolve())
