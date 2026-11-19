"""Verify unique physical runs across the main, replication and inclusive-cost panels."""
import argparse
import sqlite3
from pathlib import Path

from check_paper_b_baseline_t07 import sha
from decide_paper_b_multi_history import verify
from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT,dump


def seal(out):
    verify(out)
    root=Path(load(out/"design_seal.json")["database_root"])
    main=load(out/"audit.json")
    repeat=load(out/"repeat_audit.json")
    for a in (main,repeat):
        assert all(sha(out/n)==v for n,v in a["outputs"].items())
    runs=load(out/"inventory.json")+load(out/"repeat_inventory.json")
    for v in load(out/"probe_fees.json").values():
        b=Path(v["path"])/"probe/baseline"
        dbfile=b/"result.mmdb"
        with sqlite3.connect(dbfile.resolve().as_uri()+"?mode=ro",uri=True) as conn:
            n,low=conn.execute("select count(*),min(PopulationCount) from Population").fetchone()
            terminal=conn.execute("select count(*) from AgentInfo where EndState=0").fetchone()[0]
        assert n==v["seconds"] and load(b/"process.json")["exit_code"]==0
        runs.append(dict(db=str(dbfile),sha256=sha(dbfile),minimum=min(v["minimum"],low,terminal)))
    assert len({r["db"] for r in runs})==len(runs)
    for r in runs:
        assert sha(Path(r["db"]))==r["sha256"] and r["minimum"]>5000
    new=[r for r in runs if root in Path(r["db"]).parents]
    assert len(new)==163 and len(runs)-len(new)==23
    proofs=["audit.json","repeat_audit.json","admissions.json","decisions_seal.json","repeat_seal.json","probe_fees.json",
            "inclusive_cost_seal.json","inclusive_cost_scores.json","degradation_seal.json","degradation_scores.json",
            "retrospective_summary.json","screening_and_execution.png","precision.json"]
    result=dict(new_native=len(new),previously_completed=len(runs)-len(new),events=main["histories"],
                minimum_population=min(r["minimum"] for r in new),hashes={n:sha(out/n) for n in proofs},
                native_bytes=sum(Path(r["db"]).stat().st_size for r in new),directory=str(root))
    p=out/"round_manifest.json"
    if p.exists():
        assert load(p)==result
    else:
        dump(p,result)
    print(result["new_native"],"new verified native runs;",result["previously_completed"],"reused; minimum",result["minimum_population"])


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    seal(p.parse_args().out.resolve())
