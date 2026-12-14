"""Rebuild Qinhuai scores and facility histories from sealed native outputs."""

from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import csv
import gzip
from itertools import groupby
from math import floor
from pathlib import Path

import numpy as np

from ..experiments import fuzimiao_track_b as runner, track_b_regime_probe as probe
from ..provenance import digest, freeze, read, sha
from ..simulation.fuzimiao import BRIDGES
from ..simulation.lkf_gate2_native import DIRECTIONS, Policy
from .lkf_replay import Episodes, QUALITY
from .urban_oracle_v2 import classify_history_v2, classify_panel_v2


def require(ok, why):
    if not ok:
        raise ValueError(why)


def facility(obj):
    """Disjoint native objects. Bridge approaches stop at the bank junctions."""
    key = obj.split("_", 1)[1]
    if key.startswith(("wende_", "wenyuan_")) and not key.endswith("_junction"):
        return key.split("_")[0]
    if key.startswith("pingjiang_") and key != "pingjiang_south":
        return "pingjiang"
    if key.startswith("square"):
        return "square"
    if key in ("north_apron", "north_staging", "north_gate", "north_outer"):
        return "north"
    if key in ("east_staging", "east_gate_mouth", "east_gate", "east_junction", "east_outer", "east_perimeter_n",
               "east_perimeter_bend"):
        return "east"
    if key in ("west_outer", "west_staging", "west_gate"):
        return "west"
    if key.startswith("dashiba") or key in ("wende_s_junction", "south_east_junction"):
        return "dashiba"
    if key.startswith("gongyuan") or key in ("wende_n_junction", "wenyuan_n_junction", "west_gongyuan"):
        return "gongyuan"
    return None


def row(name, metric, series, limit, job):
    values = np.asarray(series)
    hits = np.flatnonzero(values > limit)
    episodes = Episodes(1)
    previous = -2
    for i in hits:
        if episodes.last and i != previous + 1:
            episodes.last.clear()
        episodes.add(int(i)+1, (name,))
        previous = i
    fps = job["fps"]
    return episodes.row(name, metric, float(values.max()), limit, fps,
                        job["issue_frame"]/fps, job["stop_frame"]/fps, peak_s=(int(values.argmax())+1)/fps)


def ledger_check(folder, job, native):
    ledger = np.loadtxt(folder/"ledger.csv", dtype=np.int64, delimiter=",", skiprows=1, usecols=range(10))
    frame, wanted, born, exited, errors, outside, live, dwelling, waiting, residual = ledger.T
    n = job["frames"]
    arrivals = [r["arrival_frame"] for r in job["population"]["roster"]]
    require(np.array_equal(frame, np.arange(1, n+1)) and
            np.array_equal(np.bincount(arrivals, minlength=n).cumsum(), wanted) and
            np.all((born + outside == wanted) & (live + exited == born) & (live >= dwelling+waiting)) and
            np.all(ledger >= 0) and not np.any(errors | residual) and
            np.all(np.diff(born) >= 0) and np.all(np.diff(exited) >= 0) and
            len(arrivals) == native["desired_arrivals"] == born[-1] == native["born"] and
            exited[-1] == native["departed"] and outside[-1] == native["pending_outside"],
            f"Arrival ledger mismatch in {folder}")
    return ledger


def read_events(folder, job, native, ledger, cap):
    start, stop = job["issue_frame"], job["stop_frame"]
    policy = Policy(job["action"], start, stop, job["fps"])
    gates = native["actuation"]
    closed = {(e, d) for e in job["gate_inventory"] for d in DIRECTIONS if not policy.open(e, d, start)}
    expected = {(0, e, d, True) for e in job["gate_inventory"] for d in DIRECTIONS}
    for e, d in closed:
        expected.update(((start, e, d, False), (stop, e, d, True)))
    require(all(not gates[k] for k in ("state_errors", "forbidden_entries", "unauthorized_wave_entries",
                                       "wave_red_phase_entries")) and
            sorted(map(tuple, gates["state_changes"])) == sorted(expected), "Native gate state mismatch")
    roster = job["population"]["roster"]
    by_id, completed, visits = {}, {}, set()
    deck = {edge: k for k, edge in BRIDGES.items()}
    entries, bridges, routes, reversals = Counter(), Counter(), Counter(), Counter()
    crossings = {k: np.zeros((2, job["frames"]), dtype=int) for k in BRIDGES}
    dwell_starts, visits_by_route, dwell_frames = {}, Counter(), Counter()
    last, active, actual = {}, {}, Counter()
    with (folder/"events.csv").open() as stream:
        for r in csv.DictReader(stream):
            i, step = int(r["roster_index"]), int(r["frame"])
            origin, dest, kind = r["from"], r["to"], r["event"]
            person = roster[i]
            if kind == "enter":
                require(i not in by_id and origin == person["origin"] and step > person["arrival_frame"],
                        "Unexpected or premature admission")
                by_id[i] = step
            elif kind == "exit":
                require(i in by_id and i not in completed and dest == person["destination"], "Wrong exit")
                completed[i] = step
            elif kind == "activity_arrival":
                require(dest == person["activity"] and i not in visits, "Wrong visit")
                visits.add(i)
                visits_by_route[person["route"]] += 1
            elif kind == "dwell_start":
                require(i in visits and i not in dwell_starts, "Unscheduled voluntary stop")
                dwell_starts[i] = step
            elif kind == "dwell_end":
                duration = step - dwell_starts.pop(i)
                require(duration == person["dwell_frames"], "Changed visit duration")
                dwell_frames[person["route"]] += duration
            elif kind == "transition" and dest.startswith("route_"):
                edge = dest[6:]
                a, b = job["endpoints"][edge]["nodes"]
                require(origin in ("floor_"+a, "floor_"+b), "Unknown approach")
                direction = "a_to_b" if origin == "floor_"+a else "b_to_a"
                entries[edge+":"+direction] += 1
                if start < step <= stop:
                    require((edge, direction) not in closed, "Forbidden entry")
                    actual[edge+":"+direction] += 1
                if last.get(i) == edge:
                    phase = "during" if start < step <= stop else "post" if step > stop else "pre"
                    reversals[phase+":"+origin+":"+edge] += 1
                last[i] = edge
                if edge in deck:
                    active[i] = edge, origin, step, direction
            elif kind == "transition" and origin[6:] in deck:
                edge, entry, frame, direction = active.pop(i)
                require(edge == origin[6:] and entry != dest, "Incomplete deck crossing")
                k = deck[edge]
                crossings[k][DIRECTIONS.index(direction), frame-1] += 1
                bridges[k+":"+direction] += 1
                routes[person["route"]+":"+k] += 1
    n = job["frames"] + 1
    # The ledger labels both instants at the ends of a dwell interval.
    # Charge elapsed frames exactly once between the two timestamps.
    stops = sum(bool(r["dwell_frames"]) for r in roster)
    require(entries == gates["route_entries"] and not active and not dwell_starts and
            sum(dwell_frames.values()) + stops == ledger[:, 7].sum() and
            np.array_equal(np.bincount(list(by_id.values()), minlength=n)[1:].cumsum(), ledger[:, 2]) and
            np.array_equal(np.bincount(list(completed.values()), minlength=n)[1:].cumsum(), ledger[:, 3]) and
            all(i in visits for i in completed if roster[i]["activity"]), "Native event accounting failure")
    width = cap["flow_window_s"] * job["fps"]
    rows, rolling, peaks = [], {}, {}
    for k, counts in crossings.items():
        windows = np.cumsum(counts, axis=1)
        windows[:, width:] -= windows[:, :-width].copy()
        windows[:, :width-1] = 0
        rolling[k] = windows.sum(axis=0)
        peaks[k] = {d: int(v.max()) for d, v in zip(DIRECTIONS, windows)}
        rows.append(row(k, "rolling_flow", rolling[k], cap["rolling_people"][k], job))
    if policy.wave:
        require(gates["wave_approach_denied_frames"].get("west_staging", 0) > 0, "No west gate hold")
    return rows, rolling, dict(crossings=dict(bridges), by_route=dict(routes), immediate_returns=dict(reversals),
                      directional_peaks=peaks, visits=dict(visits_by_route),
                      voluntary_dwell_person_s={k: v/job["fps"] for k, v in dwell_frames.items()},
                      elapsed_trip_s=(sum(completed.values()) - sum(x["arrival_frame"] for x in roster)
                                      - sum(dwell_frames.values()))/job["fps"],
                      entry_counts_during_control=dict(actual),
                      reroute_entries=sum(native["active_diverted_entries"].values()))


def spatial(folder, job, ledger, cap, rolling):
    names = cap["occupancy_people"]
    fps = job["fps"]
    cell = cap["density_cell_m"]
    density = {k: Episodes(cap["density_duration_s"] * fps) for k in names}
    slow = {k: Episodes(cap["low_speed_duration_s"] * fps) for k in names}
    people = {k: np.zeros(job["frames"], dtype=int) for k in names}
    sustained = {k: np.zeros(job["frames"], dtype=bool) for k in names}
    refs, peak = {}, Counter()
    # Only occupied frames have trajectory rows. Expire all cell episodes across gaps.
    previous = 0
    with gzip.open(folder/"trajectories.csv.gz", "rt", newline="") as stream:
        data = csv.reader(stream)
        next(data)
        for index, group in groupby(data, key=lambda r: int(r[0])):
            require(index > previous and not np.any(ledger[previous:index-1, 6]), "Missing live trajectory frame")
            if index > previous+1:
                for value in (*density.values(), *slow.values()):
                    value.last.clear()
            previous = index
            counts, cells, blocked = Counter(), Counter(), Counter()
            ids = set()
            dwell = wait = 0
            for _, i, x, y, _, speed, obj, status, _ in group:
                require(i not in ids, "Duplicated track")
                ids.add(i)
                dwell += status == "voluntary_dwell"
                wait += status == "controlled_queue"
                if obj not in refs:
                    refs[obj] = facility(obj)
                k = refs[obj]
                if k is None:
                    continue
                counts[k] += 1
                point = (k, floor(float(x)/cell), floor(float(y)/cell))
                cells[point] += 1
                if status != "voluntary_dwell" and float(speed) < cap["low_speed_m_s"]:
                    blocked[point] += 1
            require((len(ids), dwell, wait) == tuple(ledger[index-1, 6:9]), "Ledger/trajectory discrepancy")
            hot, low = defaultdict(list), defaultdict(list)
            for point, count in cells.items():
                k = point[0]
                peak[k] = max(peak[k], count)
                if count / cell**2 > cap["density_people_m2"]:
                    hot[k].append(point)
            for point, count in blocked.items():
                if count >= cap["low_speed_min_people"]:
                    low[point[0]].append(point)
            for k in names:
                density[k].add(index, hot[k])
                slow[k].add(index, low[k])
                if hot[k] or low[k]:
                    for ep in (density[k], slow[k]):
                        for start in ep.last.values():
                            if index-start+1 >= ep.required:
                                sustained[k][start-1:index] = True
                people[k][index-1] = counts[k]
    require(not np.any(ledger[previous:, 6]), "Missing terminal tracks")
    rows, exposure = [], {}
    for k, threshold in names.items():
        over = (people[k] > threshold) | sustained[k]
        if k in rolling:
            over |= rolling[k] > cap["rolling_people"][k]
        exposure[k] = float(people[k][over].sum())/fps
        rows.append(row(k, "occupancy_people", people[k], threshold, job))
        for key, ep in (("density_duration_s", density[k]), ("low_speed_duration_s", slow[k])):
            rows.append(ep.row(k, key, ep.longest/fps, cap[key], fps, job["issue_frame"]/fps,
                               job["stop_frame"]/fps, peak_density_people_m2=peak[k]/cell**2))
    return rows, {k: float(values.sum())/fps for k, values in people.items()}, exposure


def replay(task):
    folder, job, cap = task
    files = read(folder/"gate1_files.json")
    require(digest(read(folder/"gate1_job.json")) == digest(job) and
            set(files) == {*runner.PRODUCTS, "gate1_receipt.json"} and
            all(sha(folder/k) == v for k, v in files.items()), f"Changed branch products at {folder}")
    native = read(folder/"gate1_receipt.json")
    process = read(folder/"gate1_process.json")
    require(native["native_database_sha256"] == files["people.mmdb"] and
            native["public_observation_sha256"] == files["observations.json"] and
            all(native[k] == job[k] for k in ("population_sha256", "seed", "simulation_threads", "fps", "frames",
                                               "formal_benchmark_allowed", "included_in_main_denominator")) and
            native["action"] == job["action"]["id"] and native["success"] and
            not any(native[k] for k in ("max_mass_residual", "exit_errors", "route_audit_errors",
                                       "pending_at_initial_frame")), "Native receipt mismatch")
    obs = read(folder/"observations.json")
    public = {c["id"] for c in job["sensors"] if c["public"]}
    require(obs["issue_time"]*job["fps"] == job["issue_frame"] and
            {r["camera"] for r in obs["observations"]} == public and
            all(0 <= r["observed_at"] <= r["available_at"] <= obs["issue_time"] for r in obs["observations"]),
            "Unusable observations")
    ledger = ledger_check(folder, job, native)
    rows, rolling, audit = read_events(folder, job, native, ledger, cap)
    spatial_rows, person_s, exposure = spatial(folder, job, ledger, cap, rolling)
    # In B3 an orderly queue inside the designated buffer is a cost. Only
    # exhaustion of the exterior queue slots is a spillback constraint.
    buffers = cap.get("buffer_facilities", [])
    if buffers:
        for r in spatial_rows:
            if r["facility"] in buffers:
                r["diagnostic_only"] = True
        exposure = {k: v for k, v in exposure.items() if k not in buffers}
    rows.extend(spatial_rows)
    rows.append(row("boundary", "outside_pending_people", ledger[:, 5], cap["outside_pending_people"], job))
    pending = int(ledger[-1, 5:7].sum())
    require(pending == cap["terminal_unserved_people"] == 0, f"Unfinished trips at {folder}")
    audit.update(terminal_unserved=pending, zone_person_s=person_s,
                 controlled_wait_person_s=float(ledger[:, 8].sum())/job["fps"],
                 outside_person_s=float(ledger[:, 5].sum())/job["fps"])
    cost = float((ledger[:, 5] + ledger[:, 6] - ledger[:, 7]).sum())/job["fps"]
    if buffers:
        cost = audit.pop("elapsed_trip_s")
        audit.update(trip_person_s=cost, excess_exposure_person_s=exposure)
        cost += sum(exposure.values()) + cap["terminal_weight_s"]*pending
        audit["total_cost_person_s"] = cost
        audit["queue_diagnostics"] = [r for r in rows if r.get("diagnostic_only")]
        rows = [r for r in rows if not r.get("diagnostic_only")]
    score = dict(margin=int(any(r["exceedance"] for r in rows)), J=cost/native["born"],
                 effective=job["action"]["id"] == "u0" or audit["reroute_entries"] > 0)
    receipt = dict(receipt=native, process=process, products=files, job_sha256=digest(job))
    return score, receipt, rows, audit


def sensitivity(out, plan):
    """Change rolling-flow budgets alone, never the registered scores."""
    actions = [a["id"] for a in plan["scene"]["actions"]]
    hurdles = {a["id"]: a["activation_hurdle"] for a in plan["scene"]["actions"]}
    scans = {}
    for c in plan["candidates"]:
        data = [read(probe._score_path(out, c["id"], i)) for i in range(len(c["corner_states"]))]
        result = {}
        for scale in plan["protocol"]["sensitivity_scale"]:
            panel = {}
            for i, w in enumerate(data):
                panel[i] = {}
                for a in actions:
                    over = any((r["value"] > scale*r["threshold"] if r["metric"] == "rolling_flow"
                                else r["exceedance"]) for r in w["facility_summaries"][a])
                    panel[i][a] = {**w["scores"][a], "margin": int(over)}
            cls = classify_panel_v2(panel, actions, hurdles, 0, {}, plan["protocol"]["tau_cond"])
            result[str(scale)] = dict(regime=cls["regime"], reversals=cls.get("reversals", []),
                                      safe=cls["coverage_profile"]["per_action_safe_rate"])
        scans[c["id"]] = result
    return scans


def replicated_panel(out, plan):
    """Only pool identical ordered demand states on this host, never different presets."""
    candidates = plan["candidates"]
    keys = {digest([(w["id"], w["state"]) for w in c["corner_states"]]) for c in candidates}
    if len(keys) != 1 or len(candidates) < 2:
        return None
    seeds = [c["seed"] for c in candidates]
    actions = [a["id"] for a in plan["scene"]["actions"]]
    hurdles = {a["id"]: a["activation_hurdle"] for a in plan["scene"]["actions"]}
    panel = {}
    for i, w in enumerate(candidates[0]["corner_states"]):
        by_seed = {c["seed"]: read(probe._score_path(out, c["id"], i))["scores"] for c in candidates}
        panel[i] = {a: {s: by_seed[s][a] for s in seeds} for a in actions}
    return classify_history_v2(panel, actions, hurdles, 0, {}, seeds, plan["protocol"]["tau_cond"],
                               expected_worlds=len(panel), expected_seeds=len(candidates))


def shared_panels(out, plan):
    """Reference already verified sealed worlds, never add them to the native count."""
    actions = [a["id"] for a in plan["scene"]["actions"]]
    hurdles = {a["id"]: a["activation_hurdle"] for a in plan["scene"]["actions"]}
    views = {}
    for name, panel in plan.get("panels", {}).items():
        scores, refs, prefixes = {}, [], set()
        for index, (source, member) in enumerate(panel["members"]):
            data = read(probe._score_path(out, source, member))
            for record in data["receipts"].values():
                native = record["receipt"]
                prefixes.add((native["preissue_state_sha256"], native["public_observation_sha256"]))
            scores[index] = data["scores"]
            refs.append(dict(candidate=source, member=member, content_sha256=data["content_sha256"]))
        require(len(prefixes) == 1, "Mixed histories in derived Qinhuai panel")
        cls = classify_panel_v2(scores, actions, hurdles, 0, {}, plan["protocol"]["tau_cond"],
                                expected_worlds=len(refs))
        views[name] = dict(classification=cls, observed_regime=cls["regime"], members=refs,
                           target_regime=panel["target_regime"], additional_native_branches=0)
    return views


def evaluate(root, out, plan, workers):
    actions = [a["id"] for a in plan["scene"]["actions"]]
    plan_id = digest(plan)
    source = {p.name: sha(p) for p in (Path(__file__), Path(__file__).with_name("urban_oracle_v2.py"),
                                       Path(__file__).with_name("lkf_replay.py"))}
    inputs = ((folder, runner.job_for(root, plan, c, w, a), plan["capacity"])
              for c, _, w, a, folder in runner.tasks(out, plan))
    with ProcessPoolExecutor(max_workers=workers) as pool:
        results = pool.map(replay, inputs)
        for c in plan["candidates"]:
            prefixes = set()
            for i, w in enumerate(c["corner_states"]):
                scores, receipts, summaries, metrics = {}, {}, {}, {}
                for arm in actions:
                    scores[arm], receipts[arm], summaries[arm], metrics[arm] = next(results)
                    native = receipts[arm]["receipt"]
                    prefixes.add((native["public_observation_sha256"], native["preissue_state_sha256"]))
                require(len(prefixes) == 1, "Mismatched paired observation or pre-issue physical state")
                binding = probe._binding(plan_id, c, i, w)
                payload = dict(binding=binding, quality=dict.fromkeys(sorted(QUALITY), True),
                               scores=scores, receipts=receipts, facility_summaries=summaries,
                               zone_metrics=metrics, evaluator_sha256=source,
                               dispatch_provenance={"node": "vdi-linux" if plan["wine"] else "local-windows"},
                               included_in_main_denominator=False, formal_benchmark_allowed=False)
                path = probe._score_path(out, c["id"], i)
                freeze(path, {**payload, "content_sha256": digest(payload)})
                probe.verify_sealed_record(path, binding, actions, wine=plan["wine"])
    report = probe._evaluate(out, plan, plan_id)
    report["rolling_flow_sensitivity"] = sensitivity(out, plan)
    if plan.get("panels"):
        report["derived_panels"] = shared_panels(out, plan)
    replicated = replicated_panel(out, plan)
    if replicated:
        report["replicated_panel"] = replicated
    freeze(out/"probe_evaluation.json", report)
    return report
