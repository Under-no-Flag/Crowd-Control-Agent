"""Generate independent T10 calibration and evaluation histories, with a frozen work bank."""
import argparse
from pathlib import Path
from random import Random

from check_paper_b_baseline_t07 import sha
from decide_paper_b_multi_history import verify as verify_old
from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT,dump
from probe_paper_b_history_transfer import features
from run_paper_b_advance_commitments import native,sources


REG=ROOT/"config/paper_b_t10_independent_coverage.json"


def design(spec):
    events=[]
    for split,start in spec["split_seeds"].items():
        i=0
        for rep in range(spec["events_per_stratum"]):
            for load_level in (0,1):
                for envelope in spec["envelopes"]:
                    seed=start+i
                    rng=Random(seed)
                    blocks=[load_level+n for n in (0,1,1,2,2,3,3,4)]
                    rng.shuffle(blocks)
                    profile=[]
                    for n in blocks:
                        drift=rng.choice((-1,1)) if split=="evaluation" and n else 0
                        profile.extend([n+drift]*5+[n-drift]*5)
                    events.append(dict(id=split[0].upper()+f"{i+1:02d}",split=split,envelope=envelope,
                        level=load_level,replicate=rep,seed=seed,order=seed+100,profile=profile,
                        delays=spec["evaluation_delays"][::1 if rep%2==0 else -1]))
                    i+=1
    assert len({h["seed"] for h in events})==len(events)
    assert len({tuple(h["profile"]) for h in events})==len(events)
    return events


def signature(out,old):
    upstream=load(old/"registration.json")
    basic=load(ROOT/upstream["parent"]/"registration.json")
    return dict(registration=sha(REG),design=sha(out/"events.json"),implementation=sha(Path(__file__)),
        source=sha(old/"decisions_seal.json"),native=sources(),primary=sha(old/"registration.json"),
        base=sha(ROOT/basic["base"]),work_protocol=sha(ROOT/upstream["parent"]/"registration.json"),
        calculator=sha(ROOT/"scripts/decide_paper_b_multi_history.py"),widths=sha(ROOT/upstream["calibration"]),
        root=str((Path(basic["database_root"])/out.name).resolve()))


def verify(out):
    spec=load(REG)
    old=ROOT/spec["parent"]
    verify_old(old)
    seal=load(out/"seal.json")
    assert load(out/"registration.json")==spec and seal==signature(out,old)
    return spec,old,load(ROOT/load(old/"registration.json")["parent"]/"registration.json"),Path(seal["root"])


def settings(h,reg,probe):
    bounds=reg["envelopes"][h["envelope"]]
    total=reg["known_total_rate"]
    cfg=dict(load(ROOT/reg["base"]),history_rates_per_side=h["profile"],history_requests_per_side_s=0,
             seed=h["seed"],postcutoff_order_seed=h["order"])
    if probe:
        cfg.update(evaluation_s=1,internal_request_window_s=0,external_arrival_window_s=0,
            world_requests_per_s={"probe":[0,0]},remaining_dwell_s={"probe":0},admission_capacity_per_s={"baseline":[4,4]})
    else:
        cfg.update(world_requests_per_s={"low":[bounds[0],total-bounds[0]],"high":[total-bounds[1],bounds[1]]},
                   remaining_dwell_s=dict(zip(("low","high"),h["delays"])))
    return cfg


def run(out,phase,shard):
    _,_,reg,root=verify(out)
    split="calibration" if phase=="calibration" else "evaluation"
    if phase=="reference":
        from decide_paper_b_t10_coverage import verify_decisions
        verify_decisions(out)
    for i,h in enumerate(v for v in load(out/"events.json") if v["split"]==split):
        if i%4!=shard:
            continue
        cfg=settings(h,reg,phase!="reference")
        directory=root/phase/h["id"]
        digest=native(directory,cfg)
        packet=out/"public"/split/(h["id"]+".json")
        if phase=="reference":
            assert digest==load(packet)["history"]
        else:
            dump(packet,dict(history=digest,features=features(directory/"public_positions.csv.gz"),
                booked=reg["envelopes"][h["envelope"]],total=reg["known_total_rate"],issue=81,available_at=81))
        print(phase,h["id"],flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase",choices=("prepare","calibration","evaluation","reference"))
    parser.add_argument("out",type=Path)
    parser.add_argument("--shard",type=int,choices=range(4),default=0)
    args=parser.parse_args()
    out=args.out.resolve()
    if args.phase=="prepare":
        spec=load(REG)
        old=ROOT/spec["parent"]
        verify_old(old)
        out.mkdir(parents=True,exist_ok=False)
        dump(out/"registration.json",spec)
        dump(out/"events.json",design(spec))
        seal=signature(out,old)
        Path(seal["root"]).mkdir(parents=True,exist_ok=False)
        dump(out/"seal.json",seal)
        verify(out)
    else:
        run(out,args.phase,args.shard)
