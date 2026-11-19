"""Freeze and run held-out, policy-specific native paths for prospective T11."""
import argparse
import random
from pathlib import Path

from check_paper_b_baseline_t07 import sha
from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT, dump
from run_paper_b_advance_commitments import native
from run_paper_b_service_allocation import validate


REG = ROOT/"config/paper_b_rolling_delivery_panel.json"
SOURCES = ("run_paper_b_rolling_delivery.py","run_paper_b_service_allocation.py",
           "run_paper_b_advance_commitments.py","paper_b_service_allocation_sdk.py",
           "paper_b_queue_feedback.py","paper_b_baseline_decisions.py","verify_paper_b_service_replays_sdk.py")


def experiment(spec):
    prior = load(ROOT/spec["base_protocol"])
    policies = {"baseline":"maintain"}
    for method in spec["methods"]:
        policies["rolling_"+method] = method
        policies["once_"+method] = "once_"+method
    protocol = dict(prior["protocol"], policies=policies, action_budget=spec["action_budget"])
    configs = {}
    for event in spec["events"]:
        profile = event["profile"].copy()
        random.Random(event["seed"]).shuffle(profile)
        cfg = dict(load(ROOT/prior["base"]), status="prospective_synthetic_T11",
                   seed=event["seed"], postcutoff_order_seed=event["order"], history_requests_per_side_s=0,
                   history_rates_per_side=[v for v in profile for _ in range(10)],
                   delayed_feedback=protocol, observation=spec["information"], primary=spec["endpoints"],
                   world_requests_per_s=dict.fromkeys(spec["delivery"],event["demand"]),
                   remaining_dwell_s=dict.fromkeys(spec["delivery"],event["delay"]),
                   extra_service_interval_by_world=spec["delivery"],
                   admission_capacity_per_s=dict.fromkeys(policies,protocol["actions"]["baseline"]))
        validate(cfg)
        configs[event["id"]] = cfg
    return configs


def signature(out, spec):
    prior = load(ROOT/spec["base_protocol"])
    return dict(registration=sha(REG), parent=sha(ROOT/spec["base_protocol"]),base=sha(ROOT/prior["base"]),
                files={n:sha(ROOT/"scripts"/n) for n in SOURCES}, settings=sha(out/"frozen_settings.json"),
                db=str((Path(spec["database_root"])/out.name).resolve()))


def verify(out):
    spec = load(out/"registration.json")
    assert spec == load(REG) and load(out/"seal.json") == signature(out,spec)
    configs = load(out/"frozen_settings.json")
    assert configs == experiment(spec)
    return spec, configs, Path(load(out/"seal.json")["db"])


def prepare(out):
    spec = load(REG)
    cfgs = experiment(spec)
    out.mkdir(parents=True,exist_ok=False)
    (Path(spec["database_root"])/out.name).mkdir(parents=True,exist_ok=False)
    dump(out/"registration.json",spec)
    dump(out/"frozen_settings.json",cfgs)
    dump(out/"seal.json",signature(out,spec))
    verify(out)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase",choices=("prepare","run"))
    p.add_argument("out",type=Path)
    p.add_argument("--shard",type=int,choices=(0,1,2),default=0)
    args=p.parse_args()
    out=args.out.resolve()
    if args.phase=="prepare":
        prepare(out)
    else:
        spec,configs,root=verify(out)
        for j,(event,cfg) in enumerate(configs.items()):
            if j%3==args.shard:
                print("event",event,flush=True)
                native(root/event,cfg)
