"""Test the revised B5 against independent native inventories, physical crossings and paired outcomes."""
import csv
import sqlite3
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import mean

import numpy as np

from audit_paper_b_b5_archives import bund_floor_regions
from check_paper_b_b5_decisions import compare_decisions, paired_effects
from paper_b_b5_network import entrance_step
from predict_paper_b_b5_network import read_events
from run_paper_b_b5_conservation_retest import forecast_path, freeze
from run_paper_b_b5_network import cells, key, load, locations, sha
from score_paper_b_b5_network import frame_records, one, summarize


def walking_person_seconds(folder, branch, trips, cut, end):
    """Locate each observed detour in the archive, counting each person once per service snapshot."""
    mapping = bund_floor_regions(load(folder/"effective_config.json"), load(folder/"geometry/behavior_layout.json"))
    found, by_region = Counter(), Counter()
    with sqlite3.connect((branch/"behavior.mmdb").as_uri()+"?mode=ro", uri=True) as db:
        regions = {i:mapping.get(n, "other") for i,n in db.execute("select ObjectID,ObjectName from ObjectDB")}
        for aid,first,last,floor in db.execute("select AgentID,FirstFrame,LastFrame,CurrentFloor from CurrentFloorStatesRTree"):
            if aid in trips:
                start, stop, _ = trips[aid]
                seconds = max(0, min(int(last)+1, stop, end) - max(int(first), start, cut))
                found[aid] += seconds
                by_region[regions[int(floor)]] += seconds
    if any(found[aid] != max(0, min(end, stop)-max(cut, start)) for aid,(start,stop,_) in trips.items()):
        raise ValueError("A walking person is missing or duplicated in the native physical regions")
    return {r:n for r,n in by_region.items() if n}


def entrance_audit(cell, experiment, forecast):
    folder, branch = locations(cell, experiment)
    cfg = load(folder/"effective_config.json")
    cut = cfg["cutoff_s"]
    end = cut + (cfg["evaluation_s"] if cell[0] == "hall" else experiment.spec["bund"]["horizon_s"])
    edges = [tuple(e) for e in forecast["revised"]["edges"]]
    links = [(tuple(a),tuple(b)) for a,b in forecast["revised"]["links"]]
    first, leaves, arrivals = (defaultdict(Counter) for _ in range(3))
    trips = {}
    for t,aid,kind,side,origin,target in read_events(branch):
        if t >= end:
            continue
        link = (origin,side), (target,side)
        if kind == "divert":
            if aid in trips:
                raise ValueError("Unexpected second diversion of the same first trip")
            trips[aid] = (t, end, link)
            leaves[t][link] += 1
        elif kind == "tail":
            if target == origin:
                first[t][target,side] += 1
            else:
                start, stop, original_link = trips[aid]
                if link != original_link or stop != end or t <= start:
                    raise ValueError("Unmatched or repeated arrival at neighbor")
                trips[aid] = (start, t, link)
                arrivals[t][link] += 1
    gates = {(r["second"], (r["edge"],r["side"])):r for r in frame_records(branch/"b5_gates.csv")}
    census = {}
    if links:
        for r in frame_records(branch/"b5_link_census.csv"):
            ix = r["second"], ((r["origin"],r["side"]), (r["target"],r["side"]))
            if ix in census:
                raise ValueError("Duplicate link snapshot")
            census[ix] = r["people"]
    queue, walking = dict.fromkeys(edges, 0), dict.fromkeys(links, 0)
    path, q_path = [], []
    mass_error = link_error = queue_error = 0
    for t in range(end):
        previous = sum(queue.values()) + sum(walking.values())
        cap = {e:(gates[t,e]["control"],gates[t,e]["receiving"]) for e in edges}
        result = entrance_step(queue, walking, first[t], leaves[t], arrivals[t], {}, cap)
        queue, walking = result.queues, result.in_transit
        balance = sum(queue.values()) + sum(walking.values()) + sum(result.admitted.values()) - previous - first[t].total()
        mass_error = max(mass_error, abs(balance))
        for e in edges:
            queue_error = max(queue_error, abs(queue[e]-gates[t,e]["queue"]), abs(result.admitted[e]-gates[t,e]["admitted"]))
        for link,n in walking.items():
            link_error = max(link_error, abs(n-census[t,link]))
        if t >= cut:
            q_path.append([gates[t,e]["queue"] for e in edges])
            path.append([census[t,link] for link in links])
    if max(mass_error, link_error, queue_error):
        raise ValueError(f"Native conservation mismatch at {key(cell)}: {mass_error}, {link_error}, {queue_error}")
    record = dict(link_checks=(end-cut)*len(links), queue_checks=(end-cut)*len(edges),
                  mass_max_error=mass_error, queue_max_error=queue_error, link_max_error=link_error)
    if not links:
        return record
    walk = np.asarray(path)
    total = walk.sum(axis=1)
    reopen = cut + cfg["control_s"]
    if any(not cut <= start < reopen for start,_,_ in trips.values()):
        raise ValueError("Detour occurred outside the control window")
    placed = walking_person_seconds(folder, branch, trips, cut, end)
    if sum(placed.values()) != int(total.sum()):
        raise ValueError("Physical placement and live walking-task census differ")
    before = sum(stop < reopen for _,stop,_ in trips.values())
    recovery = sum(reopen <= stop < end for _,stop,_ in trips.values())
    if len(trips) - before != total[cfg["control_s"]-1] or len(trips)-before-recovery != total[-1]:
        raise ValueError("Intervention and recovery windows do not close")
    record.update(leaves=len(trips), arrived_during=before, arrived_recovery=recovery, at_reopen=int(total[cfg["control_s"]-1]),
                  at_end=int(total[-1]), placed_person_s=placed, actual_walking=total.tolist(),
                  reached_delays=[stop-start for start,stop,_ in trips.values() if stop < end], forecasts={})
    for name in ("adjacent","revised"):
        pred = np.asarray(forecast[name]["transit_after_service"])
        if pred.shape != walk.shape:
            raise ValueError("Unaligned link forecast")
        record["forecasts"][name] = dict(link_mae=float(abs(pred-walk).mean()),
            total_walk_mae=float(abs(pred.sum(axis=1)-total).mean()), walking=pred.sum(axis=1).tolist(),
            postservice_queue_mae=float(abs(np.asarray(forecast[name]["queue_after_service"])-q_path).mean()))
    return record


def section_audit(cell, experiment, forecast):
    folder, branch = locations(cell, experiment)
    cfg = load(folder/"effective_config.json")
    cut, duration = cfg["cutoff_s"], cfg["control_s"]
    end = cut + experiment.spec["bund"]["horizon_s"]
    names = forecast["regions"]
    measured = defaultdict(dict)
    with (branch/"b5_regions.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            t = int(row["second"])
            if cut <= t <= end:
                if row["region"] in measured[t]:
                    raise ValueError("Duplicate region snapshot")
                measured[t][row["region"]] = int(row["people"])
    if any(set(measured[t]) != set(names) for t in range(cut,end+1)):
        raise ValueError("Incomplete disjoint region census")
    truth = np.asarray([[measured[t][n] for n in names] for t in range(cut+1,end+1)])
    region_errors = {}
    for label in ("physical", "permit_as_floor_crossing"):
        predicted = np.asarray(forecast[label])
        errors = abs(predicted - truth)
        region_errors[label] = dict(all_mae=float(errors.mean()), floor_mae=float(errors[:,:2].mean()),
                                    passage_mae=float(errors[:,2:-1].mean()), minimum=float(predicted.min()))
    permits = {}
    issued, crossed, timing = Counter(), Counter(), Counter()
    passage_names = {str(ch) for ch in cfg["channels"]}
    for t,aid,kind,side,_,target in read_events(branch):
        if kind == "admit":
            if aid in permits:
                raise ValueError("Repeated first-trip admission")
            permits[aid] = t, target, side
            if cut <= t < end:
                issued[t,target,side] += 1
    with (branch/"b5_crossings.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            t, a, b = int(row["second"]), row["origin"], row["target"]
            if not cut < t <= end or a not in ("lower","upper") or b not in passage_names:
                continue
            side, ch = int(a == "upper"), int(b)
            crossed[t-1,ch,side] += 1
            if ch == cfg["study_channel"] and t <= cut + duration:
                permit = permits.get(int(row["agent"]))
                if permit is None or permit[0] >= t:
                    timing["no_earlier_first_trip_permit"] += 1
                elif permit[1:] != (ch,side):
                    timing["different_permitted_edge_or_direction"] += 1
                else:
                    timing["before_control" if permit[0] < cut else "during_control"] += 1
    bad_edges = bad_regions = peak = cumulative_peak = 0
    drift = Counter()
    for t in range(cut,end):
        displaced = Counter()
        for ch in cfg["channels"]:
            for side,floor in enumerate(("lower","upper")):
                delta = issued[t,ch,side] - crossed[t,ch,side]
                bad_edges += int(delta != 0)
                displaced[floor] -= delta
                displaced[str(ch)] += delta
        # Substitute permits only for floor -> passage entries. Keep every other true crossing.
        bad_regions += sum(v != 0 for v in displaced.values())
        peak = max(peak, *(abs(v) for v in displaced.values()))
        drift.update(displaced)
        cumulative_peak = max(cumulative_peak, *(abs(v) for v in drift.values()))
    study = cfg["study_channel"]
    u = [(t,study,s) for t in range(cut,cut+duration) for s in (0,1)]
    if sum(crossed[k] for k in u) != timing.total():
        raise ValueError("Physical crossing count and permit match disagree")
    return dict(region_forecasts=region_errors, edge_disagreements=bad_edges, substituted_region_errors=bad_regions,
                max_substituted_step_error=peak, max_accumulated_substitution_error=cumulative_peak,
                study_entries=timing.total(), timing=dict(timing), peak_grants=max(issued[k] for k in u),
                peak_entries=max(crossed[k] for k in u), bins_above_one=sum(crossed[k]>1 for k in u))


def analyze(cell, experiment):
    item = load(forecast_path(experiment,cell))
    row = one(cell, {key(cell):item["queue"]}, experiment)
    row["conservation"] = entrance_audit(cell, experiment, item["queue"])
    if cell[0] == "bund":
        row["sections"] = section_audit(cell, experiment, item["region"])
        if row["sections"]["study_entries"] != sum(row["region"]["control_entries"]):
            raise ValueError("Physical section differs from native database crossings")
    return row


def score(experiment, workers):
    output = experiment.output
    seal = load(output/"evaluation_seal.json")
    if seal["prediction"] != sha(output/"prediction_seal.json"):
        raise ValueError("Native panel and predictions have different origins")
    tasks = list(cells("evaluation", experiment))
    for c in tasks:
        path = output/"receipts/evaluation"/(key(c)+".json")
        if sha(path) != seal["files"][key(c)]:
            raise ValueError("Changed evaluation receipt")
    with ThreadPoolExecutor(max_workers=workers) as pool:
        rows = dict(zip((key(c) for c in tasks), pool.map(lambda c: analyze(c,experiment),tasks), strict=True))
    summary = summarize(rows, experiment)
    for case, baseline in (("hall","baseline"), ("bund","two_way")):
        panel = experiment.spec[case]
        candidates = [(c[1],c,rows[key(c)],rows[key((*c[:-1],baseline))]) for c in tasks if c[0] == case and c[-1] != baseline]
        thresholds = [panel["queue_limit"]] if case == "hall" else panel["cell_limits"]
        summary[case]["decisions"] = {str(n):compare_decisions(candidates,panel,n) for n in thresholds}
        summary[case]["paired_effects"] = paired_effects(candidates)
    b = [rows[key(c)] for c in tasks if c[0]=="bund"]
    cs = [row["conservation"] for row in b]
    sec = [row["sections"] for row in b]
    s = summary["bund"]
    s["link_balance"] = {n:sum(r[n] for r in cs) for n in ("link_checks","leaves","arrived_during","arrived_recovery","at_reopen","at_end")}
    s["link_balance"]["max_error"] = max(r["link_max_error"] for r in cs)
    delays = [lag for r in cs for lag in r["reached_delays"]]
    s["link_balance"]["observed_lag_s_min_median_max"] = [min(delays), float(np.median(delays)), max(delays)] if delays else []
    # Legacy queue peaks sample the physical tail at the next tick as well.
    s["link_balance"]["arrivals_on_next_tick"] = s["reached"] - len(delays)
    placement = Counter()
    for r in cs:
        placement.update(r["placed_person_s"])
    s["link_balance"]["placed_person_s"] = dict(placement)
    s["section_substitution"] = dict(edge_disagreements=sum(r["edge_disagreements"] for r in sec),
        region_errors=sum(r["substituted_region_errors"] for r in sec),
        max_step_error=max(r["max_substituted_step_error"] for r in sec),
        max_accumulated_error=max(r["max_accumulated_substitution_error"] for r in sec))
    s["region_forecasts"] = {m:{n:mean(r["region_forecasts"][m][n] for r in sec)
                                for n in ("all_mae","floor_mae","passage_mae")} for m in sec[0]["region_forecasts"]}
    s["walking_forecasts"] = {m:{n:mean(r["forecasts"][m][n] for r in cs) for n in ("link_mae","total_walk_mae","postservice_queue_mae")}
                              for m in ("adjacent","revised")}
    metered = [rows[key(c)]["sections"] for c in tasks if c[0]=="bund" and c[-1]=="metered"]
    permit_times = Counter()
    for item in metered:
        permit_times.update(item["timing"])
    s["metering"] = dict(branches=len(metered), direction_seconds=2*len(metered)*experiment.spec["bund"]["control_s"],
                         peak_issued=max(r["peak_grants"] for r in metered), peak_crossed=max(r["peak_entries"] for r in metered),
                         physical_bins_above_one=sum(r["bins_above_one"] for r in metered), matched_entries=dict(permit_times))
    for r in rows.values():
        r.pop("cohort")
    source = Path(__file__).resolve()
    checks = {n:sha(source.with_name(n)) for n in (source.name,"audit_paper_b_b5_archives.py","score_paper_b_b5_network.py",
                                                  "check_paper_b_b5_decisions.py","read_paper_b_b5_native_sdk.py")}
    positions = {key(c):sha(output/"archive/evaluation"/key(c)/"positions.json") for c in tasks}
    freeze(output/"results.json", dict(cases=rows, summary=summary, scoring_sources=checks,
                                      archives=positions, evaluation_seal=sha(output/"evaluation_seal.json")))
    print(f"Scored {len(tasks)} original native databases", flush=True)
