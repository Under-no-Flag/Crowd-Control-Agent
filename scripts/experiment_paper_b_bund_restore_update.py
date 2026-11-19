"""A single native feedback update via exact common-prefix replay on the Bund geometry."""
import argparse
import os
from pathlib import Path
from statistics import mean

from check_paper_b_baseline_t07 import frames,sha
from experiment_paper_b_baselines import load
from experiment_paper_b_bund_o3_transfer import summarize
from experiment_paper_b_bund_prospective import batch
from paper_b_pilot import ROOT,CONSOLE,dump
from run_paper_b_bund_direction import prepare
from summarize_paper_b_bund_direction import command,restore_camera_rounding
from verify_paper_b_bund_service_archive import reconstruct


def counts(path,issue):
    bundle=load(path)
    assert bundle["issue_time"]<=issue and all(r["available_at"]<=issue for r in bundle["records"])
    result={}
    for r in bundle["records"]:
        if r["observed_at"]==bundle["state_time"]:
            cam=r["camera_id"]
            result[cam]=result.get(cam,0)+1
    return result


def freeze(out):
    cfg=load(ROOT/"config/paper_b_bund_restore_update.json")
    out.mkdir(parents=True,exist_ok=False)
    dump(out/"registration.json",cfg)
    source=ROOT/cfg["source"]
    reg=load(source/"registration.json")
    packets=ROOT/cfg["feedback"]
    f=load(packets/"registration.json")
    signed={(r["history"],r["policy"],r["offset"]):r["sha256"] for r in load(packets/"audit.json")["windows"]}
    decisions=[]
    for h in cfg["histories"]:
        cut=load(source/h/"effective_config.json")["cutoff_s"]
        orig=ROOT/reg["archive"]/h/"reference/two_way/observation_bundle.json"
        before=summarize(load(orig),20,3)
        offset=cfg["observed_offset_s"]
        issue=cut+offset+f["publish_lag_s"]
        for i,a in enumerate(reg["controls"][1:],1):
            public=packets/"public"/h/f"p{i}"
            paths=[public/(str(t)+".json") for t in (0,offset)]
            assert [sha(p) for p in paths]==[signed[h,i,t] for t in (0,offset)]
            first,last=[counts(p,issue) for p in paths]
            cameras=[c for c in first.keys() & last.keys() if all(v[0] is not None for v in before[c][-2:])]
            disagreements=sum((last[c]-first[c])*(before[c][-1][0]-before[c][-2][0])<0 for c in cameras)
            restore=not cameras or 2*disagreements>len(cameras)
            decisions.append(dict(history=h,initial=a,index=i,issue=issue,effective=issue+cfg["action_wait_s"],
                                  samples_sha256=[sha(p) for p in paths],channels=len(cameras),opposing=disagreements,
                                  restore=restore))
    dump(out/"decisions.json",decisions)
    dump(out/"seal.json",dict(decisions=sha(out/"decisions.json"),registration=sha(out/"registration.json"),code=sha(Path(__file__))))


def seal_check(out):
    assert load(out/"seal.json")==dict(decisions=sha(out/"decisions.json"),registration=sha(out/"registration.json"),code=sha(Path(__file__)))


def run(out):
    seal_check(out)
    cfg=load(out/"registration.json")
    source=ROOT/cfg["source"]
    decisions=load(out/"decisions.json")
    jobs=[]
    for h in cfg["histories"]:
        matched=load(source/h/"effective_config.json")
        timings={r["effective"]-matched["cutoff_s"] for r in decisions if r["history"]==h}
        assert len(timings)==1
        duration=timings.pop()
        assert 0<duration<matched["control_s"]
        matched["control_s"]=duration
        preset=out/"presets"/(h+".json")
        dump(preset,matched)
        d=out/h
        paths=prepare(d,preset)
        manifest=load(d/"manifest.json")
        manifest["branches"][0]=load(source/h/"manifest.json")["branches"][0]
        manifest["native_budget"]=2
        dump(d/"manifest.json",manifest)
        jobs.extend((d,Path(p)) for p in paths[1:])
    batch(jobs)


def score(out):
    seal_check(out)
    cfg=load(out/"registration.json")
    source=ROOT/cfg["source"]
    official=load(source/"registration.json")
    feedback=ROOT/cfg["feedback"]
    previous=load(source/"independent_archive_score.json")
    registered=load(out/"decisions.json")
    results=[]
    packets=[]
    for h in cfg["histories"]:
        d=out/h
        run=load(d/"effective_config.json")
        manifest=load(d/"manifest.json")
        assert all(sha(ROOT/p)==v for p,v in manifest["input_hashes"].items())
        paths=[Path(p).parent for p in manifest["branches"]]
        restore_camera_rounding(d,paths[1:],run)
        command([CONSOLE,"--project",CONSOLE.parent/"Examples/Journey_Simple.mm","--scriptfile",ROOT/"scripts/verify_paper_b_replays_sdk.py"],
                d/"reopen.log",dict(os.environ,BUND_REPO=str(ROOT),PAPER_B_EXPERIMENT=str(d)))
        assert load(d/"replay_sdk_verification.json")["success"]
        for r in [v for v in registered if v["history"]==h]:
            a=r["initial"]
            b=d/"reference"/a
            orig=source/h/"reference"/a
            rep=load(b/"run_report.json")
            assert rep["success"] and not rep["issues"] and rep["observed_gate_violations"]==0
            assert sum(rep["rerouted"])>0 and load(b/"process_report.json")["exit_code"]==0
            series,old=frames(b),frames(orig)
            assert len(old)==len(series) and all(v==u for v,u in zip(series,old) if v["second"]<=r["effective"])
            assert all((v["up_requests"],v["down_requests"])==(u["up_requests"],u["down_requests"]) for v,u in zip(series,old))
            assert all(v["active"]+v["exited"]==6000 for v in series)
            # Export the exact pre-update frame window that generated the decision, on the updated trajectory.
            window=out/"prefix"/h/a
            window.mkdir(parents=True,exist_ok=True)
            packets.append(dict(database=str(b/"behavior.mmdb"),windows=[dict(folder=str(window),history_s=3,
                                  observed_end=run["cutoff_s"]+cfg["observed_offset_s"])]))
            burden=reconstruct(b,run,official["horizon_s"])["burden"]
            unchanged=previous[h][a]["burden"]
            recovered=sum(n for phase,ch,side,n in rep["physical_entries"] if phase=="recovery" and ch==run["study_channel"] and side!=a.split("_")[0])
            results.append(dict(history=h,index=r["index"],initial=a,restore=r["restore"],recovered_direction_entries=recovered,
                                early_minus_continue=burden-unchanged,executed_minus_continue=(burden-unchanged if r["restore"] else 0),
                                min_active=rep["minimum_active"],switches_continue=2,switches_early=2))
    dump(out/"sources.json",packets)
    command([CONSOLE,"--project",CONSOLE.parent/"Examples/Journey_Simple.mm","--scriptfile",ROOT/"scripts/export_paper_b_feedback_frames_sdk.py"],
            out/"prefix.log",dict(os.environ,PAPER_B_FEEDBACK_WINDOWS=str(out)))
    assert load(out/"archive_export.json")["success"]
    for r in results:
        p0=feedback/"projection_input"/r["history"]/f"p{r['index']}"/str(cfg["observed_offset_s"])/"trajectories.csv"
        p1=out/"prefix"/r["history"]/r["initial"]/"trajectories.csv"
        assert sha(p0)==sha(p1)
    dump(out/"paired_scores.json",results)
    dump(out/"aggregate.json",dict(updates=len(results),early_realized=sum(r["restore"] for r in results),
                  observed_restore_mean_delta=mean(r["executed_minus_continue"] for r in results),
                  precommitted_early_mean_delta=mean(r["early_minus_continue"] for r in results),
                  observed_restore_range=[min(r["executed_minus_continue"] for r in results),max(r["executed_minus_continue"] for r in results)],
                  prefix_verified=len(results),early_with_observed_reopening=sum(r["recovered_direction_entries"]>0 for r in results)))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase",choices=["freeze","run","score"])
    p.add_argument("output",type=Path)
    a=p.parse_args()
    {"freeze":freeze,"run":run,"score":score}[a.phase](a.output.resolve())
