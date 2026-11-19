"""Audit fixed, already registered protective guidance options on dynamic baseline histories."""
import argparse
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from check_paper_b_baseline_t07 import frames, sha
from experiment_paper_b_baselines import load
from package_paper_b_scene_bank import check_database
from paper_b_pilot import ROOT,CONSOLE,dump
from run_paper_b_bund_direction import prepare,run_one
from summarize_paper_b_bund_direction import command,restore_camera_rounding
from verify_paper_b_observation_contract import verify


def run(out):
    protocol=load(ROOT/"config/paper_b_bund_dynamic_controls.json")
    out.mkdir(parents=True,exist_ok=False)
    dump(out/"registration.json",protocol)
    jobs=[]
    for h in protocol["histories"]:
        orig=ROOT/protocol["archive"]/h
        cfg=load(orig/"effective_config.json")
        assert cfg["world_first_rates_up_down"]=={"reference":protocol["reference_first_rates"]}
        cfg["controls"]=protocol["controls"]
        preset=out/"presets"/(h+".json")
        dump(preset,cfg)
        d=out/h
        branches=[Path(p) for p in prepare(d,preset)]
        assert [p.parent.name for p in branches]==protocol["controls"]
        manifest=load(d/"manifest.json")
        manifest["branches"][0]=str(orig/"reference/two_way/run_config.json")
        manifest["reused_baseline"]=True
        manifest["native_budget"]=len(branches)-1
        dump(d/"manifest.json",manifest)
        jobs.extend((d,p) for p in branches[1:])
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures=[pool.submit(run_one,d,p) for d,p in jobs]
        for f in futures:
            f.result()


def audit(out):
    protocol=load(out/"registration.json")
    ref=ROOT/protocol["archive"]
    expected={r["history"]:r["public_sha256"] for r in load(ref/"audit.json")}
    rows=[]
    for h in protocol["histories"]:
        d=out/h
        cfg=load(d/"effective_config.json")
        orig=ref/h
        prior=load(orig/"effective_config.json")
        assert {k for k in cfg if cfg[k]!=prior[k]}=={"controls"}
        manifest=load(d/"manifest.json")
        assert all(sha(ROOT/p)==v for p,v in manifest["input_hashes"].items())
        paths=[Path(p).parent for p in manifest["branches"]]
        source=paths[0]
        assert sha(source/"observation_bundle.json")==expected[h] and verify(source/"observation_bundle.json")["passed"]
        assert sha(d/"geometry/visitors.json")==sha(orig/"geometry/visitors.json")
        vis=load(orig/"visibility/report.json")
        assert vis["camera_sha256"]==sha(ROOT/cfg["camera_config"]) and vis["scene_sha256"]==sha(Path(vis["scene"]))
        restore_camera_rounding(d,paths[1:],cfg)
        command([CONSOLE,"--project",CONSOLE.parent/"Examples/Journey_Simple.mm","--scriptfile",
                 ROOT/"scripts/verify_paper_b_replays_sdk.py"],d/"reopen.log",dict(os.environ,BUND_REPO=str(ROOT),PAPER_B_EXPERIMENT=str(d)))
        assert load(d/"replay_sdk_verification.json")["success"]
        cut=cfg["cutoff_s"]
        baseline=frames(source)
        for b in paths:
            r=load(b/"run_report.json")
            assert r["success"] and not r["issues"] and r["observed_gate_violations"]==0
            assert load(b/"process_report.json")["exit_code"]==0
            assert r["history_sha256"]==load(source/"run_report.json")["history_sha256"]
            assert sha(b/"trajectories.csv")==sha(source/"trajectories.csv")
            series=frames(b)
            assert [v["second"] for v in series]==list(range(cut-cfg["history_s"],cut+cfg["horizon_s"]+1))
            assert all(v==u for v,u in zip(series,baseline) if v["second"]<=cut)
            for v,u in zip(series,baseline):
                assert (v["up_requests"],v["down_requests"])==(u["up_requests"],u["down_requests"])
                assert v["up_requests"]+v["down_requests"]==v["unfinished_first_trips"]+v["up_arrivals"]+v["down_arrivals"]
                assert v["active"]+v["exited"]==6000
            if b!=source:
                assert sum(r["rerouted"])>0
                allowed=b.name.split("_")[0]
                assert sum(n for phase,ch,side,n in r["physical_entries"] if phase=="control" and ch==cfg["study_channel"] and side==allowed)>0
            minimum=min(r["minimum_active"],check_database(b/"behavior.mmdb",1,r["final_second"]))
            assert minimum>5000
            for horizon in [*protocol["secondary_windows_s"],protocol["horizon_s"]]:
                change=sum(v["unfinished_first_trips"]-u["unfinished_first_trips"] for v,u in zip(series,baseline) if cut<v["second"]<=cut+horizon)
                rows.append(dict(history=h,action=b.name,horizon_s=horizon,delta_pending_person_s=change,
                                 minimum_population=minimum,public_sha256=expected[h],database_sha256=sha(b/"behavior.mmdb")))
    dump(out/"service_pairs.json",rows)
    primary=[r["delta_pending_person_s"] for r in rows if r["horizon_s"]==protocol["horizon_s"] and r["action"]!="two_way"]
    band=protocol["material_service_difference_person_s"]
    dump(out/"aggregate.json",dict(histories=len(expected),new_branches=len(primary),smallest_active=min(r["minimum_population"] for r in rows),
                                  primary_service_band=band,paired_service_range=[min(primary),max(primary)],
                                  inside_band=sum(abs(x)<=band for x in primary),improved_beyond_band=sum(x < -band for x in primary),
                                  worsened_beyond_band=sum(x>band for x in primary),formal_tasks=0))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase",choices=["run","audit"])
    p.add_argument("output",type=Path)
    args=p.parse_args()
    (run if args.phase=="run" else audit)(args.output.resolve())
