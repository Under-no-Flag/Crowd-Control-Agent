"""Freeze an O3 compatibility test and a one-world service prediction before transfer scoring."""
import argparse
import math
from collections import defaultdict
from pathlib import Path

from check_paper_b_baseline_t07 import frames,sha
from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT,dump


def summarize(bundle, width, num):
    issue=bundle["issue_time"]
    start=issue-num*width+1
    bins=defaultdict(lambda:[0,0.0,0])
    for r in bundle["records"]:
        t=r["observed_at"]
        assert t<=r["available_at"]<=issue
        if start<=t:
            cell=bins[int((t-start)//width),r["camera_id"]]
            cell[0]+=1
            if r["velocity_mps"] is not None:
                x,_,z=r["velocity_mps"]
                cell[1]+=math.hypot(x,z)
                cell[2]+=1
    result={}
    for cam in bundle["camera_ids"]:
        values=[]
        for i in range(num):
            n,speed,count=bins[i,cam]
            values.append([n/width if n else None,speed/count if count else None])
        result[cam]=values
    return result


def gate(train,test,cfg):
    assert set(train)==set(test)
    ratios=[]
    unavailable=mismatch=0
    for cam in train:
        for j,floor in enumerate(cfg["minimum_width"]):
            x=[r[j] for r in train[cam]]
            y=test[cam][-1][j]
            if all(v is None for v in x) and y is None:
                unavailable+=1
            elif any(v is None for v in x) or y is None:
                mismatch+=1
            else:
                width=max(floor,*(abs(a-b) for a,b in zip(x,x[1:])))
                ratios.append(abs(y-x[-1])/width)
    outside=sum(v>1 for v in ratios)
    return dict(accepted=bool(ratios) and not mismatch and not outside,observed=len(ratios),
                unobserved=unavailable,mask_mismatch=mismatch,outside_width=outside,
                largest_scaled_error=max(ratios) if ratios else None)


def prepare(out):
    cfg=load(ROOT/"config/paper_b_bund_o3_transfer.json")
    pairs=load(out/"registration.json")
    d=out/"o3_transfer"
    d.mkdir(exist_ok=False)
    dump(d/"registration.json",cfg)
    archive=ROOT/pairs["archive"]
    expected={r["history"]:r["public_sha256"] for r in load(archive/"audit.json")}
    data={}
    for h in (cfg["source_history"],cfg["evaluation_history"]):
        path=archive/h/"reference/two_way/observation_bundle.json"
        assert sha(path)==expected[h]
        data[h]=summarize(load(path),cfg["block_s"],cfg["blocks"])
    src=data[cfg["source_history"]]
    self_test=gate(src,src,cfg)
    assert self_test["accepted"]
    dump(d/"eligibility.json",dict(self_test=self_test,check=gate(src,data[cfg["evaluation_history"]],cfg),
                                   exact=expected[cfg["source_history"]]==expected[cfg["evaluation_history"]],public_sha256=expected))


def predict(out):
    d=out/"o3_transfer"
    cfg=load(d/"registration.json")
    pair=load(out/"registration.json")
    source=cfg["source_history"]
    orig=ROOT/pair["archive"]/source/"reference/two_way"
    paths=[orig]+[out/source/"reference"/a for a in pair["controls"][1:]]
    base=frames(orig)
    cut=load(out/source/"effective_config.json")["cutoff_s"]
    horizon=pair["horizon_s"]
    losses={}
    for path in paths:
        assert load(path/"run_report.json")["success"] and load(path/"process_report.json")["exit_code"]==0
        all_rows=frames(path)
        assert len(base)==len(all_rows) and all(r==b for r,b in zip(all_rows,base) if r["second"]<=cut)
        assert all((r["up_requests"],r["down_requests"])==(b["up_requests"],b["down_requests"]) for r,b in zip(all_rows,base))
        rows=[r for r in all_rows if cut<r["second"]<=cut+horizon]
        assert len(rows)==horizon
        losses[path.name]=sum(r["unfinished_first_trips"] for r in rows)
    base_action=pair["controls"][0]
    best=min(pair["controls"],key=losses.get)
    choice=best if losses[base_action]-losses[best]>pair["material_service_difference_person_s"] else base_action
    admit=load(d/"eligibility.json")
    predictions={"maintain":base_action,"coarse_one_world":choice,"exact_history":choice if admit["exact"] else None,
                 "joint_history":choice if admit["check"]["accepted"] else None}
    assert list(predictions)==cfg["methods"]
    path=d/"predictions.json"
    if path.exists():
        raise FileExistsError(path)
    dump(path,dict(actions=predictions,source_loss=losses))
    dump(d/"seal.json",{f:sha(d/f) for f in ("registration.json","eligibility.json","predictions.json")})


def score(out):
    d=out/"o3_transfer"
    assert all(sha(d/f)==v for f,v in load(d/"seal.json").items())
    cfg=load(d/"registration.json")
    pairs=load(out/"registration.json")
    table={r["action"]:r["delta_pending_person_s"] for r in load(out/"service_pairs.json")
           if r["history"]==cfg["evaluation_history"] and r["horizon_s"]==pairs["horizon_s"]}
    rows=[]
    for method,a in load(d/"predictions.json")["actions"].items():
        loss=table[a or pairs["controls"][0]]
        rows.append(dict(method=method,direct=a is not None,executed_delta_service=loss,
                         service_worsened_materially=loss>pairs["material_service_difference_person_s"],
                         service_regret_to_best=loss-min(table.values())))
    dump(d/"scores.json",rows)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase",choices=["prepare","predict","score"])
    p.add_argument("out",type=Path)
    args=p.parse_args()
    {"prepare":prepare,"predict":predict,"score":score}[args.phase](args.out.resolve())
