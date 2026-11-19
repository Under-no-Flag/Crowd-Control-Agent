"""Cross registered L3 remaining-dwell states with fixed controls on six cutoff-only histories."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from calibrate_paper_b_l3_o3_support import residual,verify_calibration
from experiment_paper_b_bund_o3_transfer import gate,summarize
from paper_b_pilot import ROOT,dump
from run_paper_b_bund_direction import load,prepare,run_one,sha
from run_paper_b_l3_shared_service import unchanged
from verify_paper_b_observation_contract import verify


CONFIG=ROOT/"config/paper_b_l3_dwell_action_cross.json"


def context():
    cfg=load(CONFIG)
    histories=load(ROOT/cfg["histories"])
    src=ROOT/histories["panel"]
    out=ROOT/cfg["panel"]
    durations=load(ROOT/cfg["dwell_protocol"])["remaining_dwell_at_cutoff_s"]
    seeds=[str(n) for group in histories["test_seeds"].values() for n in group]
    return cfg,histories,src,out,durations,seeds


def choice(pool,costs,actions,band):
    if not pool:
        return dict(action=None,allowed=None)
    allowed=[a for a in actions if all(costs[h][a]<=band for h in pool)]
    best={w:min(v for v in costs[w].values() if v<=band) for w in pool}
    pick=min(allowed,key=lambda a:max(costs[h][a]-best[h] for h in pool))
    if max(costs[h][pick] for h in pool)>=-band:
        pick=actions[0]
    return dict(action=pick,allowed=allowed)


def seal():
    cfg,histories,src,out,durations,seeds=context()
    parent=load(ROOT/histories["parent"])
    check=load(ROOT/parent["observation_gate"])
    archives=ROOT/cfg["work"]
    actions=load(archives/"registration.json")["controls"]
    outcomes=load(archives/"independent_archive_score.json")
    costs={w:{a:v["burden"]-m[actions[0]]["burden"]+2*cfg["switch_cost"]*int(a!=actions[0]) for a,v in m.items()}
           for w,m in outcomes.items()}
    verify_calibration(src)
    thresholds=load(src/"thresholds.json")
    sources={w:ROOT/parent["work_initial"]/w/"reference/two_way/observation_bundle.json" for w in costs}
    def feature(p):
        assert verify(p)["passed"]
        return summarize(load(p),check["block_s"],check["blocks"])
    templates={w:feature(p) for w,p in sources.items()}
    inputs=[Path(__file__),CONFIG,ROOT/cfg["histories"],ROOT/cfg["dwell_protocol"],src/"calibration_seal.json",
            src/"thresholds.json",archives/"registration.json",archives/"independent_archive_score.json",
            ROOT/parent["observation_gate"],ROOT/"scripts/paper_b_bund_direction_sdk.py",
            ROOT/"scripts/run_paper_b_bund_direction.py",ROOT/"scripts/experiment_paper_b_bund_o3_transfer.py",*sources.values()]
    policies=[]
    for seed in seeds:
        prev=src/"native/test"/seed
        packet=prev/"reference/two_way/observation_bundle.json"
        val=feature(packet)
        dist={w:residual(gate(v,val,check)) for w,v in templates.items()}
        pools={"old":[w for w,v in dist.items() if v<=1],
               "calibrated":[w for w,v in dist.items() if thresholds[w] is not None and v<=thresholds[w]],
               "nearest":[min(dist,key=lambda w:(dist[w],w))]}
        policies.append(dict(seed=seed,method="maintain",action=actions[0],allowed=None))
        for method,pool in pools.items():
            policies.append(dict(seed=seed,method=method,pool=pool,**choice(pool,costs,actions,cfg["material"])))
        inputs.extend([packet,prev/"effective_config.json",prev/"reference/two_way/trajectories.csv"])
    unchanged(out/"policies.json",policies)
    inputs.append(out/"policies.json")
    unchanged(out/"seal.json",{str(p.relative_to(ROOT)):sha(p) for p in inputs})


def verify_seal(out):
    assert all(sha(ROOT/k)==v for k,v in load(out/"seal.json").items())


def instantiate(d,base,duration,preset):
    # The old builder validates geometry and creates the complete fixed-action matrix.
    # Bind the registered hidden-state parameter in a fresh study before any run is started.
    model=dict(base,remaining_dwell_at_cutoff_s={"reference":duration})
    assert 0<=duration<base["control_s"] and base["world_first_rates_up_down"].keys()=={"reference"}
    assert base["controls"]==["two_way","up_only","down_only"]
    if not (d/"bound.json").exists():
        if not d.exists():
            unchanged(preset,base)
            prepare(d,preset)
        m=load(d/"manifest.json")
        assert all(not (Path(p).parent/"console.log").exists() for p in m["branches"])
        assert m["effective_protocol"] in (base,model)
        effective=d/"effective_config.json"
        assert load(effective) in (base,model)
        dump(effective,model)
        m["effective_protocol"]=model
        m["input_hashes"][str(effective.relative_to(ROOT))]=sha(effective)
        dump(d/"manifest.json",m)
        unchanged(d/"bound.json",dict(code=sha(Path(__file__)),manifest=sha(d/"manifest.json"),duration=duration))
    m=load(d/"manifest.json")
    assert load(d/"bound.json")==dict(code=sha(Path(__file__)),manifest=sha(d/"manifest.json"),duration=duration)
    assert load(d/"effective_config.json")==model and all(sha(ROOT/k)==v for k,v in m["input_hashes"].items())
    return [Path(p) for p in m["branches"]]


def run():
    cfg,histories,src,out,durations,seeds=context()
    verify_seal(out)
    jobs=[]
    actions=load(ROOT/cfg["work"]/"registration.json")["controls"]
    for seed in seeds:
        base=load(src/"native/test"/seed/"effective_config.json")
        assert base.pop("history_only") and base["seed"]==int(seed)
        base["controls"]=actions
        for state,duration in durations.items():
            d=out/"native"/seed/state
            branches=instantiate(d,base,duration,out/"presets"/(seed+".json"))
            for p in branches:
                if (p.parent/"process_report.json").exists():
                    assert load(p.parent/"process_report.json")["exit_code"]==0 and load(p.parent/"run_report.json")["success"]
                else:
                    jobs.append((d,p))
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures=[pool.submit(run_one,d,p) for d,p in jobs]
        for f in futures:
            f.result()


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase",choices=["seal","run"])
    (seal if p.parse_args().phase=="seal" else run)()
