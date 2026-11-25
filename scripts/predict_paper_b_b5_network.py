"""Fit travel times on the separate development panel and seal all forward queue predictions."""
from collections import Counter, defaultdict
import csv
import math
from pathlib import Path

import numpy as np

from paper_b_b5_network import delay_kernel, entrance_step, limits
from run_paper_b_b5_network import LEGACY, OUT, SPEC, cells, key, load, locations, save, sha


def read_events(branch):
    with (branch/"b5_events.csv").open(newline="") as stream:
        return [(int(t), int(a), k, int(s), int(o), int(d)) for t,a,k,s,o,d in list(csv.reader(stream))[1:]]


def estimate():
    samples = defaultdict(list)
    for cell in cells("development"):
        case, _, _, world, action = cell
        folder, branch = locations(cell)
        cfg = load(folder/"effective_config.json")
        end = cfg["cutoff_s"] + cfg.get("evaluation_s", cfg.get("horizon_s", 0))
        started, tails, alternate = {}, {}, {}
        for t, aid, kind, side, origin, target in read_events(branch):
            if kind in ("start", "internal", "external"):
                started[aid] = (t, side, origin, kind)
            elif kind == "tail":
                tails[aid,target] = t
            elif kind == "divert":
                alternate[aid] = (t, side, origin, target)
        if action in ("two_way", "baseline"):
            for aid, (t,side,edge,kind) in started.items():
                # The warm-up is shared within paired worlds and is counted once.
                if t < cfg["cutoff_s"] and world != SPEC[case]["worlds"][0]:
                    continue
                arrival = tails.get((aid,edge)); outcome = ((arrival if arrival is not None else end)-t, arrival is not None)
                samples[case,kind,side,edge].append(outcome)
                samples[case,kind,side,-1].append(outcome)
        if action == "closed":
            for aid, (t,side,source,target) in alternate.items():
                arrival = tails.get((aid,target)); outcome = ((arrival if arrival is not None else end)-t, arrival is not None)
                samples[case,"divert",side,target].append(outcome)
                samples[case,"divert",side,-1].append(outcome)
    return {k:delay_kernel(v) for k,v in samples.items()}, {str(k):[len(v),sum(int(b) for _,b in v)] for k,v in samples.items()}


def ranking(folder):
    people = load(folder/"geometry/visitors.json")
    routes = [Counter(), Counter()]
    for floor, _, ranks, _ in people:
        side = ("LowerPromenade", "MainPlatform").index(floor)
        routes[side][tuple(ranks[:2])] += 1
    return [{k:n/sum(c.values()) for k,n in c.items()} for c in routes]


def schedule(line, t, n, kernel):
    for lag, p in kernel.items():
        if t+lag < len(line):
            line[t+lag] += n*p


def simulate(cell, model, kernels, routing, experiment=LEGACY):
    if model not in ("instant", "free_speed", "same_second", "network", "adjacent", "revised"):
        raise ValueError(f"Unknown B5 model {model!r}")
    case, _, _, world, action = cell
    folder, _ = locations(cell, experiment)
    cfg, panel = load(folder/"effective_config.json"), experiment.spec[case]
    cut = cfg["cutoff_s"]
    end = cut + (cfg["evaluation_s"] if case == "hall" else panel["horizon_s"])
    edges = [(s,s) for s in range(2)] if case == "hall" else [(ch,s) for ch in cfg["channels"] for s in range(2)]
    due = {e:np.zeros(end+1) for e in edges}

    def transport(kind, side, edge):
        if model == "instant" or kind == "divert" and model in ("same_second", "adjacent"):
            return {0:1.}
        if model == "free_speed":
            rows, gap = cfg["grid_rows"], cfg["grid_spacing_m"]
            portal = rows*gap/2+15
            bound = portal-cfg["receiver_strip_depth_m"]
            if kind == "external":
                return {max(1,math.ceil((bound+portal-8)/1.25)):1.}
            counts = Counter(max(1,math.ceil((bound-(r-(rows-1)/2)*gap)/1.25)) for r in range(rows))
            return {t:n/rows for t,n in counts.items()}
        curve = kernels.get((case,kind,side,edge),kernels.get((case,kind,side,-1)))
        if curve is None:
            raise ValueError(f"No independent delay evidence for {case}/{kind}/{side}/{edge}")
        return curve

    if case == "hall":
        warm = cfg["history_rates_per_side"]
        for t in range(end):
            dt = t-cut-cfg["remaining_dwell_s"][world]
            counts = ([warm[t-1]]*2 if 1<=t<cut else cfg["world_requests_per_s"][world]
                      if 0<=dt<cfg["internal_request_window_s"] else [0,0])
            for side, n in enumerate(counts):
                if n:
                    schedule(due[side,side],t,n,transport("internal",side,side))
                if 0<=t-cut<cfg["external_arrival_window_s"]:
                    schedule(due[side,side],t+1,cfg["external_people_per_direction_per_s"],transport("external",side,side))
    else:
        for t in range(end):
            dt=t-cut
            if 1<=t<=cfg["warmup_requests"]["duration_s"]:
                counts=[cfg["warmup_requests"]["per_level_per_s"]]*2
            elif 0<=dt<2*cfg["request_block_s"]:
                counts=cfg["world_first_rates_up_down"]["reference"]
                if dt>=cfg["request_block_s"]:
                    counts=counts[::-1]
            else:
                continue
            start=max(t,cut+cfg["remaining_dwell_at_cutoff_s"]["reference"]) if dt>=0 else t
            for side, n in enumerate(counts):
                for (edge,_), weight in routing[side].items():
                    schedule(due[edge,side], start, n*weight, transport("start",side,edge))

    links = [] if case == "hall" else [((cfg["study_channel"], side), (ch, side))
            for ch in cfg["channels"] if ch != cfg["study_channel"] for side in range(2)]
    moves = {link: np.zeros(end + 1) for link in links}
    transit = dict.fromkeys(links, 0.)
    queue = dict.fromkeys(edges, 0.)
    detailed = model in ("revised", "adjacent")
    out, permitted, walking, after_service = [], [], [], []
    for t in range(end+1):
        capacity = {e:limits(case,cfg,panel,action,t,*e) for e in edges}
        first = {edge: line[t] for edge, line in due.items()}
        available = {e:queue[e]+first[e] for e in edges}
        arrivals = {link: line[t] for link, line in moves.items()}
        for (_, dest), count in arrivals.items():
            available[dest] += count
        leaves = {}
        if case == "bund" and model != "instant" and t < end:
            for e in edges:
                edge, side = e
                if capacity[e][0] or not available[e]:
                    continue
                options={alt:p for (pref,alt),p in routing[side].items() if pref==edge and capacity[alt,side][0]>0}
                total=sum(options.values())
                if not total:
                    raise ValueError("Closed approach has no calibrated accessible alternative")
                for dest, fraction in options.items():
                    n=available[e]*fraction/total
                    link = (e, (dest, side))
                    leaves[link] = n
                    if model in ("same_second", "adjacent"):
                        available[dest,side] += n
                        arrivals[link] += n
                    else:
                        curve=transport("divert",side,dest)
                        if curve.get(0,0)>0:
                            raise ValueError("Distinct entrance areas must have positive transfer time")
                        schedule(moves[link],t,n,curve)
        if t>cut:
            out.append([available[e] for e in edges])
        if t < end:
            step = entrance_step(queue, transit, first, leaves, arrivals, {}, capacity)
            queue, transit = step.queues, step.in_transit
            if detailed:
                permitted.append([step.admitted[e] for e in edges])
                if t >= cut:
                    walking.append([transit[link] for link in links])
                    after_service.append([queue[e] for e in edges])
    result = dict(edges=edges, queue_before_service=out)
    if detailed:
        result.update(links=links, permits_from_start=permitted, transit_after_service=walking, queue_after_service=after_service)
    return result


def predict():
    development = load(OUT/"development_seal.json")
    if development["registration"] != sha(OUT/"registration.json"):
        raise ValueError("Calibration registration mismatch")
    for cell in cells("development"):
        receipt=OUT/"receipts/development"/(key(cell)+".json")
        if sha(receipt)!=development["files"][key(cell)] or sha(locations(cell)[1]/"b5_events.csv")!=load(receipt)["outputs"]["b5_events.csv"]:
            raise ValueError("Calibration events changed")
    kernels, samples=estimate()
    # Use development aggregate route preferences. Evaluation applicant identities and future outcomes are unopened.
    first=next(c for c in cells("development") if c[0]=="bund")
    routing=ranking(locations(first)[0])
    predictions={}
    for cell in cells("evaluation"):
        models=("instant","free_speed","network") if cell[0]=="hall" else ("instant","same_second","network")
        predictions[key(cell)]={m:simulate(cell,m,kernels,routing) for m in models}
    save(OUT/"calibration.json", dict(samples_observed=samples,delay_mass={str(k):v for k,v in kernels.items()},routing=[{str(k):v for k,v in c.items()} for c in routing]))
    save(OUT/"predictions.json",predictions)
    save(OUT/"prediction_seal.json",dict(registration=sha(OUT/"registration.json"),development=sha(OUT/"development_seal.json"),
         calibration=sha(OUT/"calibration.json"),predictions=sha(OUT/"predictions.json"),
         source=sha(Path(__file__)),equations=sha(Path(__file__).with_name("paper_b_b5_network.py"))))
    print("Sealed forecasts for",len(predictions),"paired branches",flush=True)
