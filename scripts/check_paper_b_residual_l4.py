"""Audit the three-day L4 measurement packets against the frozen source and the issue clock."""

import argparse
import csv
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

from build_paper_b_field_days import export
from experiment_paper_b_baselines import digest, load
from experiment_paper_b_field_holdout import parsed
from paper_b_pilot import ROOT, dump


BANK = ROOT / "artifacts/paper_b_scene_bank/v1"
HOLDOUT = ROOT / "artifacts/paper_b_baselines/field_holdout_20261118_v1/registration.json"
OUTPUT = ROOT / "artifacts/paper_b_baselines/residual_l4_20261123_v1/results.json"


def require(condition, meaning):
    if not condition:
        raise ValueError(meaning)


def read_rows(path):
    with path.open(encoding="utf8", newline="") as stream:
        reader = csv.DictReader(stream)
        require(reader.fieldnames == ["record_reference_time","available_at_proxy","series","people"],
                f"Unexpected measurement schema at {path}")
        return list(reader)


def inspect_day(layer, day, cfg, horizons, width):
    packet = layer / day
    contract = load(packet / "public/contract.json")
    audit = load(packet / "audit.json")
    start, issue = (datetime.fromisoformat(contract[key]) for key in ("history_start", "issue_time"))
    require(issue.isoformat() == day+"T"+cfg["decision_time"]+"+08:00" and
            start == issue-timedelta(minutes=cfg["history_minutes"]), "Wrong issue/history window")
    require(contract["missing"] == "no row means unavailable, never zero" and
            contract["series"] == {s:v["support"] for s,v in cfg["series"].items()}, "Observation contract changed")
    evaluation = read_rows(packet / "evaluator/observations.csv")
    observed = read_rows(packet / "public/observations.csv")
    causal = []
    late = Counter()
    for row in evaluation:
        ref, available = (datetime.fromisoformat(row[k]) for k in ("record_reference_time","available_at_proxy"))
        require(ref.date().isoformat() == day and ref.utcoffset() == available.utcoffset() == timedelta(hours=8)
                and ref <= available and int(row["people"]) >= 0 and row["series"] in cfg["series"],
                "Invalid day, timestamp, measured support or count")
        if start <= ref <= issue:
            if available <= issue:
                causal.append(row)
            else:
                late[row["series"]] += 1
    require(causal == observed and audit["late_history_rows"] == sum(late.values()), "Causal history mismatch")
    require(dict(Counter(r["series"] for r in observed)) == audit["public_counts"] and
            dict(Counter(r["series"] for r in evaluation)) == audit["day_counts"], "Support counts changed")
    require(all(audit[k] is None for k in ("observed_action_log","site_population","independent_intervention_effect")),
            "Review newly available field evidence")
    targets = []
    slots = {}
    for series in cfg["series"]:
        values = parsed(evaluation, series)
        # Minute occupancy is only a coverage diagnostic. No cadence or imputation is assumed.
        public_refs = {datetime.fromisoformat(r["record_reference_time"]).replace(second=0, microsecond=0)
                       for r in observed if r["series"] == series}
        minutes = range(cfg["history_minutes"] + 1)
        slots[series] = sum(start + timedelta(minutes=i) not in public_refs for i in minutes)
        for horizon in horizons:
            end = issue + timedelta(minutes=horizon)
            window = [r for r in values if end-timedelta(minutes=width) < r[0] <= end]
            point = window[-1] if window else None
            targets.append(dict(series=series, horizon_min=horizon, reported_people=point[2] if point else None,
                                reference_time=point[0].isoformat() if point else None,
                                available_at_proxy=point[1].isoformat() if point else None,
                                available_by_horizon=point[1] <= end if point else None))
    return dict(day=day, public_rows=len(observed), evaluator_rows_including_public=len(evaluation),
                history_rows_before_availability_filter=len(causal)+sum(late.values()),
                late_rows=sum(late.values()), late_by_series=dict(late),
                public_by_series=audit["public_counts"], day_by_series=audit["day_counts"],
                empty_public_minute_buckets_out_of_61=slots, native_zero_reports=sum(int(r["people"]) == 0 for r in evaluation),
                absent_from_public=audit["missing_public_series"], targets=targets)


def run(bank, output):
    layer = bank / "L4"
    cfg = load(layer / "effective_config.json")
    source = Path(cfg["source"])
    require(not any(output.is_relative_to(p.resolve()) for p in (bank, source)), "Use a separate audit destination")
    seal = load(bank / "manifest.json")
    field_files = {name:h for name,h in seal["sha256"].items() if name.startswith("L4/")}
    require(set(field_files) == {p.relative_to(bank).as_posix() for p in layer.rglob("*") if p.is_file()},
            "Field package contains unexpected or missing files")
    for name, expected in field_files.items():
        require(digest(bank/name) == expected, f"Field packet hash changed at {name}")
    require(digest(bank/"public_index.json") == seal["sha256"]["public_index.json"], "Public index changed")
    index = {n for n in load(bank/"public_index.json")["input_files_only"] if n.startswith("L4/")}
    require(index == {n for n in field_files if "/public/" in n}, "Private contents in public field index")
    raw = {Path(p):h for p,h in seal["source_sha256"].items()
           if Path(p).is_relative_to(source) or Path(p).name == "build_paper_b_field_days.py"}
    require(raw and all(digest(p) == h for p,h in raw.items()), "Frozen source/exporter checksum failed")
    with TemporaryDirectory() as tmp:
        rebuilt = Path(tmp)
        export(cfg, source, rebuilt)
        for name, expected in field_files.items():
            if name != "L4/effective_config.json":
                require(digest(rebuilt/Path(name).relative_to("L4")) == expected, f"Source replay differs at {name}")
    holdout = load(HOLDOUT)
    days = cfg["days"]
    require(len(days) == len(set(days)) == 3 and not set(days).intersection(holdout["days"])
            and set(days) == {p.name for p in layer.iterdir() if p.is_dir()}, "Invalid whole-day split")
    rows = [inspect_day(layer, day, cfg, holdout["horizons_minutes"], holdout["target_window_minutes"]) for day in days]
    targets = [t for day in rows for t in day["targets"]]
    summary = {name:sum(d[name] for d in rows) for name in
               ("evaluator_rows_including_public","public_rows","history_rows_before_availability_filter","late_rows",
                "native_zero_reports")}
    summary.update(scheduled_report_bins=len(targets), eventual_reports=sum(t["reported_people"] is not None for t in targets),
                   reports_available_by_horizon=sum(t["available_by_horizon"] is True for t in targets))
    dump(output, dict(status="pass", bank_manifest_sha256=digest(bank/"manifest.json"), checked_field_files=len(field_files),
         source_files_checked=len(raw), whole_date_development_days=days, formal_test_tasks_in_original_bank=seal["formal_test_tasks"],
         comparison_holdout_dates=holdout["days"], comparison_holdout_registration_sha256=digest(HOLDOUT),
         source_replay="All daily CSVs, contracts and audits match the frozen raw export byte for byte.",
         clock="Camera reference time uses an upload proxy; LBS release uses max(data_time,input_time,created_at).",
         missing="Absent reports and empty truth windows remain missing. Empty minute buckets describe observed coverage only.",
         scoreable="One camera ROI count and two LBS estimates on their own spatial supports, using reported values.",
         unavailable_truth=dict(verified_site_population=None, verified_over_5000=None, delivered_field_action=None,
                                physical_queue_peaks=None, physical_throughput=None, pending_person_seconds=None,
                                paired_causal_intervention_effect=None, field_action_ranking=None),
         totals=summary, days=rows))
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bank", type=Path, default=BANK)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()
    print(run(args.bank.resolve(), args.output.resolve()))
