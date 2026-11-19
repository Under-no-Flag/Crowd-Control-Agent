"""Register, measure and freeze real work histories before the held-out panel is scored."""
import argparse
from pathlib import Path
from random import Random

from check_paper_b_baseline_t07 import sha
from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT,dump
from probe_paper_b_history_transfer import features
from run_paper_b_advance_commitments import native,sources


REG=ROOT/"config/paper_b_multi_history_panel.json"


def prepare(out):
    spec=load(REG)
    parent=ROOT/spec["parent"]
    parent_cfg=load(parent/"registration.json")
    root=Path(parent_cfg["database_root"])/out.name
    out.mkdir(parents=True,exist_ok=False)
    root.mkdir(parents=True,exist_ok=False)
    tasks=[]
    for i,envelope in enumerate(spec["task_order"]):
        rates=[0,1,1,2,2,3,3,4] if (i//3)%2==0 else [1,2,2,3,3,4,4,5]
        seed=spec["event_seed_start"]+i
        Random(seed).shuffle(rates)
        tasks.append(dict(id=f"P{i+1:02d}",envelope=envelope,rates=rates,seed=seed,order=spec["order_seed_start"]+i,
                          delays=[8,22] if i%2==0 else [22,8]))
    assert len(tasks)==spec["tasks"] and len({tuple(h["rates"]) for h in tasks})==len(tasks)
    dump(out/"registration.json",spec)
    dump(out/"private_design.json",tasks)
    dump(out/"design_seal.json",dict(database_root=str(root),source=sha(REG),tasks=sha(out/"private_design.json"),
         run_code=sha(Path(__file__)),native=sources(),widths=sha(ROOT/spec["calibration"]),
         parent=sha(parent/"audit.json"),settings=sha(parent/"registration.json")))


def environment(out):
    spec=load(out/"registration.json")
    sealed=load(out/"design_seal.json")
    parent=ROOT/spec["parent"]
    assert load(REG)==spec and sha(REG)==sealed["source"] and sha(Path(__file__))==sealed["run_code"]
    assert sources()==sealed["native"] and sha(out/"private_design.json")==sealed["tasks"]
    assert sha(ROOT/spec["calibration"])==sealed["widths"] and sha(parent/"registration.json")==sealed["settings"]
    assert sha(parent/"audit.json")==sealed["parent"]
    return spec,Path(sealed["database_root"]),parent,load(parent/"registration.json")


def work(out,name):
    spec,root,parent,reg=environment(out)
    if name=="original":
        d=Path(load(parent/"design_seal.json")["database_root"])/"work"
        expected=load(parent/"work_seal.json")
    else:
        d=root/"work"/name
        src=ROOT/spec["centres"][name]
        frozen=load(src/"effective_config.json")
        rates={str(i):[i,reg["known_total_rate"]-i] for i in reg["work_a_rates"]}
        cfg=dict(frozen,history_requests_per_side_s=0,history_rates_per_side=[frozen["history_requests_per_side_s"]]*80,
                 world_requests_per_s=rates,remaining_dwell_s=dict.fromkeys(rates,0),postcutoff_order_seed=reg["work_order"])
        digest=native(d,cfg)
        assert digest==load(src/"replay_verification.json")["branches"][0]["public_archive_sha256"]
        expected=None
    cells={w:{a:sha(d/w/a/"frames.csv") for a in reg["actions"]} for w in load(d/"effective_config.json")["world_requests_per_s"]}
    if expected is not None:
        assert cells==expected
    replay=load(d/"replay_verification.json")
    assert replay["success"] and len({r["public_archive_sha256"] for r in replay["branches"]})==1
    assert len(replay["branches"])==21 and len({r["full_history_sha256"] for r in load(d/"summary.json")})==1
    dump(out/"templates"/(name+".json"),dict(path=str(d),features=features(d/"public_positions.csv.gz"),
         public=replay["branches"][0]["public_archive_sha256"],cells=cells))


def events(out,phase,shard):
    spec,root,parent,reg=environment(out)
    if phase=="reference":
        from decide_paper_b_multi_history import verify
        verify(out)
    for i,h in enumerate(load(out/"private_design.json")):
        if i%2!=shard:
            continue
        cfg=dict(load(ROOT/reg["base"]),seed=h["seed"],postcutoff_order_seed=h["order"],history_requests_per_side_s=0,
                 history_rates_per_side=[n for n in h["rates"] for _ in range(10)])
        minima=reg["envelopes"][h["envelope"]]
        total=reg["known_total_rate"]
        if phase=="probe":
            cfg.update(evaluation_s=1,internal_request_window_s=0,external_arrival_window_s=0,
                       world_requests_per_s={"probe":[0,0]},remaining_dwell_s={"probe":0},admission_capacity_per_s={"baseline":[4,4]})
        else:
            cfg.update(world_requests_per_s={"low":[minima[0],total-minima[0]],"high":[total-minima[1],minima[1]]},
                       remaining_dwell_s=dict(zip(("low","high"),h["delays"])))
        d=root/phase/h["id"]
        signed=native(d,cfg)
        public=out/"public"/(h["id"]+".json")
        if phase=="probe":
            dump(public,dict(issue=81,available_at=81,features=features(d/"public_positions.csv.gz"),history=signed,
                             booked=minima,total=total))
        else:
            assert signed==load(public)["history"]
            assert (out/"decisions_seal.json").stat().st_mtime_ns<=(d/"effective_config.json").stat().st_mtime_ns


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase",choices=["prepare","original","slow","fast","probe","reference"])
    p.add_argument("out",type=Path)
    p.add_argument("--shard",type=int,choices=[0,1],default=0)
    a=p.parse_args()
    d=a.out.resolve()
    if a.phase=="prepare":
        prepare(d)
    elif a.phase in ("original","slow","fast"):
        work(d,a.phase)
    else:
        events(d,a.phase,a.shard)
