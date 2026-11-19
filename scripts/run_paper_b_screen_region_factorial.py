"""Generate and replay independent histories for the Paper B screening/region factorial."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from check_paper_b_baseline_t07 import sha
from decide_paper_b_multi_history import verify as verify_work
from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT,dump
from probe_paper_b_history_transfer import features
from run_paper_b_advance_commitments import native,sources
from run_paper_b_t10_coverage import design,settings


CONFIG=ROOT/"config/paper_b_screen_region_factorial.json"


def context():
    cfg=load(CONFIG)
    work=ROOT/cfg["work_library"]
    library=load(work/"registration.json")
    protocol=load(ROOT/library["parent"]/"registration.json")
    out=ROOT/cfg["output"]
    return cfg,work,library,protocol,out,Path(protocol["database_root"])/out.name


def immutable(path,value):
    if path.exists():
        if load(path)!=value:
            raise ValueError(f"Changed frozen artifact {path}")
    else:
        dump(path,value)


def register():
    cfg,work,library,reg,out,root=context()
    verify_work(work)
    events=design(cfg)
    old=load(ROOT/"artifacts/paper_b_baselines/t10_coverage_20261119_v1/events.json")
    assert not {r["seed"] for r in events}&{r["seed"] for r in old}
    assert not {tuple(r["profile"]) for r in events}&{tuple(r["profile"]) for r in old}
    assert all(6600-2*sum(r["profile"])-1200>5000 for r in events if r["level"]==0)
    immutable(out/"registration.json",cfg)
    immutable(out/"events.json",events)
    files=[CONFIG,Path(__file__),ROOT/reg["base"],work/"decisions_seal.json",work/"probe_fees.json",
           ROOT/library["calibration"],ROOT/"scripts/run_paper_b_t10_coverage.py",
           ROOT/"scripts/decide_paper_b_multi_history.py",ROOT/"scripts/experiment_paper_b_native_action_budget.py"]
    immutable(out/"design_seal.json",dict(files={str(p.relative_to(ROOT)):sha(p) for p in files},
              native=sources(),events=sha(out/"events.json"),native_root=str(root)))
    return events


def configuration(h,phase,cfg,reg):
    run=settings(h,reg,phase=="public")
    if phase=="reference" and h["level"]==0:
        run["evaluation_s"]=cfg["windows"]["lower_load_followup"]
    return run


def run(phase):
    cfg,work,library,reg,out,root=context()
    events=register()
    if phase=="reference":
        from decide_paper_b_screen_region_factorial import verify_decisions
        verify_decisions(out)
    def one(h):
        folder=root/phase/h["id"]
        digest=native(folder,configuration(h,phase,cfg,reg))
        packet=out/"public"/(h["id"]+".json")
        if phase=="public":
            immutable(packet,dict(history=digest,features=features(folder/"public_positions.csv.gz"),
                      issue=reg["cutoff_s"],available_at=reg["cutoff_s"],booked=reg["envelopes"][h["envelope"]],
                      total=reg["known_total_rate"]))
        else:
            assert digest==load(packet)["history"]
        print(phase,h["id"],flush=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(one,events))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase",choices=["public","reference"])
    run(p.parse_args().phase)
