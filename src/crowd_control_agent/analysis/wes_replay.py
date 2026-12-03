"""Re-score local peak severity and paired histories from sealed pedestrian archives."""
from collections import defaultdict
from contextlib import closing
from itertools import groupby
import json
from pathlib import Path
import sqlite3
from statistics import mean

import numpy as np

from crowd_control_agent.evaluation.budget_methods import csv_rows
from crowd_control_agent.provenance import digest, read, sha, write
from .ivr_replay import LABELS, inspection_rows, published_rows, score


def bund_traces(root, archive, cfg, spec):
    from crowd_control_agent.orchestration.native_capacity import THREADS, queued_worker
    from crowd_control_agent.simulation.massmotion import run_native_job

    case = spec["bund_trace"]
    site = archive / cfg["inspection"] / "native/test/bund_waterfront" / case["history"] / f"r{case['order']}"
    folders = [site / world / f"t{case['delay']}" / action for world in ("w00", "w01") for action in case["actions"]]
    tail = spec["bund_tail_trace"]
    batches = [folders, [archive / tail["directory"] / a for a in tail["actions"]]]
    worker = Path(__file__).with_name("bund_queue_trace.py")
    layout = root / "config/geometry/bund_behavior_layout.json"
    traces, hashes = {}, []
    for batch in batches:
        branches = trace_inputs(batch)
        job = dict(mode="probe", branches=branches, src=str(root / "src"), layout=str(layout),
                   layout_sha256=sha(layout), worker=sha(worker), queue=sha(worker.with_name("bund_queue.py")))
        out = archive / "wes_queue_traces" / digest(job)[:16]
        with queued_worker(THREADS):
            run_native_job(out, job, ["queues.json"], worker, "BUND_QUEUE_TRACE_JOB")
        traces.update(read(out / "queues.json"))
        hashes.append(sha(out / "queues.json"))
    return traces, hashes


def trace_inputs(folders):
    branches = []
    for folder in folders:
        run = read(folder / "run_files.json")
        audit = read(folder / "audit_job.json")
        database = sha(folder / "waterfront.mmdb")
        if (database != run["waterfront.mmdb"] or database != read(folder / "result.json")["database"] or
                sha(folder / "events.csv") != run["events.csv"] or
                sha(folder / "archive_states.json") != audit["archive_states_sha256"]):
            raise ValueError(f"Changed native queue inputs {folder}")
        branches.append(dict(folder=str(folder), database=database, events=run["events.csv"],
                             states=audit["archive_states_sha256"], audit_job=sha(folder / "audit_job.json")))
    return branches


def excess(peak, limit):
    return 100 * max(0, peak - limit) / limit


def component(name, limit, samples, start, dwell=1):
    peak = max(samples)
    eligible_peak = limit
    spans = []
    for yes, group in groupby(enumerate(samples, start), key=lambda p: p[1] > limit):
        if yes:
            episode = list(group)
            n = len(episode)
            episode_peak = max(x for _, x in episode)
            spans.append((n, episode_peak))
            if n >= dwell:
                eligible_peak = max(eligible_peak, episode_peak)
    return dict(name=name, limit=limit, peak=peak, wes=excess(peak, limit),
                gated=excess(eligible_peak, limit), peak_second=start+samples.index(peak),
                total_s=sum(n for n, _ in spans), longest_s=max((n for n, _ in spans), default=0),
                peak_episode_s=next((n for n, p in spans if p == peak), 0))


def station_flows(data, width=60):
    first, last = data["time"][0], data["time"][-1]
    values = {side: [0] * (last-first+1) for side in ("east", "west")}
    database = (data["folder"] / "station.mmdb").as_uri() + "?mode=ro"
    sql = """SELECT hall.ObjectName, CAST(d.FirstFrame AS INT)+1, COUNT(*)
             FROM CurrentFloorStatesRTree d JOIN ObjectDB hall ON hall.ObjectID=d.CurrentFloor
             JOIN CurrentFloorStatesRTree s ON s.AgentID=d.AgentID AND s.LastFrame+1=d.FirstFrame
             JOIN ObjectDB stair ON stair.ObjectID=s.CurrentFloor
             WHERE hall.ObjectName IN ('EastTicketHall','WestTicketHall')
               AND stair.ObjectName=replace(hall.ObjectName,'TicketHall','Stair')
               AND d.FirstFrame BETWEEN ? AND ?
             GROUP BY hall.ObjectName, d.FirstFrame"""
    with closing(sqlite3.connect(database, uri=True)) as db:
        for name, t, count in db.execute(sql, (first-1, last-1)):
            values[name.replace("TicketHall","").lower()][t-first] = count
    flows = {side: [sum(counts[i:i+width]) for i in range(len(counts)-width+1)]
             for side, counts in values.items()}
    if any(max(v) != data["side_peaks"][side.title()]["max_completed_per_window"] for side, v in flows.items()):
        raise ValueError(f"Stair rolling series disagrees with native count {database}")
    return flows


def containing_area(data, site):
    """Bound an unmeasured queue by everyone on the native surfaces containing it."""
    folder = data["folder"]
    database = folder / (site+".mmdb")
    if site == "station":
        floors, fps, limit = ("NorthPlatform", "SouthPlatform"), 1, 140
    else:
        floors = ("EntryPlaza", "EntryGate")
        fps, limit = read(folder / "run_job.json")["config"]["fps"], 95
        if sha(database) != data["row"]["database"]:
            raise ValueError(f"Changed plaza archive {database}")
    first, last = data["time"][0]*fps-1, data["time"][-1]*fps-1
    delta = np.zeros(last-first+2, dtype=int)
    sql = """SELECT f.FirstFrame, f.LastFrame FROM CurrentFloorStatesRTree f
             JOIN ObjectDB o ON f.CurrentFloor=o.ObjectID
             WHERE o.ObjectName IN (?,?) AND f.LastFrame>=? AND f.FirstFrame<=?"""
    with closing(sqlite3.connect(database.as_uri()+"?mode=ro", uri=True)) as db:
        for lo, hi in db.execute(sql, (*floors, first, last)):
            delta[max(int(lo), first)-first] += 1
            delta[min(int(hi), last)-first+1] -= 1
    peak = int(np.cumsum(delta).max())
    return peak, excess(peak, limit)


def physical(data, traces):
    site = data["row"]["site"]
    series, first = data["series"], data["time"][0]
    parts = []
    grid_bound = None
    if site == "station":
        flows = station_flows(data)
        for side in ("west", "east"):
            parts += [component(side+"_hall", 105, series[side], first, 10),
                      component(side+"_stair", 170, flows[side], first+59)]
    elif site == "gorge":
        for name in [*(f"cell{i}" for i in range(5)), "west_mouth", "east_mouth", "deck_stair_foot"]:
            limit = 20 if name.startswith("cell") else 32 if name == "deck_stair_foot" else 40
            parts.append(component(name, limit, series[name], first, 10))
    else:
        traced = traces.get(data["row"]["database"])
        for k in ("5_up", "5_down", "6_up", "6_down", "7_up", "7_down"):
            peak = data["row"]["entrance_peaks"].get(k, 0)
            if traced:
                part = component(k, 45, traced[k], first+1)
                if part["peak"] != peak:
                    raise ValueError(f"Native replay mismatch {k}")
            else:
                value = excess(peak, 45)
                part = dict(name=k, limit=45, peak=peak, wes=value, gated=value, peak_second=None,
                            total_s=None if value else 0, longest_s=None if value else 0,
                            peak_episode_s=None if value else 0)
            parts.append(part)
        grid_bound = excess(max(series["peak_cell"][1:]), 100)
        if grid_bound > max(p["wes"] for p in parts):
            raise ValueError(f"Upper platform peak needed for {data['folder']}")
    top = max(p["wes"] for p in parts)
    containing_peak, upper_bound = containing_area(data, site) if site != "bund_waterfront" else (None, grid_bound)
    ties = [p for p in parts if p["wes"] == top] if top else []
    winner = ties[0] if ties else {}
    return dict(wes=top, wes_high=max(top, upper_bound), containing_peak=containing_peak,
                gated=max(p["gated"] for p in parts),
                winners="|".join(p["name"] for p in ties), peak=winner.get("peak"),
                limit=winner.get("limit"), extra=winner["peak"]-winner["limit"] if winner else 0,
                peak_second=winner.get("peak_second"), peak_episode_s=winner.get("peak_episode_s", 0),
                longest_s=winner.get("longest_s", 0), total_s=winner.get("total_s", 0),
                all_floor_upper_bound_pct=grid_bound, components=parts)


def collect(archive, cfg, controls, limits, traces):
    by_folder = {}
    def measure(item):
        if item is None:
            return {}
        if item["folder"] not in by_folder:
            by_folder[item["folder"]] = physical(item, traces)
        return by_folder[item["folder"]]

    def score_row(meta, base, trial, tolerances):
        paired = score(meta, base, trial, tolerances)
        obs, usual = measure(trial), measure(base)
        fields = ("wes", "wes_high", "containing_peak", "gated", "winners", "peak", "limit", "extra", "peak_second", "peak_episode_s",
                  "longest_s", "total_s", "all_floor_upper_bound_pct", "components")
        return {**meta, **{k: paired[k] for k in ("physical_action", "threads", "action_database", "usual_database")},
                "source": trial["folder"].relative_to(archive).as_posix() if trial else None,
                "usual_wes": usual.get("wes"), "usual_wes_high": usual.get("wes_high"), "usual_gated": usual.get("gated"),
                **{k: obs.get(k) for k in fields}}
    main = published_rows(archive, cfg, controls, limits, score_row)
    panel, _ = inspection_rows(archive, cfg, controls, limits, score_row, keep_series=False)
    return main, panel


def stats(values):
    return dict(mean=mean(values), p95=float(np.quantile(values, .95, method="linear")),
                max=max(values)) if values else None


def tasks(rows):
    by_history = defaultdict(list)
    for r in rows:
        by_history[r["history"]].append(r)
    result = []
    for h, reps in sorted(by_history.items()):
        if sorted(r["order"] for r in reps) != [0, 1]:
            raise ValueError(f"Two distinct reference orders required for {h}")
        item = dict(history=h)
        for key in ("usual_wes", "wes", "usual_wes_high", "wes_high", "usual_gated", "gated"):
            obs = [r[key] for r in reps if r[key] is not None]
            item[key] = mean(obs) if len(obs) == 2 else None
            item[key+"_lower"] = sum(obs)/2
            item[key+"_max_order"] = max(obs) if len(obs) == 2 else None
        item["paired"] = item["wes"] is not None and item["usual_wes"] is not None
        result.append(item)
    return result


def paired_summary(rows):
    per_history = tasks(rows)
    pairs = [t for t in per_history if t["paired"]]
    delta = [t["wes"]-t["usual_wes"] for t in pairs]
    return dict(registered=len(per_history), paired=len(pairs),
                usual=stats([t["usual_wes"] for t in pairs]), action=stats([t["wes"] for t in pairs]),
                usual_upper=stats([t["usual_wes_high"] for t in pairs]), action_upper=stats([t["wes_high"] for t in pairs]),
                usual_gated=stats([t["usual_gated"] for t in pairs]), action_gated=stats([t["gated"] for t in pairs]),
                action_max_order=stats([t["wes_max_order"] for t in pairs]),
                action_all_lower=stats([t["wes_lower"] for t in per_history]),
                usual_all_lower=stats([t["usual_wes_lower"] for t in per_history]),
                better=sum(d<0 for d in delta), same=delta.count(0), worse=sum(d>0 for d in delta),
                tasks=per_history)


def summarize(main, panel, cfg):
    publication, conditions, decisions, strata = {}, {}, {}, {}
    for site in LABELS:
        policies = sorted({r["policy"] for r in main if r["site"] == site})
        publication[site] = {}
        for policy in policies:
            rows = [r for r in main if r["site"] == site and r["policy"] == policy]
            publication[site][policy] = paired_summary(rows)
            if policy == cfg["fixed_actions"][site]:
                strata[site] = {}
                for group in sorted({r["group"] for r in rows}):
                    selected = [r for r in rows if r["group"] == group]
                    paired = [r for r in selected if r["wes"] is not None and r["usual_wes"] is not None]
                    strata[site][group] = dict(registered_orders=len(selected), paired_orders=len(paired),
                                                usual=stats([r["usual_wes"] for r in paired]),
                                                action=stats([r["wes"] for r in paired]))
        conditions[site], decisions[site] = {}, {}
        by_condition = defaultdict(list)
        by_policy = defaultdict(list)
        for r in panel:
            if r["site"] != site:
                continue
            if not r["delay"] and r["policy"] in policies:
                by_condition[r["condition"],r["policy"]].append(r)
            if r["is_draw"] and r["delay"] == cfg["inspection_delays"][site] and r["policy"].endswith("/0.15"):
                by_policy[r["policy"]].append(r)
        for (condition, policy), rows in by_condition.items():
            conditions[site].setdefault(condition, {})[policy] = paired_summary(rows)
        for policy, rows in by_policy.items():
            decisions[site][policy] = paired_summary(rows)
    return dict(publication=publication, strata=strata, conditions=conditions, decisions=decisions)


def repair(archive, spec):
    path = archive / spec["repair_release"]
    if sha(path) != spec["repair_sha256"]:
        raise ValueError("Changed independent repair release")
    by_case = {}
    for name, screen in read(path)["screens"].items():
        if not name.startswith("independent/repair/"):
            continue
        supplement = read(path.parent / name / "summary.json")["measured"]["early"]
        case = []
        for row, receipt in zip(supplement, screen["early"]["outcomes"], strict=True):
            pair = {}
            for key, directory, db_key in (("usual", "baseline_folder", "baseline_database"),
                                           ("early", "trial_folder", "trial_database")):
                folder = Path(row[directory])
                audit = read(folder / "audit_receipt.json")
                if (read(folder / "run_files.json")["waterfront.mmdb"] != receipt[db_key] or
                        sha(folder / "audit_receipt.json") != read(folder / "audit_files.json")["audit_receipt.json"] or
                        max(audit["entrance_queue_peaks"].values(), default=0) != receipt["base_peak" if key=="usual" else "peak"]):
                    raise ValueError(f"Changed repair branch {folder}")
                peak = max((v for k, v in audit["entrance_queue_peaks"].items() if k[0] in "567"), default=0)
                q, cap = excess(peak, 45), excess(audit["peak_cell"], 100)
                pair[key] = dict(peak=peak, queue_wes=q, wes_low=q, wes_high=max(q, cap),
                                 upper_streak=audit["longest"].get("upper", 0))
            case.append(pair)
        by_case[name] = case
    return by_case


def command(args, spec):
    if args.stage not in ("plan", "diagnose") or args.out is None or any(
            x is not None for x in (args.config, args.workers, args.initializer, args.assessment, args.policy)):
        raise ValueError("Use plan or diagnose with --out pointing to the sealed archive root")
    root, archive = args.workspace.resolve(), args.out.resolve()
    if (spec["task_reduction"], spec["quantile"]) != ("mean_of_two_reference_order_scores", "linear_type_7"):
        raise ValueError("Unsupported history reduction or quantile")
    cfg = read(root / spec["replay_protocol"])
    if args.stage == "plan":
        return {**spec, "source_protocol": cfg}
    controls = read(root / "config/experiments/protocols/trc_sites.json")["sites"]
    limits = root / "config/experiments/protocols/trc_development_strata.json"
    traces, trace_hash = bund_traces(root, archive, cfg, spec)
    main, panel = collect(archive, cfg, controls, (limits, sha(limits)), traces)
    groups = summarize(main, panel, cfg)
    out, stem = root / "doc/record/assets", spec["id"]
    out.mkdir(parents=True, exist_ok=True)
    rows = main+panel
    csv_rows(out / (stem+"_逐项.csv"), [{**r, "components": json.dumps(r["components"]) if r["components"]
                                          else None} for r in rows])
    sources = [archive / cfg["publication"] / "release/test.json", archive / cfg["inspection"] / "publication/release.json"]
    dependencies = [Path(__file__), Path(__file__).with_name("ivr_replay.py"), Path(__file__).with_name("bund_queue_trace.py"),
                    Path(__file__).with_name("wes_replay_figures.py"), Path(__file__).with_name("bund_queue.py"),
                    root/"src/crowd_control_agent/evaluation/capacity_strata.py", limits,
                    root/"config/experiments/protocols/trc_sites.json", root/spec["replay_protocol"]]
    write(out / (stem+"_汇总.json"), dict(preset=spec, protocol=cfg, manuscript_sha256=sha(root/cfg["reference"]),
          inputs_sha256={p.relative_to(root).as_posix(): sha(p) for p in dependencies},
          archive_sha256={p.relative_to(archive).as_posix(): sha(p) for p in sources},
          queue_trace_sha256=trace_hash, repair=repair(archive, spec), **groups))
    from .wes_replay_figures import render
    figures = render(out, stem, cfg, groups)
    return dict(publication_rows=len(main), inspection_rows=len(panel), output=str(out),
                figures=[str(p) for p in figures])
