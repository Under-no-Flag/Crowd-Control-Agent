"""Re-score sealed MassMotion evidence with an all-task intervention denominator."""
from collections import defaultdict
import json
from csv import DictReader
from functools import lru_cache

from crowd_control_agent.evaluation.budget_methods import csv_rows
from crowd_control_agent.evaluation.capacity_strata import station_capacity
from crowd_control_agent.evaluation.inspection_timing import spatial, summarize
from crowd_control_agent.experiments.inspection_timing import verify_branch
from crowd_control_agent.provenance import digest, read, sha, write

from .series import longest, records


LABELS = {"station": "双端车站", "gorge": "窄桥景区", "bund_waterfront": "常规外滩"}
ACTIONS = {
    "usual": "维持现状", "two_way": "维持现状", "open_east": "开东端备用闸",
    "open_west": "开西端备用闸", "field_dispatch": "按队列开备用闸",
    "sustained_dispatch": "按持续队列开备用闸", "meter": "入口按计数暂缓放行",
    "loop": "单向环线", "loop_meter": "单向环线与暂缓放行", "split": "7号上行、6号下行",
    "up_only": "7号只上", "down_only": "7号只下", "metered": "7号波次限流",
}


def verified_files(folder, row):
    stage = "sensors" if row["site"] == "station" else "audit"
    manifests = [read(folder / f"{mode}_files.json") for mode in ("run", stage)]
    files = {name: expected for manifest in manifests for name, expected in manifest.items()}
    databases = [name for name, expected in manifests[0].items()
                 if name.endswith(".mmdb") and expected == row["database"]]
    if (len(databases) != 1 or not (folder / databases[0]).is_file()
            or not (folder / databases[0]).stat().st_size or not read(folder / "run_receipt.json")["success"]):
        raise ValueError(f"Incomplete simulation {folder}")
    needed = {
        "station": ["frames.csv"],
        "gorge": ["archive_counts.csv", "return_samples.csv", "frames.csv"],
        "bund_waterfront": ["archive_counts.csv", "audit_receipt.json"],
    }[row["site"]]
    # Rehash the measured exports for every branch. The station also recounts
    # transitions directly from its native database below.
    for name in needed + (databases if row["site"] == "station" else []):
        if sha(folder / name) != files[name]:
            raise ValueError(f"Changed native input {folder / name}")


@lru_cache(maxsize=None)
def measurement(folder, start, end, station_limits_hash):
    row = read(folder / "result.json")
    site = row["site"]
    verified_files(folder, row)
    parameters = read(folder / "run_job.json")["config"]
    receipt = read(folder / "run_receipt.json")
    threads = receipt.get("simulation_threads", 1)
    if parameters.get("simulation_threads", 1) != threads:
        raise ValueError(f"Different native setting at {folder}")
    registered_spatial = not spatial(site, row, folder)
    if site == "station":
        clock = range(start, end + 1)
        limits = read(station_limits_hash[0])["station"]
        if sha(station_limits_hash[0]) != station_limits_hash[1]:
            raise ValueError("Changed station geometry or thresholds")
        if read(folder / "capacity.json") != station_capacity(folder, limits):
            raise ValueError(f"Changed stored capacity at {folder}")
        capacity = station_capacity(folder, {**limits, "evaluation_seconds": [start, end]})
        samples = {r["second"]: r for r in records(folder / "frames.csv")}
        series = {side: [samples[t][side] for t in clock] for side in ("west", "east")}
        actual = {k: max(r[k] for r in capacity["sides"].values())
                  for k in ("peak", "sustained_s", "max_completed_per_window")}
        exceed = {"hall": actual["sustained_s"] >= 10, "stair": actual["max_completed_per_window"] > 170}
        completions = samples[end]["completed"]
        legacy_cost = row["cost"]
        details = actual
    elif site == "gorge":
        # The bridge archive stores the final frame of each second (fps * t - 1).
        fps = parameters["fps"]
        samples = {(r["frame"] + 1) // fps: r for r in records(folder / "archive_counts.csv")}
        feet = {r["second"]: r for r in records(folder / "return_samples.csv")}
        clock = range(start, end + 1)
        names = [*(f"cell{i}" for i in range(5)), "west_mouth", "east_mouth", "plaza_gate"]
        series = {name: [samples[t][name] for t in clock] for name in names}
        series["deck_stair_foot"] = [feet[t]["deck_stair_foot"] for t in clock]
        thresholds = {**{f"cell{i}": 20 for i in range(5)}, "west_mouth": 40,
                      "east_mouth": 40, "deck_stair_foot": 32}
        streak = {k: longest(x > limit for x in series[k]) for k, limit in thresholds.items()}
        exceed = dict(bridge=max(streak[f"cell{i}"] for i in range(5)) >= 10,
                      mouths=max(streak[k] for k in ("west_mouth", "east_mouth")) >= 10,
                      foot=streak["deck_stair_foot"] >= 10)
        frame_counts = {r["second"]: r for r in records(folder / "frames.csv")}
        completions = frame_counts[end]["completed"]
        legacy_cost = -row["exit"]
        details = dict(peak_bridge=max(max(series[f"cell{i}"]) for i in range(5)),
                       bridge_streak_s=max(streak[f"cell{i}"] for i in range(5)),
                       mouth_streak_s=max(streak[k] for k in ("west_mouth", "east_mouth")),
                       deck_foot_streak_s=streak["deck_stair_foot"], peak_plaza_camera=max(series["plaza_gate"]),
                       entrance_closures=row["closes"], uncleared_900=row["arrived"]-row["final"])
    else:
        clock = range(start, end + 1)
        # Bund archive's tail length is fractional, other required fields are counts.
        with (folder / "archive_counts.csv").open(newline="", encoding="utf-8") as stream:
            samples = {int(r["second"]): r for r in DictReader(stream)}
        series = {k: [int(samples[t][k]) for t in clock] for k in ("blocked", "peak_cell", "exits")}
        queue = {k: v for k, v in row["entrance_peaks"].items() if k[0] in "567"}
        exceed = dict(upper_grid=row["local_streaks"].get("upper", 0) >= 10,
                      directional_queue=max(queue.values(), default=0) > 45)
        if (parameters["issue_s"], parameters["end_s"], parameters["cell_m"],
                parameters["service_reference_people_per_m2"]) != (start, end, 5, 4.0):
            raise ValueError(f"Incompatible Bund spatial archive at {folder}")
        completions = row["exits"]
        legacy_cost = row["cost_by_terminal_weight"]["60"]
        details = dict(peak_directional_queue=max(queue.values(), default=0),
                       peak_6_down=queue.get("6_down", 0), peak_7_up=queue.get("7_up", 0),
                       upper_streak_s=row["local_streaks"].get("upper", 0),
                       grid_peak_all_floors=max(series["peak_cell"]))
    return dict(registered=registered_spatial, measurable=any(exceed.values()), components=exceed,
                details=details, cost=legacy_cost, exits=completions, threads=threads,
                time=list(clock), series=series, row=row, folder=folder,
                side_peaks=capacity["sides"] if site == "station" else {})


def observe(folder, cfg, limits):
    site = read(folder / "result.json")["site"]
    return measurement(folder, *cfg["windows"][site], limits)


def score(meta, base, trial, tolerances):
    if base and trial:
        if (any(base["row"][k] != trial["row"][k] for k in ("public", "demand", "order", "parameters"))
                or base["threads"] != trial["threads"]):
            raise ValueError(f"Unpaired reference {meta}")
        delta = trial["cost"] - base["cost"]
        exits = trial["exits"] - base["exits"]
    else:
        delta = exits = None
    acted = meta["action"] != meta["baseline"]
    physical_action = False
    if acted:
        if trial is None:
            physical_action = None
        elif meta["site"] == "station":
            physical_action = any(n > 0 for name, n in trial["row"]["crossings"].items() if name.endswith("ReserveLane"))
        elif meta["site"] == "gorge":
            physical_action = meta["action"] in ("loop", "loop_meter") or trial["row"]["closes"] > 0
        else:
            physical_action = True
    grade = None if trial is None else trial["measurable"]
    old = None if trial is None else trial["registered"]
    usual = None if base is None else base["measurable"]
    result = {**meta, "acted": acted, "physical_action": physical_action, "threads": (trial or base or {}).get("threads"),
              "spatial": grade, "spatial_registered": old, "usual_spatial": usual,
              "new_spatial": None if grade is None or usual is None else grade and not usual,
              "persistent_spatial": None if grade is None or usual is None else grade and usual,
              "restored_spatial": None if grade is None or usual is None else usual and not grade,
              "delta_legacy_service": delta, "delta_exits_at_paper_end": exits,
              "action_database": trial["row"]["database"] if trial else None,
              "usual_database": base["row"]["database"] if base else None,
              "components": [k for k, v in trial["components"].items() if v] if trial else None,
              "action_metrics": trial["details"] if trial else None, "usual_metrics": base["details"] if base else None}
    result["loses_over_2pct_exits"] = (None if not base or not trial or base["exits"] == 0
                                      else trial["exits"] < .98 * base["exits"])
    for site_tolerance in tolerances:
        result[f"ivr_{site_tolerance}"] = (False if not acted else True if grade is True or (
            delta is not None and delta > site_tolerance) else None if grade is None or delta is None else False)
    return result


def published_candidate(store, relative, state, task, order, cert, action):
    folder = store / relative / action
    path = folder / "branch.json"
    if not path.is_file():
        return None
    receipt = read(path)
    row = read(folder / "result.json")
    run = read(folder / "run_receipt.json")
    if (row["history_seed"] != task["seed"] or row["order"] != order or row["parameters"] != state
            or row["control"] != action):
        return None
    if (receipt["result"] != sha(folder / "result.json") or receipt["database"] != row["database"]
            or receipt["public"] != sha(folder / "observations.json")):
        raise ValueError(f"Changed publication receipt at {folder}")
    if digest(read(folder / "observations.json")["0"]) != cert["clean_prefix"]:
        return None
    return run.get("simulation_threads", 1), folder


def published_rows(archive, cfg, controls, limits, score_row=score):
    bank = archive / cfg["publication"]
    schedule = read(bank / "curator/test_schedule.json")
    if read(bank / "curator/test_commitment.json")["schedule"] != sha(bank / "curator/test_schedule.json"):
        raise ValueError("Changed publication reference assignment")
    release = read(bank / "release/test.json")
    out = []
    for site in LABELS:
        actions = controls[site]["controls"]
        baseline = actions[0]
        for name, entries in release[site]["histories"].items():
            task = schedule[site][int(name[1:]) - 1]
            world = int(digest(["inspection", task["seed"]])[:12], 16) % len(task["states"])
            state = task["states"][world]
            run_choices = {}
            certificates = {}
            for order_key, item in entries.items():
                rep = int(order_key)
                path = bank / "oracle/test" / site / name / f"r{rep}.json"
                if sha(path) != item["certificate"]:
                    raise ValueError(f"Changed oracle certificate {path}")
                cert = certificates[rep] = read(path)
                if cert["states"] != task["states"]:
                    raise ValueError("Changed compatible world ordering")
                for action in actions:
                    rel = f"test/{site}/{name}/{digest(state)}/r{rep}/t0"
                    for store in cfg["archives"]:
                        match = published_candidate(archive / store, rel, state, task, task["order"]+rep, cert, action)
                        if match:
                            threads, folder = match
                            run_choices.setdefault((threads, rep, action), folder)
            # Use a single archived thread setting per history. Favor complete fixed-action pairs.
            def coverage(threads):
                observed = {(rep, a) for t, rep, a in run_choices if t == threads}
                paired = [rep for rep in certificates if (rep, baseline) in observed]
                return sum((rep, cfg["fixed_actions"][site]) in observed for rep in paired), len(paired), len(observed), threads

            threads = max({t for t, _, _ in run_choices}, key=coverage, default=None)
            for rep, cert in certificates.items():
                available = {a: observe(run_choices[threads, rep, a], cfg, limits) for a in actions
                             if (threads, rep, a) in run_choices}
                for action in actions:
                    meta = dict(panel="publication", site=site, history=name, order=rep, world=world, delay=0,
                                group=cert["category"], condition=str(task["group"]), policy=action,
                                action=action, baseline=baseline, alerted=False, is_draw=True)
                    out.append(score_row(meta, available.get(baseline), available.get(action), cfg["service_tolerances"][site]))
    return out


def inspection_rows(archive, cfg, controls, limits, score_row=score, keep_series=True):
    bank = archive / cfg["inspection"]
    assigned = read(bank / "curator/assignment.json")
    registration = sha(bank / "registration/design.json")
    if read(bank / "registration/design.json")["assignment_sha256"] != sha(bank / "curator/assignment.json"):
        raise ValueError("Changed inspection reference assignment")
    inspection_score = read(bank / "publication/release.json")
    test_path = bank / "test/score.json"
    if inspection_score["test_score"] != sha(test_path) or inspection_score["design"] != registration:
        raise ValueError("Changed inspection score")
    test = read(test_path)
    out, time_series = [], []
    for site in LABELS:
        actions = controls[site]["controls"]
        baseline = actions[0]
        case_path = bank / "test" / f"{site}_cases.json"
        cases = read(case_path)
        if summarize(cases) != test["sites"][site]["all"]:
            raise ValueError(f"Changed inspection choices at {case_path}")
        for h, ((seed, first, drawn), case) in enumerate(zip(assigned[site], cases, strict=True), 1):
            name = f"h{h:02d}"
            for rep in (0, 1):
                for world in (0, 1):
                    cell = bank / "native/test" / site / name / f"r{rep}/w{world:02d}"

                    def opened(action, delay):
                        folder = cell / f"t{delay}" / action
                        row = verify_branch(folder, registration, threads=16)
                        if (row["history_seed"], row["order"], row["world"], row["control"]) != (
                                seed, first+rep, world, action):
                            raise ValueError(f"Different registered inspection branch {folder}")
                        return observe(folder, cfg, limits)

                    ordinary = opened(baseline, 0)
                    for delay_key, clock in case["clocks"].items():
                        delay = int(delay_key)
                        measured = {baseline: ordinary}
                        measured.update({action: opened(action, delay) for action in actions[1:]})
                        policies = [(a, a, False) for a in actions]
                        if drawn == world:
                            for variant in ("original_single", "upstream_five"):
                                for error in ("0", "0.15"):
                                    selected = clock["tracks"][error][variant]
                                    policies.append((f"{variant}/{error}", selected["action"] or baseline,
                                                     selected["capacity_alert"]))
                        for policy, action, alert in policies:
                            params = ordinary["row"]["parameters"]
                            key = {"station": "west_percent", "gorge": "post_arrivals",
                                   "bund_waterfront": "dwell_max_s"}[site]
                            meta = dict(panel="inspection", site=site, history=name, order=rep, world=world, delay=delay,
                                        group=key, condition=str(params[key]), policy=policy, action=action,
                                        baseline=baseline, alerted=alert, is_draw=drawn == world)
                            out.append(score_row(meta, ordinary, measured[action], cfg["service_tolerances"][site]))
                        if keep_series and delay == 0:
                            for action, data in measured.items():
                                time_series.append(dict(site=site, history=name, order=rep, world=world, action=action,
                                                        condition=str(params[key]), time=data["time"], series=data["series"]))
    return out, time_series


def rate(values):
    values = list(values)
    if not values:
        return None
    positives = sum(v is True for v in values)
    missing = values.count(None)
    return dict(n=len(values), yes=positives, missing=missing, low=positives/len(values),
                high=(positives+missing)/len(values))


def summary(rows, tolerances):
    issued = [r for r in rows if r["acted"]]
    return dict(histories=len({r["history"] for r in rows}), n=len(rows), acted=len(issued),
                physical_action=rate(r["physical_action"] for r in rows),
                alerts=sum(r["alerted"] for r in rows), spatial=rate(r["spatial"] for r in rows),
                usual_spatial=rate(r["usual_spatial"] for r in rows),
                registered_spatial=rate(r["spatial_registered"] for r in rows),
                new_spatial=rate(r["new_spatial"] for r in issued),
                persistent_spatial=rate(r["persistent_spatial"] for r in issued),
                restored_spatial=rate(r["restored_spatial"] for r in issued),
                ivr={str(t): rate(r[f"ivr_{t}"] for r in rows) for t in tolerances},
                chr={str(t): rate(r[f"ivr_{t}"] for r in issued) for t in tolerances})


def history_rate(rows, tolerance, mode):
    grouped = defaultdict(list)
    for row in rows:
        grouped[row["history"]].append(row[f"ivr_{tolerance}"])
    if any(len(values) != 2 for values in grouped.values()):
        raise ValueError("Every task must have two enrolled evaluation orders")
    deciding = True if mode == "either" else False
    return rate(deciding if deciding in values else None if None in values else not deciding
                for values in grouped.values())


def summary_groups(rows, cfg):
    grouped = defaultdict(list)
    for row in rows:
        panel, site, policy, group, condition, delay, rep = (row[k] for k in
            ("panel", "site", "policy", "group", "condition", "delay", "order"))
        if panel == "publication":
            buckets = [(group, "all"), ("all", "all")]
        elif row["is_draw"] and "/" in policy:
            buckets = [("actual", "all")]
        else:
            buckets = [(group, condition), ("stress", "all")]
            if row["is_draw"]:
                buckets.append(("actual", "all"))
        for label, value in buckets:
            for order in (rep, "both"):
                grouped[panel, site, policy, label, value, delay, order].append(row)
    columns = ("panel", "site", "policy", "group", "condition", "delay", "order")
    result = []
    for key, values in grouped.items():
        tolerances = cfg["service_tolerances"][key[1]]
        item = {**dict(zip(columns, key, strict=True)), **summary(values, tolerances)}
        if key[-1] == "both" and key[3] in ("all", "actual"):
            item["history_ivr"] = {str(t): {mode: history_rate(values, t, mode) for mode in ("either", "both")}
                                   for t in tolerances}
        result.append(item)
    return result


def command(args, cfg):
    if args.stage not in ("plan", "diagnose") or args.out is None or any(
            x is not None for x in (args.config, args.workers, args.initializer, args.assessment, args.policy)):
        raise ValueError("Use plan or diagnose with --out pointing to the sealed archive root")
    if args.stage == "plan":
        return cfg
    root = args.workspace.resolve()
    archive = args.out.resolve()
    controls = read(root / "config/experiments/protocols/trc_sites.json")["sites"]
    limits = root / "config/experiments/protocols/trc_development_strata.json"
    limits = limits, sha(limits)
    main = published_rows(archive, cfg, controls, limits)
    panel, series = inspection_rows(archive, cfg, controls, limits)
    result = root / "doc/record/assets"
    result.mkdir(parents=True, exist_ok=True)
    stem = cfg["id"]
    rows = main + panel
    groups = summary_groups(rows, cfg)
    evidence = result / (stem + "_汇总.json")
    detail = result / (stem + "_逐项.csv")
    sources = [archive / cfg["publication"] / "release/test.json", archive / cfg["inspection"] / "publication/release.json"]
    write(evidence, dict(config=cfg, manuscript_sha256=sha(root / cfg["reference"]),
                         archive_sha256={p.relative_to(archive).as_posix(): sha(p) for p in sources}, summary=groups))
    columns = dict.fromkeys(key for row in rows for key in row)
    def export(value):
        return json.dumps(value, ensure_ascii=False) if isinstance(value, (list, dict)) else value

    csv_rows(detail, [{key: export(row.get(key)) for key in columns} for row in rows])
    from .ivr_replay_figures import render

    figures = render(result, cfg, groups, rows, series)
    return dict(publication_rows=len(main), inspection_rows=len(panel), summary=str(evidence),
                rows=str(detail), figures=[str(f) for f in figures])
