"""Verify chronological separation, denominators, disk archives and independent outputs."""
import argparse
from fractions import Fraction
from pathlib import Path
from statistics import mean

from check_paper_b_baseline_t07 import sha
from decide_paper_b_t10_coverage import verify_decisions
from experiment_paper_b_baselines import load
from paper_b_pilot import dump
from run_paper_b_t10_coverage import verify


def seal(out):
    _,_,_,root=verify(out)
    verify_decisions(out)
    main=load(out/"audit.json")
    horizon=load(out/"clearance_audit.json")
    for a in (main,horizon):
        assert all(sha(out/(n+".json"))==v for n,v in a["outputs"].items())
    assert main["scores"]==sha(Path(__file__).with_name("score_paper_b_t10_coverage.py"))
    assert main["statistics"]==sha(Path(__file__).with_name("analyze_paper_b_t10_risk.py"))
    assert horizon["code"]==sha(Path(__file__).with_name("score_paper_b_t10_clearance.py"))
    for phase,gate in (("evaluation","calibration_seal"),("reference","evaluation_seal"),("clearance","clearance_seal"),
                       ("completion","completion_extension")):
        start=(out/(gate+".json")).stat().st_mtime_ns
        native_cfg=list((root/phase).glob("*/effective_config.json"))
        assert len(native_cfg)==(6 if phase in ("clearance","completion") else main["events"])
        assert all(p.stat().st_mtime_ns>=start for p in native_cfg)
    total_bytes=0
    rows=load(out/"inventory.json")+load(out/"clearance_inventory.json")
    assert len({r["database"] for r in rows})==len(rows)==387
    readback=out/"native_sha256_readback.json"
    if readback.exists():
        assert load(readback)=={r["database"]:r["sha256"] for r in rows}
    completion=load(out/"completion_audit.json")
    assert sha(out/"completion_cells.json")==completion["cells"] and sha(out/"completion_extension.json")==completion["protocol"]
    rows.extend(load(out/"completion_cells.json"))
    assert len({r["database"] for r in rows})==len(rows)==423
    new=0
    minimum=10000
    for r in rows:
        p=Path(r["database"])
        assert sha(p)==r["sha256"] and r["minimum"]>5000
        if root in p.parents:
            new+=1
            minimum=min(minimum,r["minimum"])
            total_bytes+=p.stat().st_size
    assert new==360
    endpoints=load(out/"endpoints.json")
    for r in load(out/"operating_events.json"):
        e=next(x for x in endpoints if (x["label"],x["rival"])==(r["label"],r["rival"]))
        for key,field in (("boundary","left"),("comparison","right")):
            rows=r[key]
            assert len(rows)==36
            direct=[v for v in rows.values() if v["action"] is not None]
            actual=e[field]
            assert len(direct)==actual["direct"]
            if direct:
                risk=mean(Fraction(v["harm"]) for v in direct)
                assert abs(float(risk)-actual["risk"])<1e-12
            else:
                assert actual["risk"] is None
            assert abs(float(mean(Fraction(v["loss"]) for v in rows.values()))-actual["loss"])<1e-12
        assert e["defined_at_nominal"]==(e["left"]["direct"]==e["right"]["direct"]==24)
    curve={(r["method"],r["budget"],r["cut"]):r for r in load(out/"curve.json")}
    for row in load(out/"frame_readback.json"):
        s=curve[row["method"],14,row["cut"]]
        assert row["direct"]==s["direct"] and abs(row["delta"]-s["loss"])<1e-10
        assert row["violation_worlds"]==round(s["violation"]*72) and row["service_harm_worlds"]==round(s["service"]*72)
        if row["direct_worlds"]:
            assert abs(row["direct_harm_count"]/row["direct_worlds"]-s["risk"])<1e-12
        else:
            assert s["risk"] is None
    files=["seal.json","calibration_seal.json","evaluation_seal.json","audit.json","clearance_seal.json",
           "clearance_audit.json","certificate_costs.json","prior_uncertainty.json",
           "feasibility_check.json","frame_readback.json","coverage_risk_cost.png","time_window.png",
           "completion_extension.json","completion_audit.json","window_decisions.json"]
    result=dict(primary_events=36,calibration_events=36,long_window_events=6,new_databases=new,
                reused_work_databases=63,minimum=minimum,new_database_bytes=total_bytes,
                files={f:sha(out/f) for f in files})
    dest=out/"round_manifest.json"
    if dest.exists():
        assert load(dest)==result
    else:
        dump(dest,result)
    print("Verified",new,"new databases; minimum",minimum)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    seal(p.parse_args().out.resolve())
