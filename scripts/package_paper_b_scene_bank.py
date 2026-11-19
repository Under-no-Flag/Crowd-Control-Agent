"""Publish causal inputs separately from branch evidence and seal reusable scene files."""
import argparse
import csv
import gzip
import hashlib
import io
import json
import shutil
import sqlite3
from collections import Counter
from datetime import datetime
from pathlib import Path

from paper_b_pilot import ROOT, dump
from verify_paper_b_observation_contract import verify


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def check_database(path, cutoff, duration):
    with sqlite3.connect(path.resolve().as_uri()+"?mode=ro",uri=True) as db:
        assert db.execute("pragma quick_check").fetchone()==("ok",)
        n,lo,hi,minimum=db.execute("select count(*),min(FrameNumber),max(FrameNumber),min(PopulationCount) "
                                    "from Population where FrameNumber>=?",(cutoff-1,)).fetchone()
        assert (n,lo,hi)==(duration-cutoff+1,cutoff-1,duration-1) and minimum>5000
        return minimum


def counts_file(path, times, sensors, counts):
    with path.open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f)
        w.writerow(["observed_at_s","available_at_s","sensor","visible_people","negative_to_positive","positive_to_negative"])
        for t in times:
            for sensor in sensors:
                w.writerow([t,t,sensor,*[counts[t,sensor,key] for key in ("n","pos","neg")]])


def add_track(counts,previous,t,sensor,track,axis):
    key=sensor,track
    old=previous.get(key)
    counts[t,sensor,"n"]+=1
    if old and old[0]==t-1:
        if old[1]<0<=axis:
            counts[t,sensor,"pos"]+=1
        elif old[1]>=0>axis:
            counts[t,sensor,"neg"]+=1
    previous[key]=(t,axis)


def anonymous(layer):
    cfg=read(layer/"effective_config.json")
    summary=read(layer/"summary.json")
    audit=read(layer/"replay_verification.json")
    assert audit["success"] and len(audit["branches"])==len(summary)
    assert len({r["public_archive_sha256"] for r in audit["branches"]})==1
    assert len({r["history_sha256"] for r in summary})==len({r["full_history_sha256"] for r in summary})==1
    public=layer/"public"
    public.mkdir(exist_ok=True)
    shutil.copyfile(layer/"public_positions.csv.gz",public/"O2_tracks.csv.gz")
    counts,previous=Counter(),{}
    cutoff=cfg["cutoff_s"]
    with gzip.open(public/"O2_tracks.csv.gz","rt",newline="") as f:
        for row in csv.DictReader(f):
            t=int(row["available_second"])
            assert 1<=t<=cutoff and -20<=float(row["x_m"])<=20
            add_track(counts,previous,t,"strip",row["track"],float(row["z_m"]))
    counts_file(public/"O1_counts.csv",range(1,cutoff+1),["strip"],counts)
    world_evidence=[]
    for row in summary:
        branch=(layer/row["replay"]).parent
        minimum=check_database(branch/"result.mmdb",cutoff,row["final_second"])
        with (branch/"frames.csv").open() as f:
            frames=list(csv.DictReader(f))
        assert min(int(r["active"]) for r in frames)==row["min_active"]>5000
        if cfg.get("layout")=="buffer_corridor_receivers":
            with (branch/"region_counts.csv").open() as f:
                regions=list(csv.reader(f))[1:]
            assert len(regions)==row["final_second"] and all(sum(map(int,r[1:6]))==int(r[6]) for r in regions)
        world_evidence.append(dict(world=row["world"],live_min=row["min_active"],archive_min=minimum,
            total_requests=sum(int(frames[-1]["requests_"+s]) for s in ("a","b")),
            replay=row["replay"],branch=branch.relative_to(layer).as_posix()))
    n=sum(v for (t,s,k),v in counts.items() if k=="n")
    assert all(r["archived_public_rows"]==n for r in audit["branches"])
    dump(public/"contract.json",dict(issue_s=cutoff,start_s=1,valid_every_second=True,
         mask="one synthetic sensor, -20 <= x <= 20 metres",crossings="consecutive visible track across z=0",
         clock="archive frame k published at second k+1; local track resets across gaps",
         observation_sets={"O1":["O1_counts.csv"],"O2":["O1_counts.csv","O2_tracks.csv.gz"]}))
    return dict(histories=1,worlds=world_evidence,masked_track_rows=n,
                crossings=sum(v for (t,s,k),v in counts.items() if k!="n"))


def bund(layer):
    assert read(layer/"native_closeout.json")["success"] and read(layer/"replay_sdk_verification.json")["success"]
    visibility=read(layer/"visibility/report.json")
    branches=[Path(p).parent for p in read(layer/"manifest.json")["branches"]]
    assert visibility["status"]=="complete" and len(visibility["branches"])==len(branches)
    assert len({sha(b/"observation_bundle.json") for b in branches})==1
    assert len({read(b/"run_report.json")["history_sha256"] for b in branches})==1
    public=layer/"public"
    public.mkdir(exist_ok=True)
    source=branches[0]/"observation_bundle.json"
    checks=verify(source)
    shutil.copyfile(source,public/"O3_bundle.json")
    bundle=read(source)
    cams=read(ROOT/"config/bund_reference.json")["cameras"]
    axes={c["name"]:c["target"][0] for c in cams}
    subset=[c["name"] for c in cams[::3]]
    counts,previous=Counter(),{}
    moving=0
    with gzip.GzipFile(str(public/"O2_tracks.csv.gz"),"wb",mtime=0) as raw, io.TextIOWrapper(raw,encoding="utf-8",newline="") as f:
        w=csv.writer(f)
        w.writerow(["camera","local_track","observed_at_s","available_at_s","x_m","y_m","z_m"])
        for row in bundle["records"]:
            sensor=row["camera_id"]
            xyz=row["position_m"]
            t=int(row["observed_at"])
            add_track(counts,previous,t,sensor,row["track_id"],xyz[0]-axes[sensor])
            if row["velocity_mps"] and sum(v*v for v in row["velocity_mps"])>0.01:
                moving+=1
            if sensor in subset:
                w.writerow([sensor,row["track_id"],t,row["available_at"],*xyz])
    cutoff=bundle["state_time"]
    start=cutoff-bundle["history_s"]
    counts_file(public/"O1_counts.csv",range(start,cutoff+1),axes,counts)
    dump(public/"contract.json",dict(issue_s=cutoff,start_s=start,O2_cameras=subset,
        observation_sets={"O1":["O1_counts.csv"],"O2":["O1_counts.csv","O2_tracks.csv.gz"],
                          "O3":["O1_counts.csv","O3_bundle.json"]},
        boundary="per-camera visible tracks crossing x = camera target x; overlapping views must not be summed",
        active_synthetic_sensors=list(axes),zero="valid image with zero visible observations"))
    worlds=[]
    for b in branches:
        cfg=read(b/"run_report.json")
        minimum=check_database(b/"behavior.mmdb",cutoff,cfg["final_second"])
        with (b/"frames.csv").open() as f:
            frames={int(r["second"]):r for r in csv.DictReader(f)}
        traffic=[int(frames[cutoff][k])-int(frames[start][k]) for k in ("up_arrivals","down_arrivals")]
        assert min(traffic)>0 and moving and cfg["minimum_active"]>5000 and sum(cfg["requests"])>5000
        worlds.append(dict(branch=b.relative_to(layer).as_posix(),live_min=cfg["minimum_active"],
             archive_min=minimum,window_new_bidirectional_completions=traffic,requests=cfg["requests"],site_exits=cfg["exits"]))
    return dict(histories=1,worlds=worlds,cameras=checks["cameras"],nonempty_cameras=sum(n>0 for n in checks["camera_counts"].values()),
                public_track_rows=checks["records"],moving_samples_over_0_1mps=moving)


def package(base):
    results={}
    l0=base/"L0"
    results["L0"]=[read(path) for path in sorted(l0.glob("load_*/evaluator/checks.json"))]
    assert {x["classification"] for x in results["L0"]}=={"common","conditional","all_infeasible"}
    for name in ("L1","L2"):
        results[name]=anonymous(base/name)
    results["L3"]=bund(base/"L3")
    field=read(base/"L4/effective_config.json")
    results["L4"]=[]
    for day in field["days"]:
        task=base/"L4"/day
        contract=read(task/"public/contract.json")
        with (task/"evaluator/observations.csv").open() as f:
            expected=[r for r in csv.DictReader(f) if contract["history_start"]<=r["record_reference_time"]<=contract["issue_time"]
                      and r["available_at_proxy"]<=contract["issue_time"]]
        with (task/"public/observations.csv").open() as f:
            assert list(csv.DictReader(f))==expected
        assert all(datetime.fromisoformat(r["available_at_proxy"])>=datetime.fromisoformat(r["record_reference_time"]) for r in expected)
        results["L4"].append(read(task/"audit.json"))
    datasets=sorted([p for name in results for p in (base/name).rglob("*") if p.is_file()
                     and p.suffix not in (".log",".txt",".mmdb-journal")])
    source=Path(field["source"])
    source_files=[source/"manifest.json",source/"dimensions/lbs_region_config.parquet",source/"dimensions/density_camera_config.parquet"]
    for table in {r["table"] for r in field["series"].values()}:
        source_files.extend(sorted((source/"raw"/table).glob("*.parquet")))
    code=[ROOT/"scripts"/name for name in ("build_paper_b_analytic_scenes.py","build_paper_b_field_days.py",
        "package_paper_b_scene_bank.py","verify_paper_b_service_replays_sdk.py","verify_paper_b_replays_sdk.py",
        "verify_paper_b_observation_contract.py","build_paper_b_scene_bank.py","summarize_paper_b_bund_direction.py")]
    dump(base/"public_index.json",{"input_files_only":[p.relative_to(base).as_posix() for p in datasets if "public" in p.relative_to(base).parts]})
    dump(base/"manifest.json",dict(status="development_scene_bank",results=results,
         formal_test_tasks=0,sha256={p.relative_to(base).as_posix():sha(p) for p in datasets+[base/"public_index.json"]},
         source_sha256={str(p):sha(p) for p in source_files+code}))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bank",type=Path)
    parser.add_argument("--verify-only",action="store_true",help="Read-only checksum verification against the sealed manifest")
    args=parser.parse_args()
    base=args.bank.resolve()
    if args.verify_only:
        manifest=read(base/"manifest.json")
        for path,digest in manifest["sha256"].items():
            if sha(base/path)!=digest:
                raise ValueError("Scene payload changed: "+path)
        for path,digest in manifest["source_sha256"].items():
            if sha(Path(path))!=digest:
                raise ValueError("Source changed: "+path)
        print(f"Verified {len(manifest['sha256'])} scene files and {len(manifest['source_sha256'])} source files")
    else:
        package(base)
