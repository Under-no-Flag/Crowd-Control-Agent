"""Prospective transfer of sealed policies to public histories with date-shaped warmup."""
import argparse
import os
import shutil
import subprocess
import sys
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path
from statistics import median

from calibrate_paper_b_transfer_coverage import quality
from experiment_paper_b_baselines import digest, load
from experiment_paper_b_transfer_actions import predict, seal_check
from paper_b_pilot import CONSOLE, ROOT, dump
from summarize_paper_b_bund_direction import command


REG = ROOT / "config/paper_b_calendar_bridge.json"
PRIOR = ROOT / "artifacts/paper_b_baselines/transfer_actions_20261118_v1"
SCRIPTS = ROOT / "scripts"


def weekly_start(day):
    return day-timedelta(days=day.weekday())


def prepare(out):
    import pyarrow.dataset as ds
    from build_paper_b_field_days import timestamp

    reg = load(REG)
    source = load(ROOT / reg["source"])
    dataset = Path(source["source"])
    days = [date.fromisoformat(d) for d in reg["panel"]]
    prior = {date.fromisoformat(d) for cfg in reg["previous"] for d in load(ROOT / cfg)["days"]}
    calendar = [date(2026, 5, 1)+timedelta(days=i) for i in range(92)]
    reserved = {weekly_start(d) for d in calendar} - {weekly_start(d) for d in prior}
    assert sorted(str(d) for d in reserved) == reg["untouched_weeks"]
    assert not prior.intersection(days) and len(set(map(weekly_start, days))) == len(days)
    assert set(map(weekly_start, days)).isdisjoint(reserved)
    out.mkdir(parents=True, exist_ok=False)
    dump(out / "calendar_registration.json", reg)
    dump(out / "reserve.json", dict(weeks=reg["untouched_weeks"],
         reserved_days=[str(d) for d in calendar if weekly_start(d) in reserved], prior_days=sorted(map(str, prior)),
         panel=reg["panel"], source_manifest=digest(dataset/"manifest.json")))
    spec = source["series"][reg["support"]]
    assert spec["table"] == "event_camera_density"
    data = ds.dataset(dataset/"raw"/spec["table"], format="parquet")
    source_work = load(PRIOR/"registration.json")
    dump(out / "registration.json", dict(source_work, split=reg["scope"]))
    public = out/"public"
    public.mkdir()
    shutil.copyfile(PRIOR/"public/calibration.json", public/"calibration.json")
    inputs = []
    for day, seed, order in zip(days, reg["seeds"], reg["future_order"], strict=True):
        issue = timestamp(f"{day}T{reg['issue']}")
        start = issue-timedelta(minutes=60)
        query = ((ds.field("camera_code")==spec["code"]) & (ds.field("period_type")=="one_minute")
                 & (ds.field("observed_at")>=str(day)) & (ds.field("observed_at")<str(day+timedelta(days=1))))
        raw = data.to_table(columns=["observed_at","created_at","area_count"],filter=query)
        grouped = defaultdict(list)
        for r in raw.to_pylist():
            if r["observed_at"] is None or r["created_at"] is None or r["area_count"] is None:
                continue
            try:
                ref = timestamp(r["observed_at"])
                av = max(ref,timestamp(r["created_at"]))
                count = int(r["area_count"])
            except (ValueError, TypeError):
                continue
            if start < ref <= av <= issue and count>=0:
                grouped[ref].append((av,count))
        bins = [[] for _ in range(4)]
        records = []
        for ref, values in sorted(grouped.items()):
            earliest = min(av for av,n in values)
            n = median(n for av,n in values if av==earliest)
            index = (int((ref-start).total_seconds()*1000000)-1)//900000000
            bins[index].append(n)
            records.append([ref.isoformat(), earliest.isoformat(), n])
        rank = sorted(range(4),key=lambda i:(median(bins[i]),i)) if all(bins) else []
        levels = [reg["rate_by_rank"][rank.index(i)] for i in range(4)] if rank else []
        inputs.append(dict(day=str(day),week=str(weekly_start(day)),seed=seed,order=order,
                           issue=issue.isoformat(), bin_counts=list(map(len,bins)), levels=levels))
        dump(out/"field_history"/(str(day)+".json"),records)
    dump(out/"evaluation_design.json", dict(histories=inputs))
    coverage = ROOT / reg["coverage_source"]
    cuts = [{k:r[k] for k in ("method","budget","cutoff","attained_in_calibration")}
            for r in load(coverage/"operating_decisions.json") if r["chosen"]]
    assert digest(coverage/"operating_decisions.json")==load(coverage/"seal.json")["operating"]
    dump(out/"frozen_cutoffs.json",cuts)
    files = ["calendar_registration.json","reserve.json","registration.json","evaluation_design.json","frozen_cutoffs.json","public/calibration.json"]
    files.extend(p.relative_to(out).as_posix() for p in sorted((out/"field_history").glob("*.json")))
    dump(out/"input_seal.json",dict(inputs={f:digest(out/f) for f in files}, code=code_hashes()))


def code_hashes():
    names = [Path(__file__).name,"run_paper_b_service_allocation.py","paper_b_service_allocation_sdk.py",
             "verify_paper_b_service_replays_sdk.py","experiment_paper_b_transfer_actions.py","paper_b_baseline_decisions.py",
             "probe_paper_b_history_transfer.py","calibrate_paper_b_transfer_coverage.py","experiment_paper_b_baselines.py"]
    return {name:digest(SCRIPTS/name) for name in names}


def run_native(out, phase):
    reg = load(out/"calendar_registration.json")
    design = load(out/"evaluation_design.json")["histories"]
    sig=load(out/"input_seal.json")
    assert code_hashes()==sig["code"] and all(digest(out/f)==h for f,h in sig["inputs"].items())
    if phase=="evaluation":
        seal_check(out)
        assert digest(out/"operating.json")==load(out/"decision_seal.json")["operating"]
    for r in design:
        if not r["levels"]:
            continue
        cfg = load(ROOT/load(out/"registration.json")["source"]/"work/L1/effective_config.json")
        cfg.update(seed=r["seed"], history_requests_per_side_s=0, postcutoff_order_seed=r["order"],
                   history_rates_per_side=[n for n in r["levels"] for _ in range(20)])
        if phase=="probe":
            cfg.update(evaluation_s=1, internal_request_window_s=0, external_arrival_window_s=0,
                       world_requests_per_s={"probe":[0,0]}, remaining_dwell_s={"probe":0},
                       admission_capacity_per_s={"baseline":[4,4]})
        else:
            cfg.update(world_requests_per_s=reg["worlds"],remaining_dwell_s=reg["dwell"])
        p=out/"presets"/phase/(r["day"]+".json")
        d=out/phase/r["day"]
        if not d.exists():
            dump(p,cfg)
            subprocess.run([sys.executable,SCRIPTS/"run_paper_b_service_allocation.py",d,"--config",p],check=True)
        assert load(d/"effective_config.json")==cfg and load(d/"summary.json")
        if not (d/"replay_verification.json").exists():
            command([CONSOLE,"--project",CONSOLE.parent/"Examples/Journey_Simple.mm","--scriptfile",
                     SCRIPTS/"verify_paper_b_service_replays_sdk.py"],d/"reopen.log",dict(os.environ,PAPER_B_ALLOCATION_AUDIT=str(d)))
        assert load(d/"replay_verification.json")["success"]
        if phase=="probe":
            shutil.copyfile(d/"public_positions.csv.gz", out/"public"/(r["day"]+".csv.gz"))


def decisions(out):
    predict(out)
    rows=load(out/"predictions.json")
    cal=load(out/"public/calibration.json")
    cuts={(r["method"],r["budget"]):r["cutoff"] for r in load(out/"frozen_cutoffs.json")}
    ops=[]
    for r in rows:
        threshold=cuts[r["method"],r["budget"]]
        residual=quality(r["features"],cal)
        keep=threshold=="natural" or (threshold!="none" and residual<=threshold)
        ops.append(dict(history=r["history"],arm=r["arm"],method=r["method"],budget=r["budget"],
                        quality=residual,natural=r["action"],operating=r["action"] if keep else None))
    dump(out/"operating.json",ops)
    dump(out/"decision_seal.json", dict(operating=digest(out/"operating.json"),prior=digest(out/"seal.json"),
                                       inputs=digest(out/"input_seal.json")))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase",choices=["prepare","probe","decide","evaluation"])
    parser.add_argument("out",type=Path)
    a=parser.parse_args()
    d=a.out.resolve()
    if a.phase=="prepare":
        prepare(d)
    elif a.phase=="decide":
        decisions(d)
    else:
        run_native(d,a.phase)
