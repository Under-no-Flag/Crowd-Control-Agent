"""The eight cutoff decisions. This module receives a public packet and a priced query callable."""
from copy import deepcopy
import json
import os
from pathlib import Path
from statistics import mean
import subprocess
import sys

from .comparison import by_cost
from .flow_network import coarse_outcome
from .neural import fit


def margins(case, row, usual, incumbent=False):
    site, scale = case["scene"], case["scale"]
    if site == "station":
        cap = row["capacity"]
        sides = [cap["sides"][s] for s in ("West", "East")]
        physical = [(v["sustained_s"]-9)/10 for v in sides]
        physical.extend((v["max_completed_per_window"]-cap["stair_limit"])/30 for v in sides)
        other = [(x-y-3)/3 for x,y in zip(row["peak"],usual["peak"],strict=True)]
        other.extend([(usual["exit"]-row["exit"])/10, 0 if incumbent else (row["cost"]-.95*usual["cost"])/scale])
        cost = row["cost"]
    elif site == "gorge":
        physical = [(v-9)/10 for v in row["streak"]]
        other = [(usual["exit"]-row["exit"])/10]
        cost = -row["exit"]
    else:
        physical = [(row["local_streaks"].get("upper",0)-9)/10,
                    (max(row["entrance_peaks"].values(),default=0)-45)/10]
        cost = row["cost_by_terminal_weight"]["60"]
        other = [(usual["exits"]-row["exits"])/10, (cost-usual["cost_by_terminal_weight"]["60"])/scale]
    return dict(g=physical+other, J=cost/scale, spatial=max(physical), regions=len(physical),
                exits=row["exits"] if site=="bund_waterfront" else row["exit"],peaks=row.get("peak",[]))


def flow_predictions(case, packet, template, queue, past, states, worlds):
    site = case["scene"]
    actions = case["controls"]
    scenario = {**case, "conditional_physics": True}
    predictions = {}
    for w in worlds:
        state = states[w]
        cfg = {**deepcopy(template), **past}
        if site == "station":
            cfg.update(platform_stock=state["platform_stock"],pulse_duration_s=state["pulse_duration_s"])
            label = "west"+str(state["west_percent"])
        elif site == "gorge":
            cfg.update(case.get("timetable") or {})
            cfg.update(post_arrivals=state["post_arrivals"])
            cfg["dwell_s"].update(existing=state["existing_residual_s"],short=state["new_dwell_s"])
            label = state["arrival"]+"_existing"
        else:
            scenario["check"] = 600
            cfg.update(forecast_future_multiplier=state["future_arrival_multiplier"],
                       shifted_lower_fractions=[state["lower_share"],1-state["lower_share"]])
            cfg["view_durations_s"]["long"] = [18,state["dwell_max_s"]]
            label = "shifted_long"
        rows = {a:coarse_outcome(scenario,cfg,queue,label,a,packet) for a in actions}
        predictions[w] = {a:margins(case,r,rows[actions[0]],a==actions[0]) for a,r in rows.items()}
    return predictions


def neural_table(features, actions, measured):
    def vector(w, a):
        return [*features[w], *[int(a==choice) for choice in actions]]
    keys = [(w,a) for w in features for a in actions]
    body = dict(x=[vector(w,a) for w,a,_ in measured], y=[[r["J"],*r["g"]] for r in measured.values()],
                predict=[vector(w,a) for w,a in keys])
    path = Path(os.environ.get("CROWD_ALPHAPOSE_PYTHON","D:/Anaconda/envs/Alphapose/python.exe")).resolve()
    if path.parent.name.lower() != "alphapose" or not path.is_file():
        raise ValueError("Expected the registered Alphapose interpreter")
    if Path(sys.executable).resolve()==path:
        fit_result = fit(body)
    else:
        job = subprocess.run([str(path),str(Path(__file__).with_name("neural.py"))],input=json.dumps(body),
            env={**os.environ,"OPENBLAS_NUM_THREADS":"1","OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1"},
            capture_output=True,text=True,check=True)
        fit_result = json.loads(job.stdout)
    if Path(fit_result["interpreter"]).resolve()!=path:
        raise ValueError("Neural fit used an unexpected interpreter")
    table = {w:{} for w in features}
    regions = next(iter(measured.values()))["regions"]
    for (w,a),v in zip(keys,fit_result.pop("predictions"),strict=True):
        table[w][a] = dict(J=v[0],g=v[1:],spatial=max(v[1:1+regions]))
    return table, fit_result


def sensor_rule(case, packet):
    visible = {k:n for _,_,k,n in packet if k in case["visible"]}
    if set(visible)!=set(case["visible"]):
        raise ValueError("Missing public decision camera")
    rule = case["rule"]
    triggered = any(n >= rule["threshold"]*(2 if case["scene"]=="gorge" and k.endswith("mouth") else 1)
                    for k,n in visible.items())
    return dict(action=rule["control"] if triggered else case["controls"][0],status="sensor_rule",latest=visible)


def sampled_method(name, case, features, query, limit):
    actions = case["controls"]
    base = actions[0]
    samples = {}
    single = name=="point"
    worlds = list(features)[:1] if single else list(features)
    for rep in range(1 if single else 8):
        for w in worlds:
            for a in actions:
                if len(samples)>=limit:
                    break
                samples[w,a,rep]=query(w,a,rep)
            if len(samples)>=limit:
                break
        if len(samples)>=limit:
            break
    if not samples or not any(a!=base for _,a,_ in samples):
        return dict(action=None,status="insufficient_search_budget")
    if name=="blackbox":
        table, network = neural_table(features,actions,samples)
        out = by_cost(case,table)
        if all(row["spatial"]>0 for arms in table.values() for row in arms.values()):
            out.update(action="capacity_alert",status="predicted_all_overload")
        return dict(**out,network=network)
    if single:
        measured = {a:r for (_,a,_),r in samples.items()}
        subcase = {**case,"controls":list(measured)}
        out = by_cost(subcase,{worlds[0]:measured})
        if len(measured)==len(actions) and all(r["spatial"]>0 for r in measured.values()):
            out.update(action="capacity_alert",status="centre_all_overload")
        return out
    # An incomplete final panel can inform an action only on a draw on which it was bought.
    values = {a:[(r,samples[w,base,k]) for (w,b,k),r in samples.items() if b==a] for a in actions}
    eligible = {}
    for a, pairs in values.items():
        if not pairs:
            continue
        rows = [r for r,_ in pairs]
        average = name=="mean"
        agg = mean if average else max
        good = all(agg(col)<=1e-10 for col in zip(*(r["g"] for r in rows),strict=True))
        if average:
            effect = mean(r["J"]-b["J"] for r,b in pairs)
        else:
            # Nonpaired upper cost against the lowest absolute usual cost across draws.
            ordinary = [b for b,_ in values[base]]
            effect = max(r["J"] for r in rows)-min(b["J"] for b in ordinary)
            good = max(r["spatial"] for r in rows)<=0
            if a!=base:
                good &= min(r["exits"] for r in rows)>=max(b["exits"] for b in ordinary)
                if case["scene"]=="station":
                    good &= max(r["J"] for r in rows)<=.95*min(b["J"] for b in ordinary)
                    good &= all(max(x)<=min(y)+3 for x,y in zip(
                        zip(*(r["peaks"] for r in rows),strict=True),
                        zip(*(b["peaks"] for b in ordinary),strict=True),strict=True))
        if good and (a==base or effect<=1e-10):
            eligible[a] = agg(r["J"] for r in rows)
    if all(values.values()) and all(r["spatial"]>0 for r in samples.values()):
        return dict(action="capacity_alert",status="sampled_all_overload")
    winner = min(eligible,key=eligible.get) if eligible else None
    return dict(action=winner,status="mean_cost" if name=="mean" else "unpaired_absolute_interval",menu=list(eligible))


def confirmed_method(name, case, features, query, limit, spec, trend):
    from paper_b_residual_search import run_search, SearchSettings
    from paper_b_certify_actions import certify

    actions = case["controls"]
    # Two independent confirmation orders cost four calls for a usual/alternative pair.
    confirmation = 0 if limit<8 else max(4,2*(limit//6))
    search_cap = limit-confirmation
    if search_cap<2:
        return dict(action=None,status="insufficient_search_budget")
    solver = spec["solver"]
    settings = SearchSettings(min_reps=2,z=spec["z"],beta=solver["beta"],length_scale=solver["length_scale"],
        g_prior_sd=1,dJ_prior_sd=1,epsilon_g=solver["epsilon_g"],epsilon_J=solver["epsilon_J"],epsilon_loss=0)
    worlds = list(features)
    pool = worlds[:max(1,search_cap//(2*len(actions)))] if name=="ocba" else worlds[:1]
    # Only residual consumes a queue trend. A zero trend is inert for uniform and fixed OCBA.
    if name!="residual":
        first = query(worlds[0],actions[0],0)
        neutral = dict(g=[0.]*len(first["g"]),J=0.)
        trend = {w:{a:neutral for a in actions} for w in worlds}
    search = run_search(features,trend,actions,list(range(8)),search_cap,query,initial_worlds=pool,
        method=name,settings=settings,partial_initial=True,early_veto=name=="residual")
    spent = search["used"]
    rejected = search["rejected"]
    alternatives_vetoed = all(a in rejected for a in actions[1:])
    if confirmation and not (name=="residual" and alternatives_vetoed):
        decision, audit = certify(worlds,actions,{w:{"rates":[]} for w in worlds},search,query,[8,9],
            limit-spent,z=spec["z"],tolerance=0,posterior_order=name=="residual")
        chosen = decision["action"]
        status = decision["status"] if decision["status"]!="capacity_alert" else "unresolved"
        # A service violation or one overloaded world cannot prove an all-world physical alarm.
        regions = query(worlds[0],actions[0],0)["regions"]
        if all(len(audit["cells"][w])==len(actions) and
               all(any(g["lower"]>0 for g in c["g"][:regions]) for c in audit["cells"][w].values())
               for w in worlds):
            chosen,status = "capacity_alert","confirmed_all_overload"
        result = dict(action=chosen,status=status,menu=decision["menu"],margins=decision["worst_queue_spare_people"],
                      confirmation_calls=audit["used"])
    else:
        result = dict(action=None,status="sampled_veto" if alternatives_vetoed else "unresolved",
                      confirmation_calls=0)
    return dict(**result,search_calls=spent,initial_worlds=pool,rejected=rejected,
                allocations=[{k:v for k,v in a.items() if k in ("world","action","reason","seeds","cost")}
                             for a in search["allocations"]])
