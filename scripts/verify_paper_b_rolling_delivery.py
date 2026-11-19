"""Recompute paired estimates from sealed per-branch scores and verify archive contents."""
import argparse
from fractions import Fraction
from pathlib import Path
from statistics import mean

from check_paper_b_baseline_t07 import sha
from experiment_paper_b_baselines import load
from paper_b_pilot import dump
from run_paper_b_rolling_delivery import verify


def check(out):
    spec,cfgs,root=verify(out)
    audit=load(out/"audit.json")
    assert audit["registration"]==sha(out/"seal.json")
    assert audit["scorer"]==sha(Path(__file__).with_name("score_paper_b_rolling_delivery.py"))
    for k,v in audit["outputs"].items():
        assert sha(out/(k+".json"))==v
    rows=load(out/"branches.json")
    by_key={(r["event"],r["world"],r["policy"]):r for r in rows}
    targets={(h,w,p) for h,c in cfgs.items() for w in spec["delivery"] for p in c["admission_capacity_per_s"]}
    assert len(by_key)==len(rows)==audit["native_runs"] and set(by_key)==targets
    count=total_bytes=0
    for (h,w,p),r in by_key.items():
        path=root/h/w/p
        for file,digest in r["files"].items():
            assert sha(path/file)==digest
            count+=1
        total_bytes+=(path/"result.mmdb").stat().st_size
    for s in load(out/"paired_scores.json"):
        worlds=spec["delivery"] if s["scope"]=="both" else [s["scope"]]
        for key in ("loss","burden","switches","violation","harm","model_cells"):
            per_event=[mean(Fraction(by_key[h,w,"rolling_"+s["method"]][key]-
                                     by_key[h,w,"once_"+s["method"]][key]) for w in worlds) for h in cfgs]
            assert abs(float(mean(per_event))-s[key])<1e-12
    files=["audit.json","seal.json","rolling_vs_once.png"]
    files.extend(n for n in ("recovery.json","field_origin_check.json") if (out/n).exists())
    record=dict(native=audit["native_runs"],minimum=audit["minimum"],events=len(cfgs),native_files_hashed=count,
                native_database_bytes=total_bytes,verified_hashes={n:sha(out/n) for n in files})
    target=out/"round_manifest.json"
    if target.exists():
        assert load(target)==record
    else:
        dump(target,record)
    print(record["native"],"valid branches;",count,"files;",len(cfgs),"events; minimum",record["minimum"])


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    check(parser.parse_args().out.resolve())
