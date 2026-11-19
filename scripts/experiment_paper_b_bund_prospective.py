"""Run new balanced-demand histories, seal public-data predictions, then run the alternatives."""
import argparse
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import mean

from check_paper_b_baseline_t07 import frames,sha
from experiment_paper_b_baselines import load
from experiment_paper_b_bund_o3_transfer import gate,summarize
from package_paper_b_scene_bank import check_database
from paper_b_pilot import ROOT,CONSOLE,dump
from run_paper_b_bund_direction import prepare as native_prepare,run_one
from summarize_paper_b_bund_direction import command,restore_camera_rounding
from verify_paper_b_observation_contract import verify


def batch(jobs):
    with ThreadPoolExecutor(max_workers=2) as pool:
        running=[pool.submit(run_one,d,p) for d,p in jobs]
        for f in running:
            f.result()


def prepare(out):
    cfg=load(ROOT/"config/paper_b_bund_prospective_transfer.json")
    source=ROOT/cfg["source_panel"]
    out.mkdir(parents=True,exist_ok=False)
    dump(out/"registration.json",cfg)
    dump(out/"gate_registration.json",load(ROOT/cfg["camera_gate"]))
    jobs=[]
    for h in cfg["histories"]:
        d=out/h["id"]
        run=load(source/cfg["sources"][0]/"effective_config.json")
        run.update(seed=h["seed"],request_block_s=h["block_s"],horizon_s=2*h["block_s"]+10,
                   warmup_requests={"duration_s":h["warmup_s"],"per_level_per_s":h["warmup_rate"]})
        preset=out/"presets"/(h["id"]+".json")
        dump(preset,run)
        branches=native_prepare(d,preset)
        jobs.append((d,Path(branches[0])))
    batch(jobs)
    for d,p in jobs:
        projection=d/"projection"
        dump(projection/"manifest.json",{"branches":[str(p)]})
        command(["G:/Blender/blender.exe","--background","--threads","4","--python-exit-code","1","--python",
                 ROOT/"scripts/paper_b_visibility_blender.py","--","--experiment",projection],d/"projection.log")
        assert verify(p.parent/"observation_bundle.json")["passed"]
        vis=load(projection/"visibility/report.json")
        assert vis["camera_sha256"]==sha(ROOT/load(d/"effective_config.json")["camera_config"])
        assert vis["scene_sha256"]==sha(Path(vis["scene"]))


def predict(out):
    cfg=load(out/"registration.json")
    error=load(out/"gate_registration.json")
    panel=ROOT/cfg["source_panel"]
    protocol=load(panel/"registration.json")
    tables=load(panel/"service_pairs.json")
    actions=protocol["controls"]
    src={}
    for h in cfg["sources"]:
        public=ROOT/protocol["archive"]/h/"reference/two_way/observation_bundle.json"
        values={r["action"]:r for r in tables if r["history"]==h and r["horizon_s"]==protocol["horizon_s"]}
        assert set(values)==set(actions) and {r["public_sha256"] for r in values.values()}=={sha(public)}
        src[h]=(summarize(load(public),error["block_s"],error["blocks"]),
                {a:values[a]["delta_pending_person_s"] for a in actions})
    predictions={}
    for h in cfg["histories"]:
        d=out/h["id"]
        public=d/"reference/two_way/observation_bundle.json"
        features=summarize(load(public),error["block_s"],error["blocks"])
        checks={k:gate(v[0],features,error) for k,v in src.items()}
        closest=min(checks,key=lambda k:(checks[k]["mask_mismatch"],checks[k]["largest_scaled_error"]))
        claims={}
        for method in cfg["methods"]:
            relevant=[k for k in src if checks[k]["accepted"]] if method=="compatible_robust" else list(src)
            if method=="point":
                relevant=[closest]
            if not relevant:
                choice=None
            elif method=="maintain":
                choice=actions[0]
            else:
                costs=[src[k][1] for k in relevant]
                if method=="mean":
                    choice=min(actions,key=lambda a:mean(c[a] for c in costs))
                    benefit=-mean(c[choice] for c in costs)
                else:
                    choice=min(actions,key=lambda a:max(c[a]-min(c.values()) for c in costs))
                    benefit=-max(c[choice] for c in costs)
                if benefit<=protocol["material_service_difference_person_s"]:
                    choice=actions[0]
            claims[method]=choice
        predictions[h["id"]]=dict(public_sha256=sha(public),checks=checks,actions=claims)
    path=out/"predictions.json"
    if path.exists():
        raise FileExistsError(path)
    dump(path,predictions)
    dump(out/"seal.json",dict(predictions=sha(path),registration=sha(out/"registration.json"),
                              tolerances=sha(out/"gate_registration.json"),work=sha(panel/"service_pairs.json"),code=sha(Path(__file__))))


def check_seal(out):
    src=ROOT/load(out/"registration.json")["source_panel"]
    assert load(out/"seal.json")==dict(predictions=sha(out/"predictions.json"),registration=sha(out/"registration.json"),
          tolerances=sha(out/"gate_registration.json"),work=sha(src/"service_pairs.json"),code=sha(Path(__file__)))


def alternatives(out):
    check_seal(out)
    cfg=load(out/"registration.json")
    jobs=[]
    for h in cfg["histories"]:
        d=out/h["id"]
        jobs.extend((d,Path(p)) for p in load(d/"manifest.json")["branches"][1:])
    batch(jobs)


def score(out):
    check_seal(out)
    cfg=load(out/"registration.json")
    specs=load(ROOT/cfg["source_panel"]/"registration.json")
    preds=load(out/"predictions.json")
    results=[]
    certificates=[]
    for h in cfg["histories"]:
        name=h["id"]
        d=out/name
        run=load(d/"effective_config.json")
        manifest=load(d/"manifest.json")
        assert all(sha(ROOT/p)==v for p,v in manifest["input_hashes"].items())
        paths=[Path(p).parent for p in manifest["branches"]]
        restore_camera_rounding(d,paths,run)
        command([CONSOLE,"--project",CONSOLE.parent/"Examples/Journey_Simple.mm","--scriptfile",
                 ROOT/"scripts/verify_paper_b_replays_sdk.py"],d/"reopen.log",dict(os.environ,BUND_REPO=str(ROOT),PAPER_B_EXPERIMENT=str(d)))
        assert load(d/"replay_sdk_verification.json")["success"]
        base=frames(paths[0])
        cut=run["cutoff_s"]
        assert all(base[run["history_s"]][k]>base[0][k] for k in ("up_arrivals","down_arrivals"))
        ref_public=paths[0]/"observation_bundle.json"
        assert sha(ref_public)==preds[name]["public_sha256"] and verify(ref_public)["passed"]
        costs={}
        for b in paths:
            report=load(b/"run_report.json")
            assert load(b/"process_report.json")["exit_code"]==0 and report["success"] and not report["issues"]
            assert report["observed_gate_violations"]==0
            if b!=paths[0]:
                assert sum(report["rerouted"])>0
                assert any(n>0 and side==b.name.split("_")[0] and phase=="control" and ch==run["study_channel"]
                           for phase,ch,side,n in report["physical_entries"])
            assert report["history_sha256"]==load(paths[0]/"run_report.json")["history_sha256"]
            assert sha(b/"trajectories.csv")==sha(paths[0]/"trajectories.csv")
            rows=frames(b)
            assert [r["second"] for r in rows]==list(range(cut-run["history_s"],report["final_second"]+1))
            for r,s in zip(rows,base):
                assert r==s or r["second"]>cut
                assert (r["up_requests"],r["down_requests"])==(s["up_requests"],s["down_requests"])
                assert r["active"]+r["exited"]==6000
                assert r["unfinished_first_trips"]==r["up_requests"]+r["down_requests"]-r["up_arrivals"]-r["down_arrivals"]
            window=[r for r in rows if cut<r["second"]<=cut+specs["horizon_s"]]
            assert len(window)==specs["horizon_s"]
            costs[b.name]=sum(r["unfinished_first_trips"] for r in window)
            minimum=min(report["minimum_active"],check_database(b/"behavior.mmdb",1,report["final_second"]))
            assert minimum>5000
            certificates.append(dict(history=name,action=b.name,minimum=minimum,database_sha256=sha(b/"behavior.mmdb")))
        for method,a in preds[name]["actions"].items():
            loss=costs[a or specs["controls"][0]]
            delta=loss-costs[specs["controls"][0]]
            results.append(dict(history=name,method=method,direct=a is not None,service_delta=delta,
                                material_worsening=delta>specs["material_service_difference_person_s"],
                                service_regret=loss-min(costs.values())))
    dump(out/"score.json",results)
    dump(out/"certificates.json",certificates)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase",choices=["prepare","predict","alternatives","score"])
    p.add_argument("output",type=Path)
    args=p.parse_args()
    {"prepare":prepare,"predict":predict,"alternatives":alternatives,"score":score}[args.phase](args.output.resolve())
