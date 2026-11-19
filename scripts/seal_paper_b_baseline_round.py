"""Check and hash completed development evidence across the baseline pilot and follow-ups."""
import argparse
import csv
import hashlib
from collections import Counter
from pathlib import Path

from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT,dump


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def seal(out):
    evidence=["pilot_closeout.json","boundary_repeats/paired_results.csv","history_transfer/validation.json",
              "recovery/recovery_results.csv","bund_histories/audit.json","field_observation_check.json",
              "analytic_budget_check/query_costs.csv","native_branch_costs.csv","admissible_actions.csv",
              "region_comparisons.csv","window_checks.csv","queue_and_recovery.png","method_query_costs.csv",
              "feedback_analytic/scores.csv"]
    assert all((out/name).is_file() for name in evidence)
    stages=Counter()
    minima=[]
    for f in sorted(out.rglob("native.json")):
        stage=f.relative_to(out).parts[0]
        r=load(f)
        assert r["success"] and load(f.parent/"process.json")["exit_code"]==0 and r["min_active"]>5000
        stages[stage]+=1
        minima.append(r["min_active"])
    for f in sorted(out.rglob("process_report.json")):
        r=load(f.parent/"run_report.json")
        assert r["success"] and load(f)["exit_code"]==0 and r["minimum_active"]>5000
        stages[f.relative_to(out).parts[0]]+=1
        minima.append(r["minimum_active"])
    assert stages==dict(work=15,evaluation=15,prior=6,T07=2,boundary_repeats=16,history_transfer=10,
                        recovery=6,bund_histories=2)
    for f in (out/"bund_histories").glob("H*/replay_sdk_verification.json"):
        assert load(f)["success"]
    histories=load(out/"bund_histories/audit.json")
    assert len(histories)==2
    for kind in ("analytic","native"):
        d=out/"decisions"/kind
        s=load(d/"seal.json")
        assert sha(d/"predictions.json")==s["sha256"] and sha(out/"registration.json")==s["registration_sha256"]
        for name,h in s["code_sha256"].items():
            assert sha(d/"source_snapshot"/name)==h
    with (out/"recovery/recovery_results.csv").open() as f:
        assert len(list(csv.DictReader(f)))==18
    files=sorted([p for p in out.rglob("*") if p.is_file() and
                 p.suffix.lower() in (".json",".csv",".gz",".mm",".mmdb",".py",".png") and p.name!="round_manifest.json"])
    code_names=["run_paper_b_baseline_development","audit_paper_b_baseline_development","paper_b_baseline_decisions",
                "experiment_paper_b_baselines","compare_paper_b_analytic_budgets","repeat_paper_b_baseline_boundary",
                "probe_paper_b_history_transfer","check_paper_b_baseline_recovery","check_paper_b_baseline_t07",
                "probe_paper_b_bund_histories","audit_paper_b_baseline_field_days","summarize_paper_b_baseline_pilot",
                "plot_paper_b_baseline_development","experiment_paper_b_feedback_analytic","seal_paper_b_baseline_round"]
    dump(out/"round_manifest.json",dict(split="development",formal_tasks_scored=0,native_runs=dict(stages),
             total_runs=sum(stages.values()),minimum_active=min(minima),files=len(files),
             eligibility=dict(analytic_decision_rules="checked",anonymous_paired_actions="checked",
                bund_extra_usable_baseline_histories=sum(h["qualifies"] for h in histories),
                formal_method_comparison="not released: no paired candidate action data on independent dynamic Bund histories, no calibrated main operating point",
                field_intervention_effect="unavailable: no verified execution log and identifiable counterfactual"),
             source_sha256={name:sha(ROOT/"scripts"/(name+".py")) for name in code_names},
             data_sha256={p.relative_to(out).as_posix():sha(p) for p in files}))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    seal(parser.parse_args().out.resolve())
