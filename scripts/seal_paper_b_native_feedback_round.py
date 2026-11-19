"""Check all completed branches, endpoint denominators and frozen outputs before reporting."""
import argparse
import csv
import sqlite3
from pathlib import Path

from check_paper_b_baseline_t07 import sha
from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT,dump


def seal(base):
    dynamic=base/"bund_controls_20261118_v2"
    future=base/"bund_prospective_20261118_v1"
    feedback=base/"native_feedback_20261118_v2"
    static=base/"native_commit_once_20261118_v1"
    replicas=base/"o3_replications_20261118_v1"
    windows=base/"bund_feedback_windows_20261118_v2"
    clusters=base/"cluster_scoring_20261118_v1"
    budget=base/"native_action_budget_20261118_v1"
    delivery=base/"delivery_recheck_20261118_v1"
    restore=base/"bund_restore_update_20261118_v1"
    screening=base/"screening_cost_20261119_v1"
    folders=[dynamic,future,feedback,static,replicas,windows,clusters,budget,delivery,restore,screening]
    inventory=[]
    for parent,dbname in [(dynamic,"behavior.mmdb"),(future,"behavior.mmdb"),(replicas,"behavior.mmdb"),
                          (feedback,"result.mmdb"),(static,"result.mmdb"),(restore,"behavior.mmdb"),
                          (screening,"result.mmdb")]:
        for dbfile in sorted(parent.rglob(dbname)):
            b=dbfile.parent
            bund=dbname=="behavior.mmdb"
            report=load(b/("run_report.json" if bund else "native.json"))
            proc=load(b/("process_report.json" if bund else "process.json"))
            assert report["success"] and proc["exit_code"]==0 and not report["issues"]
            with sqlite3.connect(dbfile.resolve().as_uri()+"?mode=ro",uri=True) as db:
                n,minimum=db.execute("select count(*),min(PopulationCount) from Population").fetchone()
                states=dict(db.execute("select EndState,count(*) from AgentInfo group by EndState"))
            assert n==report["final_second"]
            with (b/"frames.csv").open() as f:
                series=list(csv.DictReader(f))
            assert int(series[-1]["active"])==states[0]
            smallest=min(minimum,min(int(r["active"]) for r in series),states[0])
            assert smallest>5000
            inventory.append(dict(path=b.relative_to(base).as_posix(),directory=parent.name,
                                  simulated_seconds=n,minimum_population=smallest,wall_seconds=proc["elapsed_s"]))
    assert [sum(r["directory"]==p.name for r in inventory) for p in [dynamic,future,replicas,feedback,static,restore,screening]]==[4,6,8,30,18,4,2]
    assert len(load(screening/"scored.json")) == 60
    assert all(r["charge"] <= r["allowance"] for r in load(screening/"scored.json"))
    assert load(restore/"aggregate.json")["prefix_verified"]==4
    assert len(load(windows/"audit.json")["windows"])==18
    for p in (dynamic,future):
        assert len(load(p/"independent_archive_score.json"))==2
        assert load(p/"partition_summary.json")["windows"]["200"]["pairs"]==4
    assert len(load(future/"certificates.json"))==6 and len(load(future/"score.json"))==10
    assert len(load(future/"misspec_cadence/scores.json"))==24
    assert len(load(feedback/"scores.json"))==30 and len(load(static/"fixed_cells.json"))==18
    validation=load(replicas/"scores.json")["validation"]
    assert len(validation)==4
    calibration=load(replicas/"scales.json")["calibration"]
    sensitivity=[]
    for omitted in calibration:
        matches=[r["checks"][r["true_family"]] for r in calibration if r["id"]!=omitted["id"]]
        scale=max([1]+[m["largest_scaled_error"] for m in matches if m["observed"] and not m["mask_mismatch"]])
        selected=[[family for family,c in r["checks"].items() if c["observed"] and not c["mask_mismatch"]
                   and c["largest_scaled_error"]<=scale] for r in validation]
        sensitivity.append(dict(omitted_calibration=omitted["id"],factor=scale,
                                true_retained=sum(r["true_family"] in s for r,s in zip(validation,selected)),
                                other_retained=sum(any(f!=r["true_family"] for f in s) for r,s in zip(validation,selected))))
    assert len(load(budget/"scores.json")["summary"])==9
    assert load(delivery/"summary.json")["reused_native_runs"]==20
    path=future/"round_manifest.json"
    hashes={}
    for folder in folders:
        for f in sorted(folder.rglob("*")):
            if f==path or not f.is_file() or "__pycache__" in f.parts:
                continue
            if f.suffix in (".csv",".json",".py",".gz",".mmdb",".mm",".png"):
                hashes[f.relative_to(base).as_posix()]=sha(f)
    scripts=["experiment_paper_b_bund_dynamic_controls","experiment_paper_b_bund_o3_transfer",
             "experiment_paper_b_bund_prospective","experiment_paper_b_bund_misspec_cadence",
             "experiment_paper_b_delayed_native","experiment_paper_b_native_fixed_comparators",
             "audit_paper_b_bund_partition_load","verify_paper_b_bund_service_archive","calibrate_paper_b_o3_replications",
             "export_paper_b_feedback_frames_sdk","publish_paper_b_bund_feedback","compare_paper_b_clustered_endpoints",
             "paper_b_queue_feedback","plot_paper_b_native_feedback","experiment_paper_b_native_action_budget",
             "rescore_paper_b_delivery_uncertainty","experiment_paper_b_bund_restore_update","seal_paper_b_native_feedback_round",
             "resume_paper_b_frozen_bund_batches","measure_paper_b_screening_cost"]
    result=dict(complete_native=len(inventory),minimum_active=min(r["minimum_population"] for r in inventory),
                formal_T10_scored=0,formal_T11_scored=0,failed_native_smoke_excluded=1,
                native_branches=inventory,leave_one_calibration_out=sensitivity,sha256=hashes,
                analysis_code={s:sha(ROOT/"scripts"/(s+".py")) for s in scripts})
    if path.exists():
        assert load(path)==result
    else:
        dump(path,result)
    print(len(inventory),"verified complete native branches;",len(hashes),"hashed artifacts; minimum",result["minimum_active"])


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("base",type=Path)
    seal(p.parse_args().base.resolve())
