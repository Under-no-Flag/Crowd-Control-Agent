"""Run blinded participants and seal all decisions before opening the reference orders."""
from itertools import product
from pathlib import Path
import sys

from crowd_control_agent.evaluation.conditional_test import compatible
from crowd_control_agent.methods.assessment.budget_comparison import (
    confirmed_method, flow_predictions, margins, sampled_method, sensor_rule)
from crowd_control_agent.methods.assessment.budget_design import hypothesis_grid
from crowd_control_agent.provenance import digest, exclusive, freeze, read, sha
from .budget_methods import Purchases


class IncompatibleProbe(Exception):
    """An individually purchased hypothesis is contradicted by the issued camera history."""


def trial_name(split, site, h, error, budget, method):
    return f"{split[0]}-{site}-h{h:02d}-e{round(100*error):02d}-b{budget:02d}-{method}"


def design_files(campaign):
    cfg, root = campaign.cfg, campaign.root
    files = [root/x for x in (cfg["algorithms"],cfg["queue"],cfg["source"],cfg["diagnostics"])]
    files += [root/"config/experiments/protocols"/(n+".json") for n in ("trc_conditional","trc_confirmatory","trc_balanced")]
    files += [root/"scripts"/(n+".py") for n in ("paper_b_residual_search","paper_b_certify_actions")]
    package = root/"src/crowd_control_agent"
    files += [package/"methods/assessment"/(n+".py") for n in
              ("budget_design","budget_comparison","flow_network","comparison","neural")]
    files += [package/"orchestration"/(n+".py") for n in ("budget_methods","budget_trials","conditional_queries")]
    files += [package/"evaluation"/(n+".py") for n in ("budget_methods","inspection_timing","conditional_test","benchmark","scene_sufficiency")]
    if campaign.amendment:
        files += [root/cfg["inherits"], package/"orchestration/budget_amendment.py",
                  package/"orchestration/native_capacity.py", package/"experiments/benchmark_threads.py",
                  package/"experiments/conditional_sites.py", package/"experiments/conditional_test_split.py",
                  package/"experiments/benchmark_sites.py", package/"experiments/bund_event_worker.py"]
    return {p.relative_to(root).as_posix():sha(p) for p in files}


def schedule(campaign):
    for split, sites in campaign.roster.items():
        for site, histories in sites.items():
            for h in histories:
                for error,budget,method in product(campaign.cfg["errors"],campaign.cfg["budgets"][split],campaign.cfg["methods"]):
                    yield split,site,h,error,budget,method


def sealed_trial(directory):
    result = directory/"method.json"
    decision = read(directory/"decision.json")
    ledger = read(directory/"ledger.json") if (directory/"ledger.json").exists() else {}
    if (read(directory/"method.seal")!=sha(result) or decision["registration"]!=sha(directory/"registration.json")
            or decision["ledger"]!=digest(ledger) or decision["native_calls"]!=len(ledger)):
        raise ValueError(f"Changed decision or query ledger at {directory}")
    method = read(result)
    if method["decision"]!=sha(directory/"decision.json") or method["issued"]!=decision["control"]:
        raise ValueError("The participant output differs from its immutable submission")
    return method


def alternative_pasts(campaign, site, first, dense, timetable):
    key = campaign.source.base["sites"][site]["history_parameter"]
    levels = campaign.cfg["past_levels"][site]
    yield first
    if not dense and not timetable:
        for level in sorted(levels,key=lambda k:abs(k-first[key])):
            if level!=first[key]:
                yield {**first,key:level}
    if site=="gorge":
        for delta in (-1,1,-2,2):
            warm = first["warm_arrivals"]+delta
            if 1<=warm<=30:
                yield {**first,"warm_arrivals":warm}


def run_trial(campaign, split, site, h, error, budget, method):
    name = trial_name(split,site,h,error,budget,method)
    store = campaign.history_store(split, site, h)
    directory = store/"participants"/name
    if (directory/"method.seal").exists():
        return sealed_trial(directory)
    if store != campaign.store:
        raise ValueError(f"Missing original sealed submission {name}")
    bank, reg, packet, case, initial, states, features = campaign.inputs(split,site,h,budget,error,name)
    if (directory/"decision.json").exists():
        # Submission is written after draft.json. A restart can finish sealing without querying again.
        final = read(directory/"draft.json")
    else:
        base = case["controls"][0]
        observed = packet["at_issue"]
        nominal = len(features)
        attempted, purchased, first_spatial, first_failure = [], {}, None, None
        result = sensor_rule(case,observed) if method=="rule" else {}
        if method!="rule":
            for past in alternative_pasts(campaign,site,initial,split=="development",bank.timetable):
                if len(attempted)>=budget:
                    break
                if past!=initial and not bank.timetable:
                    level = past[bank.base["sites"][site]["history_parameter"]]
                    axes = campaign.axes[site][campaign.cfg["past_levels"][site].index(level)]
                    states,features = hypothesis_grid(axes,packet["physical_prior"])
                meter = Purchases(bank,reg,past,states)
                centre = next(iter(features))
                calibrator = meter(centre,base,0)
                matches = compatible(observed,calibrator["simulated_at_issue"],error)
                attempted.append(dict(past=past,state=states[centre],compatible=matches))
                if matches:
                    break
            if not attempted[-1]["compatible"]:
                result = dict(action=None,status="no_compatible_paid_prefix")
            else:
                remaining = budget-len(attempted)+1
                def query(w,a,rep):
                    nonlocal first_spatial, first_failure
                    key = (w,a,rep)
                    if key not in purchased:
                        if a!=base and (w,base,rep) not in purchased:
                            raise ValueError("A paired baseline must be purchased first")
                        row = meter(w,a,rep)
                        if not compatible(observed,row["simulated_at_issue"],error):
                            raise IncompatibleProbe(w,a,rep)
                        baseline = row if a==base else meter.bought[w,base,rep]
                        value = margins(case,row,baseline,a==base)
                        purchased[key] = value
                        position = len(purchased)+len(attempted)-1
                        if a!=base and value["spatial"]>0 and first_spatial is None:
                            first_spatial=position
                        if a!=base and max(value["g"])>0 and first_failure is None:
                            first_failure=position
                    return purchased[key]
                try:
                    if method in ("uniform","ocba","residual"):
                        trend=None
                        if method=="residual":
                            # The queue trend uses only the public input and the proposed past.
                            key = digest([site,observed,past,states,bank.timetable])
                            if key not in campaign.trends:
                                campaign.trends[key]=flow_predictions(case,observed,read(campaign.root/case["model"]),
                                    read(campaign.root/campaign.cfg["queue"])[site],past,states,features)
                            trend=campaign.trends[key]
                        result=confirmed_method(method,case,features,query,remaining,campaign.algorithms,trend)
                    else:
                        result=sampled_method(method,case,features,query,remaining)
                except IncompatibleProbe as conflict:
                    result=dict(action=None,status="incompatible_purchased_hypothesis",probe=list(conflict.args))
        final=dict(trial=name,split=split,site=site,history=h,error=error,budget=budget,method=method,
            issued=result["action"] or base,status=result["status"],details=result,public=digest(observed),
            proposed_worlds=len(features),initial_proposed_worlds=nominal,calibration=attempted,
            first_spatial_counterexample=first_spatial,first_joint_counterexample=first_failure,
            search_orders=sorted({r for _,_,r in purchased if r<8}),
            confirmation_orders=sorted({r for _,_,r in purchased if r>=8}),
            native_calls=0 if method=="rule" else len(meter.trace))
        freeze(directory/"draft.json",final)
    from .conditional_queries import access
    decision=access(bank,"submit",dict(trial=name,decision=final["issued"]))
    if decision["native_calls"]!=final["native_calls"] or decision["native_calls"]>budget:
        raise ValueError("The registered budget and physical purchase counts differ")
    freeze(directory/"method.json",dict(**final,decision=sha(directory/"decision.json")))
    freeze(directory/"method.seal",sha(directory/"method.json"))
    return sealed_trial(directory)


def execute(args,campaign):
    design = campaign.store/"design/methods.json"
    commitment = dict(source=sha(campaign.store/"design/registration.json"),code=design_files(campaign),
                      entries=digest(list(schedule(campaign))))
    with exclusive(campaign.store/"methods_enrollment"):
        if campaign.amendment:
            commitment["cohorts"] = campaign.amendment.bind_trials(campaign, schedule(campaign))
        freeze(design,commitment)
    if args.stage=="register":
        return dict(registration=sha(design),trials=sum(1 for _ in schedule(campaign)))
    if args.stage in ("evaluate","verify","report"):
        from crowd_control_agent.evaluation.budget_methods import evaluate
        return evaluate(args,campaign)
    if args.stage!="run":
        raise ValueError("Use plan, register, collect, run, evaluate, verify or report")
    selection = read(args.config) if args.config else {}
    permitted = dict(split=list(campaign.roster),site=list(campaign.cfg["past_levels"]),
                     method=campaign.cfg["methods"],budget=sorted(set(sum(campaign.cfg["budgets"].values(),[]))),
                     error=campaign.cfg["errors"])
    if any(k not in permitted or not isinstance(v,list) or not v or not set(v)<=set(permitted[k])
           for k,v in selection.items()):
        raise ValueError("Invalid comparison selection")
    campaign.trends={}
    counts={}
    with exclusive(campaign.store/"run"):
        for i,job in enumerate(schedule(campaign),1):
            split,site,h,error,budget,method=job
            fields=dict(split=split,site=site,error=error,budget=budget,method=method)
            if any(fields[k] not in values for k,values in selection.items()):
                continue
            r=run_trial(campaign,*job)
            counts[split]=counts.get(split,0)+1
            if i%8==0 or r["method"]=="rule":
                print(f"{i} {r['trial']} {r['status']} calls={r['native_calls']}",file=sys.stderr,flush=True)
        if not selection:
            seals={trial_name(*j):read(campaign.history_store(*j[:3])/"participants"/trial_name(*j)/"method.seal")
                   for j in schedule(campaign)}
            if campaign.amendment:
                retained=read(campaign.store/"design/thread_cohorts.json")["retained"]
                if any(seals[k]!=v for k,v in retained.items()):
                    raise ValueError("A retained submission changed during the amended run")
            freeze(campaign.store/"decisions.json",dict(design=sha(design),count=len(seals),trials=seals))
    return dict(completed=counts,design=sha(design))
