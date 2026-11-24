"""Score only sealed pools against withheld T10 ledgers and prospectively selected native reruns."""
from collections import Counter
import csv
import json
from pathlib import Path
from statistics import median

import numpy as np

from paper_b_observation_pool import ConsistencySet, HallHistory
from paper_b_pilot import ROOT
from run_paper_b_bund_direction import load
from run_paper_b_t10_observation_pool import sha, verify_pools, write


def heldout(raw, name, packet, bank):
    folder = raw/"reference"/name
    cfg = load(folder/"effective_config.json")
    replay = load(folder/"replay_verification.json")
    if not replay["success"] or replay["branches"][0]["public_archive_sha256"] != packet["history"]:
        raise ValueError("Reference uses a different published history")
    rows = []
    for world in cfg["world_requests_per_s"]:
        for act in cfg["admission_capacity_per_s"]:
            with (folder/world/act/"frames.csv").open(newline="") as stream:
                rows.append({k:int(v) for k,v in next(csv.DictReader(stream)).items()})
    r = rows[0]
    if any(x != r for x in rows) or r["second"] != packet["origin"]:
        raise ValueError("Different predecision ledgers across counterfactuals")
    if r["requests_a"] != r["requests_b"] or r["requests_a"] != sum(cfg["history_rates_per_side"]):
        raise ValueError("Invalid reference release ledger")
    n = bank["physical_config"]["grid_columns"]*bank["physical_config"]["grid_rows"]
    if r["active"]+r["completed_a"]+r["completed_b"] != n:
        raise ValueError("Reference population is not conserved")
    return dict(profile=cfg["history_rates_per_side"], released=r["requests_a"], blind=r["active"]-packet["values"][3],
                queues=[r["q_a"],r["q_b"]], endpoints=[(v,cfg["remaining_dwell_s"][k]) for k,v in cfg["world_requests_per_s"].items()])


def evaluate(hall, model, event, truth, tol):
    arm = event["online"][str(model.dim)]
    worlds = arm["worlds"]
    packet = event["public"]
    y = np.asarray(packet["values"])
    threshold = (arm["lambda_effective"] or 0)*model.tau
    p = truth["profile"]
    if len({w["history_digest"] for w in worlds}) != len(worlds):
        raise ValueError("Repeated executable history")
    bins, futures, matches, signatures, blind, released = set(), set(), [], set(), [], []
    for w in worlds:
        r = w["history_rates"]
        pred = hall.observation(r)
        continuous = hall.expand@np.asarray(w["history_bins"])
        valid_cost = max(model.distance(pred,y),model.distance(hall.observation(continuous),y))
        if (not hall.physical(r) or not hall.physical(continuous) or valid_cost>threshold+1e-7
                or not np.allclose(pred,w["predicted"]) or hall.state(r)!=w["state"]):
            raise ValueError("Unphysical or inconsistent sampled history")
        s = w["state"]
        rates, dwell = w["intent_rates"], w["dwell_s"]
        if (sum(rates)!=packet["total"] or any(v<b for v,b in zip(rates,packet["booked"],strict=True))
                or not hall.dwell[0]<=dwell<=hall.dwell[1] or s["idle"]<sum(rates)*hall.future_window):
            raise ValueError("Invalid joint future")
        released.append(s["released_per_side"])
        blind.append(s["blind"])
        bins.add((round(s["released_per_side"]/10),round(s["approaching"]/10),round(s["blind"]/10),
                  round(s["receiving_queue_per_side"])))
        futures.add((tuple(rates),dwell))
        signatures.add((w["history_digest"],tuple(rates),dwell))
    for rates,dwell in truth["endpoints"]:
        def errors(w):
            s = w["state"]
            return [abs(s["released_per_side"]-truth["released"])/tol["released_per_side_people"],
                    abs(s["blind"]-truth["blind"])/tol["blind_people"],
                    max(abs(s["receiving_queue_per_side"]-v) for v in truth["queues"])/tol["queue_per_side_people"],
                    max(abs(a-b) for a,b in zip(w["intent_rates"],rates))/tol["intent_rate_people_s"],
                    abs(w["dwell_s"]-dwell)/tol["dwell_s"]]
        distance = min((max(errors(w)) for w in worlds), default=None)
        matches.append(dict(joint_near=distance is not None and distance<=1,nearest_normalized_distance=distance,
            future_in_band=(sum(rates)==packet["total"] and all(a>=b for a,b in zip(rates,packet["booked"]))
                            and hall.dwell[0]<=dwell<=hall.dwell[1]),
            exact_sample=any(w["history_rates"]==p and w["intent_rates"]==rates and w["dwell_s"]==dwell for w in worlds)))
    return dict(status=arm["status"],lambda_star=arm["lambda_star"],n=len(worlds),proposals=arm["proposals"],
                distinct_historical_states=len(bins), distinct_futures=len(futures), distinct_executable=len(signatures),
                reference_history_in_set=(arm["lambda_effective"] is not None and hall.physical(p) and
                    model.distance(hall.observation(p),y)<=threshold+1e-8),
                reference_physical=bool(hall.physical(p)), blind_bracketed=bool(blind and min(blind)<=truth["blind"]<=max(blind)),
                released_bracketed=bool(released and min(released)<=truth["released"]<=max(released)), endpoints=matches)


def span(values):
    return [min(values),median(values),max(values)] if values else None


def score(spec, out):
    events = verify_pools(out)
    native = load(out/"native_seal.json")
    if sha(out/"pool_seal.json")!=native["pool_seal"]:
        raise ValueError("Native selections use a different pool")
    panel = ROOT/spec["panel"]
    raw = Path(load(panel/"seal.json")["root"])
    bank = load(ROOT/spec["work_bank"]/"design.json")
    cal = load(out/"calibration.json")
    hall = HallHistory(bank["physical_config"],spec)
    hall.set_operator(cal["beta"])
    model = {m:ConsistencySet(hall,cal["covariance"]["total"],int(m),spec) for m in ("3","4")}
    legacy_dir = ROOT/spec["legacy_decisions"]
    legacy = {v["event"]:v["worlds"] for v in load(legacy_dir/"decisions.json")
              if v["panel"]=="transfer" and v["budget_name"]=="primary" and v["method"]=="residual"}
    if set(legacy)!=set(events) or any(legacy[n]!=e["legacy_box"]["worlds"] for n,e in events.items()):
        raise ValueError("Legacy comparison differs from the archived 36 decisions")
    per_event, audited = {}, []
    for name,event in events.items():
        truth = heldout(raw,name,event["public"],bank)
        per_event[name] = {m:evaluate(hall,x,event,truth,spec["reference_tolerances"]) for m,x in model.items()}
    for f,h in native["files"].items():
        if sha(out/f)!=h:
            raise ValueError("Changed native receipt")
        r = load(out/f)
        event = events[r["event"]]
        primary = event["online"]["3"]
        sample = primary["worlds"][r["ordinal"]]
        if sha(Path(r["database"])) != r["database_sha256"] or sample["history_digest"] != r["history_digest"]:
            raise ValueError("Changed native database or sampled history")
        distance = model["3"].distance(r["public"],event["public"]["values"])
        audited.append(dict(event=r["event"],ordinal=r["ordinal"],originally_empty=not event["legacy_box"]["worlds"],
             distance=distance, compatible=distance<=primary["lambda_effective"]*model["3"].tau+1e-8, minimum=r["minimum_population"],
             gap_last_visible_people=r["public"][3]-event["public"]["values"][3]))
    expected = {(n,i) for n,e in events.items() for i in spec["native_ordinals"] if i<len(e["online"]["3"]["worlds"])}
    if {(r["event"],r["ordinal"]) for r in audited}!=expected or len(audited)!=len(expected):
        raise ValueError("Incomplete native audit")
    old_empty = {n for n,e in events.items() if not e["legacy_box"]["worlds"]}
    summary = dict(legacy_size=dict(Counter(len(e["legacy_box"]["worlds"]) for e in events.values())),
                   fixed_nroy_size=dict(Counter(len(e["fixed_template_nroy"]["worlds"]) for e in events.values())),
                   fixed_nroy_lambda=span([e["fixed_template_nroy"]["lambda_star"] for e in events.values()]))
    for m in model:
        rows = [v[m] for v in per_event.values()]
        ends = [x for v in rows for x in v["endpoints"]]
        summary[m] = dict(status=dict(Counter(v["status"] for v in rows)), nonempty=sum(bool(v["n"]) for v in rows),
            previously_empty_recovered=sum(per_event[n][m]["n"]>0 for n in old_empty),
            size=span([v["n"] for v in rows]), total=sum(v["n"] for v in rows),
            distinct_historical_states=span([v["distinct_historical_states"] for v in rows]),
            distinct_futures=span([v["distinct_futures"] for v in rows]),
            lambda_star=span([v["lambda_star"] for v in rows]),
            history_in_continuous_set=sum(v["reference_history_in_set"] for v in rows),
            physically_representable=sum(v["reference_physical"] for v in rows),
            blind_bracketed=sum(v["blind_bracketed"] for v in rows),released_bracketed=sum(v["released_bracketed"] for v in rows),
            future_band=sum(v["future_in_band"] for v in ends),joint_near=sum(v["joint_near"] for v in ends),
            exact_endpoint=sum(v["exact_sample"] for v in ends), endpoints=len(ends))
    summary["native"] = {}
    for name, rows in (("all",audited),("previously_empty",[r for r in audited if r["originally_empty"]]),
                       ("previously_admitted",[r for r in audited if not r["originally_empty"]])):
        passed = [r for r in rows if r["compatible"]]
        summary["native"][name] = dict(tested=len(rows),passed=len(passed),events=len({r["event"] for r in rows}),
            events_with_passing_probe=len({r["event"] for r in passed}), minimum_population=min((r["minimum"] for r in rows),default=None),
            last_visible_abs_error=span([abs(r["gap_last_visible_people"]) for r in rows]))
    write(out/"scores.json", json.loads(json.dumps(dict(summary=summary,per_event=per_event,native=audited,
        pool_seal=sha(out/"pool_seal.json"),native_seal=sha(out/"native_seal.json")),default=lambda x:x.item())))
    print(json.dumps(summary,ensure_ascii=False,indent=2),flush=True)
