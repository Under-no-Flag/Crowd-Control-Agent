"""Make local, date-held-out observational tasks from the frozen Huangpu aggregate export."""
import argparse
import csv
import json
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pyarrow.dataset as ds

from paper_b_pilot import dump


SHANGHAI = timezone(timedelta(hours=8))


def timestamp(value):
    if not value:
        raise ValueError("Missing time")
    if str(value).isdigit():
        return datetime.fromtimestamp(int(value)/1000, SHANGHAI)
    t = datetime.fromisoformat(str(value))
    return t.replace(tzinfo=SHANGHAI) if t.tzinfo is None else t.astimezone(SHANGHAI)


def export(cfg, source, out):
    mappings = cfg["series"]
    for day in cfg["days"]:
        start = timestamp(day+"T00:00:00")
        stop = start+timedelta(days=1)
        cutoff = timestamp(day+"T"+cfg["decision_time"])
        earliest = cutoff-timedelta(minutes=cfg["history_minutes"])
        rows, rejected = [], Counter()
        for name, spec in mappings.items():
            area = spec["table"] == "lbs_population"
            key = "area_code" if area else "camera_code"
            value = "data_count" if area else "area_count"
            cols = ["observed_at","created_at",value]+(["data_time","input_time"] if area else ["period_type"])
            dataset = ds.dataset(source/"raw"/spec["table"], format="parquet")
            query = ((ds.field(key)==spec["code"]) & (ds.field("observed_at")>=day)
                     & (ds.field("observed_at")<stop.date().isoformat()))
            for r in dataset.to_table(columns=cols, filter=query).to_pylist():
                if not area and r["period_type"] != "one_minute":
                    rejected[name+":other_period"] += 1
                    continue
                try:
                    event = timestamp(r["data_time"] if area else r["observed_at"])
                    available = max(event,timestamp(r["created_at"]),timestamp(r["input_time"]) if area else event)
                    n = int(r[value])
                    if n < 0 or not start <= event < stop:
                        raise ValueError("Invalid count/date")
                except (ValueError, TypeError):
                    rejected[name+":invalid"] += 1
                    continue
                rows.append((event.isoformat(),available.isoformat(),name,n))
        rows.sort()
        public = [r for r in rows if earliest<=timestamp(r[0])<=cutoff and timestamp(r[1])<=cutoff]
        task = out/day
        for folder,records in [("public",public),("evaluator",rows)]:
            path = task/folder/"observations.csv"
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open("x",newline="",encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["record_reference_time","available_at_proxy","series","people"])
                writer.writerows(records)
        dump(task/"public/contract.json",dict(issue_time=cutoff.isoformat(),history_start=earliest.isoformat(),
             missing="no row means unavailable, never zero",series={k:v["support"] for k,v in mappings.items()},
             camera_time="upload timestamp proxy",lbs_time="data_time label; available=max(data_time,input_time,created_at)",
             spatial_support="Separate non-additive measurement supports; no mapping to 23 synthetic cameras."))
        if not public:
            raise ValueError("Empty field task "+day)
        dump(task/"audit.json",dict(split="held-out by whole date within this bank",day=day,
             public_counts=dict(Counter(r[2] for r in public)),day_counts=dict(Counter(r[2] for r in rows)),
             missing_public_series=sorted(mappings.keys()-{r[2] for r in public}),rejected=dict(rejected),
             late_history_rows=sum(earliest<=timestamp(r[0])<=cutoff<timestamp(r[1]) for r in rows),
             observed_action_log=None,site_population=None,independent_intervention_effect=None))


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config",type=Path)
    parser.add_argument("out",type=Path)
    args=parser.parse_args()
    cfg=json.loads(args.config.read_text(encoding="utf-8"))
    source=Path(cfg["source"])
    if not (source/"manifest.json").is_file():
        parser.error("Frozen field export unavailable")
    args.out.mkdir(parents=True,exist_ok=False)
    dump(args.out/"effective_config.json",cfg)
    export(cfg,source,args.out)
