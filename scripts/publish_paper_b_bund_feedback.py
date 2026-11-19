"""Deliver camera-local O3+F histories with receipt timestamps on policy-specific native trajectories."""
import argparse
from collections import Counter
import csv
import os
import shutil
from pathlib import Path

from check_paper_b_baseline_t07 import sha
from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT,CONSOLE,dump
from summarize_paper_b_bund_direction import command
from verify_paper_b_observation_contract import verify


def export(out, spec=None):
    if spec is None:
        spec=load(ROOT/"config/paper_b_bund_feedback_windows.json")
    out.mkdir(parents=True,exist_ok=False)
    dump(out/"registration.json",spec)
    source=ROOT/spec["source"]
    jobs=[]
    projection=[]
    for name in spec["histories"]:
        d=source/name
        cut=load(d/"effective_config.json")["cutoff_s"]
        for i,branch in enumerate(load(d/"manifest.json")["branches"]):
            b=Path(branch).parent
            assert load(b/"process_report.json")["exit_code"]==0 and load(b/"run_report.json")["success"]
            windows=[]
            for offset in spec["observed_offsets_s"]:
                dest=out/"projection_input"/name/f"p{i}"/str(offset)
                descriptor=dest/"run_config.json"
                dump(descriptor,dict(output_dir=str(dest),t0_s=cut+offset,history_s=spec["history_s"]))
                for report in ("run_report.json","process_report.json"):
                    shutil.copyfile(b/report,dest/report)
                projection.append(str(descriptor))
                windows.append(dict(folder=str(dest),observed_end=cut+offset,history_s=spec["history_s"]))
            jobs.append(dict(history=name,branch=i,database=str(b/"behavior.mmdb"),windows=windows))
    dump(out/"sources.json",jobs)
    dump(out/"manifest.json",dict(branches=projection))
    command([CONSOLE,"--project",CONSOLE.parent/"Examples/Journey_Simple.mm","--scriptfile",
             ROOT/"scripts/export_paper_b_feedback_frames_sdk.py"],out/"archive.log",dict(os.environ,PAPER_B_FEEDBACK_WINDOWS=str(out)))
    assert load(out/"archive_export.json")["success"]
    for job in jobs:
        first=job["windows"][0]
        clip=Path(first["folder"])/"trajectories.csv"
        start=first["observed_end"]-first["history_s"]-1
        native=Path(job["database"]).parent/"trajectories.csv"
        with native.open() as live,clip.open() as replay:
            original=(r for r in csv.DictReader(live) if float(r["time_s"])>=start)
            archived=csv.DictReader(replay)
            columns=("time_s","agent_id","x_m","y_m","z_m")
            for a,b in zip(original,archived,strict=True):
                assert all(float(a[key])==float(b[key]) for key in columns)
    command(["G:/Blender/blender.exe","--background","--threads","3","--python-exit-code","1","--python",
             ROOT/"scripts/paper_b_visibility_blender.py","--","--experiment",out],out/"visibility.log")


def publish(out):
    spec=load(out/"registration.json")
    vis=load(out/"visibility/report.json")
    assert vis["status"]=="complete" and vis["camera_sha256"]==sha(ROOT/"config/bund_reference.json")
    assert vis["scene_sha256"]==sha(Path(vis["scene"]))
    signed={r["path"]:r["observation_sha256"] for r in vis["branches"]}
    signatures={}
    counts={}
    records=[]
    for b in load(out/"sources.json"):
        name=b["history"]
        i=b["branch"]
        for offset,w in zip(spec["observed_offsets_s"],b["windows"]):
            folder=Path(w["folder"])
            raw=folder/"observation_bundle.json"
            assert sha(raw)==signed[str(folder)]
            bundle=load(raw)
            assert bundle["state_time"]==w["observed_end"]
            bundle["issue_time"]=bundle["state_time"]+spec["publish_lag_s"]
            bundle["publication_lag_s"]=spec["publish_lag_s"]
            # Release the whole short clip atomically; early rows are not available prior to delivery.
            for r in bundle["records"]:
                r["available_at"]=bundle["issue_time"]
            path=out/"public"/name/f"p{i}"/(str(offset)+".json")
            dump(path,bundle)
            assert verify(path)["passed"]
            cur=Counter(r["camera_id"] for r in bundle["records"] if r["observed_at"]==bundle["state_time"])
            signatures[name,i,offset]=sha(path)
            counts[name,i,offset]=cur
            records.append(dict(history=name,policy=i,offset=offset,observed_at=bundle["state_time"],
                           available_at=bundle["issue_time"],records=len(bundle["records"]),sha256=sha(path)))
    comparisons=[]
    for name in spec["histories"]:
        for offset in spec["observed_offsets_s"]:
            for i in (1,2):
                keys=name,i,offset
                base=name,0,offset
                common=counts[keys].keys() & counts[base].keys()
                assert common
                errors=[abs(counts[keys][cam]-counts[base][cam]) for cam in common]
                comparison=dict(history=name,offset=offset,identical=signatures[keys]==signatures[base],
                                common_cameras=len(common),different_counts=sum(x!=0 for x in errors),
                                mean_abs_count_difference=sum(errors)/len(errors))
                if offset==0:
                    assert comparison["identical"]
                comparisons.append(comparison)
    dump(out/"audit.json",dict(windows=records,comparisons=comparisons,simulation_calls=0))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase",choices=["export","publish"])
    p.add_argument("output",type=Path)
    args=p.parse_args()
    (export if args.phase=="export" else publish)(args.output.resolve())
