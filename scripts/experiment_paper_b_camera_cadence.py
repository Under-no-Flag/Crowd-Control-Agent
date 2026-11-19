"""Transfer field reporting cadence to masked synthetic measurements, then score sealed nowcasts."""
import argparse
import csv
import math
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from statistics import mean

from experiment_paper_b_baselines import load, digest
from paper_b_pilot import ROOT, dump


def field_schedule(layer, day, series, width):
    folder = layer/day/"public"
    cutoff = datetime.fromisoformat(load(folder/"contract.json")["issue_time"])
    schedule = {}
    with (folder/"observations.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            if r["series"] != series:
                continue
            t,a = [(datetime.fromisoformat(r[k])-cutoff).total_seconds()
                   for k in ("record_reference_time","available_at_proxy")]
            if -width<=t<=a<=0:
                if not t.is_integer() or not a.is_integer():
                    raise ValueError("Field clock is not expressed in whole simulation seconds")
                schedule[int(t)] = min(int(a),schedule.get(int(t),int(a)))
    return sorted(schedule.items())


def publish(out):
    proto = load(ROOT/"config/paper_b_camera_cadence.json")
    parent = load(ROOT/proto["source_registration"])
    cad = parent["field_sampling"]
    archive = ROOT/parent["archive"]
    registration = dict(protocol=proto, fields=cad, parent_digest=digest(ROOT/proto["source_registration"]))
    out.mkdir(parents=True,exist_ok=False)
    dump(out/"registration.json",registration)
    published, targets = [], []
    for history in load(ROOT/proto["native_history_manifest"]):
        name = history["history"]
        source = archive/name/"reference"/parent["control"]/"observation_bundle.json"
        assert digest(source)==history["public_sha256"] and history["minimum_active"]>5000
        bundle = load(source)
        cut,width = bundle["issue_time"],bundle["history_s"]
        counts = defaultdict(Counter)
        for row in bundle["records"]:
            assert row["observed_at"]==row["available_at"]<=cut
            counts[row["observed_at"]-cut][row["camera_id"]]+=1
        targets.append(dict(history=name,source_sha256=history["public_sha256"],counts=dict(counts[0])))
        for day in cad["days"]:
            schedule = field_schedule(ROOT/cad["source"],day,cad["series"],width)
            samples = [dict(observed_offset=t,available_offset=a,counts=dict(counts.get(t,{}))) for t,a in schedule]
            published.append(dict(history=name,day=day,camera_ids=bundle["camera_ids"],samples=samples,
                                  records=sum(sum(s["counts"].values()) for s in samples),
                                  sampled_seconds=len(samples),history_seconds_inclusive=width+1))
    dump(out/"public.json",published)
    dump(out/"evaluator.json",targets)


def predict(out):
    protocol = load(out/"registration.json")["protocol"]
    rows=[]
    for window in load(out/"public.json"):
        series=defaultdict(list)
        for s in window["samples"]:
            assert s["observed_offset"]<=s["available_offset"]<=0
            for camera,n in s["counts"].items():
                series[camera].append((s["observed_offset"],n))
        for method in protocol["predictions"]:
            predictions = {}
            for camera,points in series.items():
                t,n = points[-1]
                if method=="persistence":
                    predictions[camera]=n
                elif method=="linear_last_two" and len(points)>=2:
                    prev,pn=points[-2]
                    predictions[camera]=max(0,n-t*(n-pn)/(t-prev))
                elif method!="linear_last_two":
                    raise ValueError(method)
            rows.append(dict(history=window["history"],day=window["day"],method=method,counts=predictions))
    path=out/"predictions.json"
    if path.exists():
        raise FileExistsError(path)
    dump(path,rows)
    dump(out/"seal.json",{k:digest(out/k) for k in ("predictions.json","registration.json","public.json")})


def score(out):
    assert all(digest(out/k)==v for k,v in load(out/"seal.json").items())
    truth = {r["history"]:r["counts"] for r in load(out/"evaluator.json")}
    public = {(r["history"],r["day"]):r for r in load(out/"public.json")}
    rows=[]
    for r in load(out/"predictions.json"):
        target=truth[r["history"]]
        pred=r["counts"]
        errors=[abs(target[c]-pred[c]) for c in target if c in pred]
        assert all(math.isfinite(x) for x in errors)
        w=public[r["history"],r["day"]]
        rows.append(dict(history=r["history"],day=r["day"],method=r["method"],true_cameras=len(target),
                         paired_cameras=len(errors),absolute_error_people=mean(errors) if errors else None,
                         sampled_seconds=w["sampled_seconds"],total_seconds=w["history_seconds_inclusive"],
                         available_track_records=w["records"],newest_age_s=-w["samples"][-1]["observed_offset"] if w["samples"] else None))
    dump(out/"scores.json",rows)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase",choices=["publish","predict","score"])
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    {"publish":publish,"predict":predict,"score":score}[args.phase](args.output.resolve())
