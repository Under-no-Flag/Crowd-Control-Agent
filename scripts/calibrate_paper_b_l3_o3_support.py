"""Independently calibrate and test the existing L3 O3 gate on history-only native replays."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from math import isfinite
from pathlib import Path

from check_paper_b_baseline_t07 import frames
from experiment_paper_b_bund_o3_transfer import gate, summarize
from package_paper_b_scene_bank import check_database
from paper_b_pilot import ROOT
from run_paper_b_bund_direction import load,prepare,run_one,sha
from run_paper_b_l3_shared_service import unchanged
from summarize_paper_b_bund_direction import command
from verify_paper_b_observation_contract import verify


CONFIG = ROOT/"config/paper_b_l3_o3_recalibration.json"


def group(spec,phase):
    return [(family,seed) for family,seeds in spec[phase+"_seeds"].items() for seed in seeds]


def register(spec,out):
    parent = load(ROOT/spec["parent"])
    seeds = [s for phase in ("calibration","test") for f,s in group(spec,phase)]
    assert len(set(seeds)) == len(seeds)==24 and not set(seeds) & {h["seed"] for h in parent["histories"]}
    files=[CONFIG,Path(__file__),ROOT/spec["parent"],ROOT/parent["observation_gate"],
           ROOT/"scripts/experiment_paper_b_bund_o3_transfer.py",ROOT/"scripts/paper_b_visibility_blender.py",
           ROOT/"scripts/paper_b_bund_direction_sdk.py",ROOT/"scripts/run_paper_b_bund_direction.py",
           ROOT/"scripts/paper_b_observations.py",ROOT/"scripts/verify_paper_b_observation_contract.py"]
    files.extend(ROOT/p for p in spec["families"].values())
    for w in spec["work_histories"]:
        files.append(ROOT/parent["work_initial"]/w/"reference/two_way/observation_bundle.json")
    unchanged(out/"registration.json",dict(spec=spec,hashes={str(p.relative_to(ROOT)):sha(p) for p in files}))


def simulate(spec,out,phase):
    register(spec,out)
    if phase == "test":
        verify_calibration(out)
    jobs = []
    for family,seed in group(spec,phase):
        model = load(ROOT/spec["families"][family])
        model.update(seed=seed,history_only=True,controls=["two_way"])
        d=out/"native"/phase/str(seed)
        preset=out/"presets"/f"{seed}.json"
        unchanged(preset,model)
        if not (d/"manifest.json").is_file():
            prepare(d,preset)
        manifest=load(d/"manifest.json")
        assert len(manifest["branches"])==1 and all(sha(ROOT/p)==v for p,v in manifest["input_hashes"].items())
        branch=Path(manifest["branches"][0])
        if (branch.parent/"process_report.json").exists():
            assert load(branch.parent/"process_report.json")["exit_code"]==0 and load(branch.parent/"run_report.json")["success"]
        else:
            jobs.append((d,branch))
    with ThreadPoolExecutor(max_workers=3) as pool:
        futures=[pool.submit(run_one,d,branch) for d,branch in jobs]
        for f in futures:
            f.result()


def project(spec,out,phase):
    d=out/"native"/(phase+"_projection")
    branches = [load(out/"native"/phase/str(s)/"manifest.json")["branches"][0] for family,s in group(spec,phase)]
    unchanged(d/"manifest.json",dict(branches=branches))
    command(["G:/Blender/blender.exe","--background","--threads","4","--python-exit-code","1","--python",
             ROOT/"scripts/paper_b_visibility_blender.py","--","--experiment",d],d/"render.log")


def evaluate_histories(spec,out,phase):
    parent=load(ROOT/spec["parent"])
    opts=load(ROOT/parent["observation_gate"])
    features=lambda packet:summarize(load(packet),opts["block_s"],opts["blocks"])
    work={w:features(ROOT/parent["work_initial"]/w/"reference/two_way/observation_bundle.json") for w in spec["work_histories"]}
    vis=load(out/"native"/(phase+"_projection")/"visibility/report.json")
    assert vis["status"]=="complete" and vis["scene_sha256"]==sha(Path(vis["scene"]))
    assert vis["camera_sha256"]==sha(ROOT/"config/bund_reference.json")
    hashes={r["path"]:r["observation_sha256"] for r in vis["branches"]}
    assert len(hashes)==len(group(spec,phase))
    rows=[]
    for family,seed in group(spec,phase):
        d=out/"native"/phase/str(seed)
        b=d/"reference/two_way"
        model=load(d/"effective_config.json")
        expected=load(ROOT/spec["families"][family])
        expected.update(seed=seed,history_only=True,controls=["two_way"])
        assert model==expected
        cutoff=model["cutoff_s"]
        rep=load(b/"run_report.json")
        assert rep["success"] and not rep["issues"] and rep["final_second"]==cutoff
        assert load(b/"process_report.json")["exit_code"]==0
        trail=frames(b)
        assert [r["second"] for r in trail]==list(range(cutoff-model["history_s"],cutoff+1))
        assert all(r["active"]+r["exited"]==6000 for r in trail)
        assert all(trail[-1][k]>trail[0][k] for k in ("up_arrivals","down_arrivals"))
        minimum=check_database(b/"behavior.mmdb",1,cutoff)
        assert minimum==rep["minimum_active"] and minimum>5000
        packet=b/"observation_bundle.json"
        assert sha(packet)==hashes[str(b)] and verify(packet)["passed"]
        val=features(packet)
        comp={w:gate(a,val,opts) for w,a in work.items()}
        rows.append(dict(seed=seed,family=family,minimum=minimum,cutoff=cutoff,checks=comp,
                         database_sha256=sha(b/"behavior.mmdb"),packet_sha256=sha(packet)))
    return rows


def residual(result):
    if result["mask_mismatch"] or not result["observed"]:
        return float("inf")
    return result["largest_scaled_error"]


def calibrate(spec,out):
    rows=evaluate_histories(spec,out,"calibration")
    thresholds={}
    for w in spec["work_histories"]:
        ranks=sorted(residual(r["checks"][w]) for r in rows if r["family"]==w)
        assert len(ranks)==9
        thresholds[w]=ranks[-1] if isfinite(ranks[-1]) else None
    unchanged(out/"calibration_scores.json",rows)
    unchanged(out/"thresholds.json",thresholds)
    unchanged(out/"calibration_seal.json",{f:sha(out/f) for f in ("registration.json","calibration_scores.json","thresholds.json")})


def verify_calibration(out):
    assert load(out/"calibration_seal.json")=={f:sha(out/f) for f in ("registration.json","calibration_scores.json","thresholds.json")}


def evaluate(spec,out):
    verify_calibration(out)
    thresholds=load(out/"thresholds.json")
    rows=evaluate_histories(spec,out,"test")
    for r in rows:
        d=out/"native/test"/str(r["seed"])
        assert (d/"effective_config.json").stat().st_mtime_ns >= (out/"calibration_seal.json").stat().st_mtime_ns
        r["original"]=[w for w,v in r["checks"].items() if v["accepted"]]
        r["calibrated"]=[w for w,v in r["checks"].items() if thresholds[w] is not None and residual(v)<=thresholds[w]]
    summary={}
    for label in ("original","calibrated"):
        known=[r for r in rows if r["family"] in spec["work_histories"]]
        other=[r for r in rows if r["family"] not in spec["work_histories"]]
        summary[label]=dict(correct_family_retained=sum(r["family"] in r[label] for r in known),supported_events=len(known),
                            any_false_family_known=sum(any(w!=r["family"] for w in r[label]) for r in known),
                            out_of_library_accepted=sum(bool(r[label]) for r in other),out_of_library_events=len(other),
                            multiple=sum(len(r[label])>1 for r in rows),empty=sum(not r[label] for r in rows))
    unchanged(out/"test_scores.json",rows)
    unchanged(out/"summary.json",summary)
    cal=load(out/"calibration_scores.json")
    unchanged(out/"verification.json",dict(calibration=len(cal),held_out=len(rows),minimum=min(r["minimum"] for r in cal+rows),
              archive_hashes=len({r["database_sha256"] for r in cal+rows}),
              hashes={f:sha(out/f) for f in ("calibration_seal.json","test_scores.json","summary.json")}))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase",choices=["calibration","test"])
    phase=parser.parse_args().phase
    spec=load(CONFIG)
    out=ROOT/spec["panel"]
    simulate(spec,out,phase)
    project(spec,out,phase)
    (calibrate if phase=="calibration" else evaluate)(spec,out)
