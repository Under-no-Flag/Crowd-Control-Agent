"""Run a whole-date, causal external measurement forecast comparison for Paper B."""
import argparse
import csv
from collections import defaultdict
from datetime import datetime,timedelta
from pathlib import Path
from statistics import mean, median

from experiment_paper_b_baselines import digest, load
from paper_b_pilot import ROOT, dump


def collapse(rows):
    """Earliest released version per reference time, median on exact release ties."""
    grouped = defaultdict(list)
    for ref,available,value in rows:
        grouped[ref].append((available,value))
    result=[]
    for t,observations in sorted(grouped.items()):
        first=min(a for a,_ in observations)
        result.append((t,first,median(v for a,v in observations if a==first)))
    return result


def prepare(out):
    from build_paper_b_field_days import export
    cfg=load(ROOT/"config/paper_b_field_baseline_holdout.json")
    source=load(ROOT/cfg["source_config"])
    assert not set(cfg["days"]).intersection(source["days"])
    for day in cfg["days"]:
        d=datetime.fromisoformat(day)
        assert d.weekday() in (1,5) and (d.day-1)//7 in (0,2)
    out.mkdir(parents=True,exist_ok=False)
    dataset=Path(source["source"])
    assert load(dataset/"manifest.json")["status"]=="SUCCESS"
    dump(out/"registration.json",dict(**cfg,source_manifest_sha256=digest(dataset/"manifest.json"),
                                     source_mapping=source["series"]))
    export(dict(source,days=cfg["days"]),dataset,out/"days")
    tasks=[]
    for day in cfg["days"]:
        dayroot=out/"days"/day
        with (dayroot/"evaluator/observations.csv").open(newline="") as f:
            observed=list(csv.DictReader(f))
        for hour in cfg["issue_hours"]:
            issue=datetime.fromisoformat(f"{day}T{hour:02d}:00:00+08:00")
            start=issue-timedelta(minutes=cfg["history_minutes"])
            history=[r for r in observed if start<=datetime.fromisoformat(r["record_reference_time"])
                     <=datetime.fromisoformat(r["available_at_proxy"])<=issue]
            key=f"{day}_{hour:02d}"
            dump(out/"public"/(key+".json"),dict(issue=issue.isoformat(),history=history))
            tasks.append(key)
    dump(out/"tasks.json",tasks)


def parsed(rows,s):
    return collapse([(datetime.fromisoformat(r["record_reference_time"]),datetime.fromisoformat(r["available_at_proxy"]),
                      int(r["people"])) for r in rows if r["series"]==s])


def forecast(rows,issue,h,block):
    end=issue+timedelta(minutes=h)
    split=issue-timedelta(minutes=block)
    early=[r for r in rows if split-timedelta(minutes=block)<r[0]<=split]
    late=[r for r in rows if split<r[0]<=issue]
    trend=None
    if early and late:
        ta,tb=[median((r[0]-issue).total_seconds() for r in g) for g in (early,late)]
        a,b=[median(r[2] for r in g) for g in (early,late)]
        trend=max(0,b+(b-a)*((end-issue).total_seconds()-tb)/(tb-ta))
    return dict(persistence=rows[-1][2] if rows else None,two_block_trend=trend)


def predict(out):
    cfg=load(out/"registration.json")
    rows=[]
    hashes={}
    for key in load(out/"tasks.json"):
        path=out/"public"/(key+".json")
        packet=load(path)
        hashes[key]=digest(path)
        issue=datetime.fromisoformat(packet["issue"])
        for series in cfg["source_mapping"]:
            hist=parsed(packet["history"],series)
            assert all(issue-timedelta(minutes=cfg["history_minutes"])<=t<=a<=issue for t,a,_ in hist)
            for h in cfg["horizons_minutes"]:
                predictions=forecast(hist,issue,h,cfg["trend_block_minutes"])
                rows.append(dict(key=key,series=series,horizon=h,issue=packet["issue"],predictions=predictions))
    if (out/"predictions.json").exists():
        raise FileExistsError(out/"predictions.json")
    dump(out/"predictions.json",rows)
    dump(out/"seal.json",dict(public=hashes,registration=digest(out/"registration.json"),
                              predictions=digest(out/"predictions.json"),code=digest(Path(__file__))))


def score(out):
    cfg=load(out/"registration.json")
    seal=load(out/"seal.json")
    assert digest(out/"predictions.json")==seal["predictions"] and digest(out/"registration.json")==seal["registration"]
    assert seal["code"]==digest(Path(__file__))
    assert all(digest(out/"public"/(k+".json"))==v for k,v in seal["public"].items())
    targets={}
    for day in cfg["days"]:
        with (out/"days"/day/"evaluator/observations.csv").open(newline="") as f:
            values=list(csv.DictReader(f))
        for s in cfg["source_mapping"]:
            targets[day,s]=parsed(values,s)
    cells=[]
    for r in load(out/"predictions.json"):
        issue=datetime.fromisoformat(r["issue"])
        day=issue.date().isoformat()
        end=issue+timedelta(minutes=r["horizon"])
        window=[v for v in targets[day,r["series"]] if end-timedelta(minutes=cfg["target_window_minutes"])<v[0]<=end]
        truth=window[-1][2] if window else None
        errors={k:abs(v-truth) if v is not None and truth is not None else None for k,v in r["predictions"].items()}
        cells.append(dict(key=r["key"],day=day,series=r["series"],horizon=r["horizon"],truth=truth,
                          truth_available_at_horizon=window[-1][1]<=end if window else None,**errors))
    summary=[]
    for s in cfg["source_mapping"]:
        for h in cfg["horizons_minutes"]:
            eligible=[r for r in cells if r["series"]==s and r["horizon"]==h]
            by_day=defaultdict(list)
            for r in eligible:
                if all(r[m] is not None for m in cfg["policies"]):
                    by_day[r["day"]].append(r)
            day_mae={d:{m:mean(r[m] for r in v) for m in cfg["policies"]} for d,v in by_day.items()}
            mae={m:mean(v[m] for v in day_mae.values()) if day_mae else None for m in cfg["policies"]}
            summary.append(dict(series=s,horizon_min=h,scheduled=len(eligible),truth=sum(r["truth"] is not None for r in eligible),
                                paired=sum(map(len,by_day.values())),days=len(by_day),mae=mae,daily_mae=day_mae))
    dump(out/"cell_errors.json",cells)
    dump(out/"results.json",summary)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase",choices=["prepare","predict","score"])
    p.add_argument("output",type=Path)
    args=p.parse_args()
    {"prepare":prepare,"predict":predict,"score":score}[args.phase](args.output.resolve())
