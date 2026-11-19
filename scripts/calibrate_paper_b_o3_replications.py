"""Calibrate joint public-history error on independent native predecision replays."""
import argparse
import os
from pathlib import Path

from check_paper_b_baseline_t07 import sha
from experiment_paper_b_baselines import load
from experiment_paper_b_bund_o3_transfer import summarize,gate
from experiment_paper_b_bund_prospective import batch
from package_paper_b_scene_bank import check_database
from paper_b_pilot import ROOT,CONSOLE,dump
from run_paper_b_bund_direction import prepare
from summarize_paper_b_bund_direction import command,restore_camera_rounding
from verify_paper_b_observation_contract import verify


def simulate(out,split):
    if split=="calibration":
        out.mkdir(parents=True,exist_ok=False)
        dump(out/"registration.json",load(ROOT/"config/paper_b_o3_replication.json"))
    else:
        assert sha(out/"scales.json")==load(out/"seal.json")["scales"]
    reg=load(out/"registration.json")
    jobs=[]
    for row in reg["histories"]:
        if row["split"]!=split:
            continue
        cfg=load(ROOT/reg["source"]/row["family"]/"effective_config.json")
        cfg.update(seed=row["seed"],history_only=True)
        preset=out/"presets"/(row["id"]+".json")
        dump(preset,cfg)
        d=out/row["id"]
        branches=prepare(d,preset)
        jobs.append((d,Path(branches[0])))
    batch(jobs)
    projection=out/("projection_"+split)
    dump(projection/"manifest.json",dict(branches=[str(p) for _,p in jobs]))
    command(["G:/Blender/blender.exe","--background","--threads","3","--python-exit-code","1","--python",
             ROOT/"scripts/paper_b_visibility_blender.py","--","--experiment",projection],projection/"projection.log")
    vis=load(projection/"visibility/report.json")
    assert vis["status"]=="complete" and sha(Path(vis["scene"]))==vis["scene_sha256"]
    assert vis["camera_sha256"]==sha(ROOT/"config/bund_reference.json")
    outputs={}
    for d,p in jobs:
        cfg=load(d/"effective_config.json")
        b=p.parent
        report=load(b/"run_report.json")
        assert report["success"] and report["final_second"]==cfg["cutoff_s"] and report["rerouted"]==[0,0]
        assert load(b/"process_report.json")["exit_code"]==0
        assert all(sha(ROOT/name)==v for name,v in load(d/"manifest.json")["input_hashes"].items())
        minimum=check_database(b/"behavior.mmdb",1,cfg["cutoff_s"])
        restore_camera_rounding(d,[b],cfg)
        command([CONSOLE,"--project",CONSOLE.parent/"Examples/Journey_Simple.mm","--scriptfile",ROOT/"scripts/verify_paper_b_replays_sdk.py"],
                d/"reopen.log",dict(os.environ,BUND_REPO=str(ROOT),PAPER_B_EXPERIMENT=str(d)))
        assert load(d/"replay_sdk_verification.json")["success"]
        public=b/"observation_bundle.json"
        assert verify(public)["passed"]
        outputs[d.name]=dict(public_sha256=sha(public),minimum=min(minimum,report["minimum_active"]),terminal=report["final_second"])
    dump(out/(split+"_verified.json"),outputs)


def residuals(out,split):
    cfg=load(out/"registration.json")
    ops=load(ROOT/cfg["gate"])
    def stats(public):
        return summarize(load(public),ops["block_s"],ops["blocks"])
    hist=load(out/(split+"_verified.json"))
    folder=Path("reference/two_way/observation_bundle.json")
    sources={s:stats(ROOT/cfg["source"]/s/folder) for s in ("Hcal","Hcheck")}
    results=[]
    for row in cfg["histories"]:
        if row["split"]!=split:
            continue
        path=out/row["id"]/folder
        assert sha(path)==hist[row["id"]]["public_sha256"]
        data=stats(path)
        checks={s:gate(v,data,ops) for s,v in sources.items()}
        results.append(dict(id=row["id"],true_family=row["family"],checks=checks,exact=[
            s for s in sources if sha(path)==sha(ROOT/cfg["source"]/s/folder)]))
    return results


def fit(out):
    rows=residuals(out,"calibration")
    matches=[r["checks"][r["true_family"]] for r in rows]
    comparable=[r["largest_scaled_error"] for r in matches if r["observed"] and not r["mask_mismatch"]]
    if not comparable:
        raise ValueError("No matched calibration replay has a comparable support")
    scale=max(1,*comparable)
    dump(out/"scales.json",dict(multiplier=scale,calibration=rows,calibration_mask_failures=len(rows)-len(comparable)))
    dump(out/"seal.json",dict(scales=sha(out/"scales.json"),registration=sha(out/"registration.json"),code=sha(Path(__file__))))


def score(out):
    assert load(out/"seal.json")==dict(scales=sha(out/"scales.json"),registration=sha(out/"registration.json"),code=sha(Path(__file__)))
    scale=load(out/"scales.json")["multiplier"]
    rows=residuals(out,"validation")
    for r in rows:
        for label,factor in [("old",1),("replicate_calibrated",scale)]:
            r[label]=[s for s,c in r["checks"].items() if c["observed"] and not c["mask_mismatch"] and c["largest_scaled_error"]<=factor]
    totals=[]
    for method in ("exact","old","replicate_calibrated"):
        totals.append(dict(method=method,histories=len(rows),true_retained=sum(r["true_family"] in r[method] for r in rows),
                           other_retained=sum(any(s!=r["true_family"] for s in r[method]) for r in rows),
                           empty=sum(not r[method] for r in rows),both=sum(len(r[method])==2 for r in rows)))
    dump(out/"scores.json",dict(multiplier=scale,validation=rows,summary=totals))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase",choices=["calibration","fit","validation","score"])
    p.add_argument("output",type=Path)
    a=p.parse_args()
    path=a.output.resolve()
    if a.phase in ("calibration","validation"):
        simulate(path,a.phase)
    else:
        (fit if a.phase=="fit" else score)(path)
