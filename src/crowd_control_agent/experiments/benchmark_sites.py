"""Materialize physical benchmark cells independently of any recommendation algorithm."""
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from pathlib import Path
import random
import sqlite3
import sys
from types import SimpleNamespace

from crowd_control_agent.contracts import Branch, ExtendedInitialState, ObservationBundle
from crowd_control_agent.provenance import digest, exclusive, freeze, read, sha
from crowd_control_agent.simulation.bund import BundRunner
from crowd_control_agent.simulation.comparison import camera_history, gorge, rows, station
from .bund_controls import paired_gate_model, verify_neighbour


def worlds(site):
    axes = site["axes"]
    return [dict(zip(axes, values)) for values in product(*axes.values())]


def observations(frames, case, site, protocol):
    """Noise draws use only public timestamps, sensor and history, shared by every action."""
    period, delay = protocol["public_period_s"], protocol["inspection_delay_s"]
    prefix = camera_history(frames, case, period)
    if site.get("entry_counter"):
        # Cumulative admissions at the public plaza entry, excluding initial deck occupants.
        # The native archive audit reconciles these IDs and their birth floors.
        import csv
        from bisect import bisect_left
        with (frames.parent/"visitors.csv").open(newline="") as stream:
            times = sorted(int(r["birth_at"]) for r in csv.DictReader(stream) if r["initial"]=="False")
        prefix.extend([t,t+case["lag"],"plaza_admitted",bisect_left(times,t)]
                      for t in sorted({r[0] for r in prefix}))
    inspect_at = case["cut"] + delay
    observed_at = inspect_at - case["lag"]
    later, = [r for r in rows(frames) if int(r["second"]) == observed_at]
    later = [[observed_at, inspect_at, name, int(later[name])] for name in site["inspection"]]
    def release(packet, error):
        result = []
        for t, available, sensor, count in packet:
            rng = random.Random(f'{case["history_seed"]}/{t}/{sensor}')
            result.append([t, available, sensor, round(count * (1 + rng.uniform(-error, error)))])
        return result
    return {str(e): {"at_issue": release(prefix, e), "at_inspection": release(later, e)}
            for e in protocol["relative_sensor_errors"]}


def waterfront(root, storage, cfg, site, w, control, order, folder):
    split = control == "split"
    cfg.update(end_s=site["end_s"], south_od=site["south_od"], local_exits=site["north_exits"],
               activity_portals=site["activity_portals"],
               future_arrival_probability=cfg["arrival_probability"] * w["future_arrival_multiplier"],
               shifted_lower_fractions=[w["lower_share"], 1 - w["lower_share"]])
    cfg["view_durations_s"]["long"] = [18, w["dwell_max_s"]]
    cfg["model"] = str(storage/("split.mm" if split else "both.mm"))
    runner = BundRunner(SimpleNamespace(workspace=root, native_config=cfg))
    runner.worker = root/"src/crowd_control_agent/experiments/bund_event_worker.py"
    branch = Branch("shifted_long", "up_only" if split else control, order)
    outcome = runner.run(branch, ExtendedInitialState((), (), ObservationBundle(())), folder, None)
    six = verify_neighbour(folder, cfg, split)
    audit = read(folder/"audit_receipt.json")
    endpoint = audit["snapshots"][str(cfg["end_s"])]
    peaks = audit["entrance_queue_peaks"]
    return dict(database=outcome.database_sha256, demand=outcome.demand_sha256,
                physical_history=audit["history_sha256"], births=audit["births"], exits=outcome.completed_at_check,
                blocked=outcome.blocked_person_s, terminal_blocked=endpoint["blocked"],
                entrance_peaks=peaks, local_streaks=audit["longest"],
                spatial_pass=(audit["longest"].get("upper", 0) < cfg["sustained_s"] and
                              max(peaks.values(), default=0) <= site["queue_limit_per_entrance"]),
                cost_by_terminal_weight={str(weight): outcome.blocked_person_s + weight * endpoint["blocked"]
                                         for weight in site["terminal_blocked_weight_s"]},
                stair6=six, ramp7=audit["study_entries_during_control"],
                reroute_arrivals=audit["service"].get("alternative_arrivals", 0)), folder/"archive_counts.csv"


def materialize(root, storage, spec, templates, job, *, overrides=None, state=None, folder=None, gate_models=None):
    name, index, number, action = job
    site = spec["sites"][name]
    case = dict(templates[name])
    seed = site["first_history_seed"] + index
    order = site["first_order"] + index
    case.update(history_seed=seed, engine_seed=seed)
    cfg = read(root/case["model"])
    cfg[site["history_parameter"]] = site["levels"][index % len(site["levels"])]
    cfg.update(overrides or {})
    folder = folder or storage/name/f"h{index+1:02d}"/f"w{number:02d}"/action
    w = state if state is not None else worlds(site)[number]
    if name == "bund_waterfront":
        cfg.update(history_seed=seed)
        result, frames = waterfront(root, gate_models or storage, cfg, site, w, action, order, folder)
    elif name == "station":
        cfg.update(platform_stock=w["platform_stock"], pulse_duration_s=w["pulse_duration_s"])
        b = Branch(f'west{w["west_percent"]}', action, order)
        result, frames = station(root, case, cfg, b, folder, spec["public_period_s"], None)
        with sqlite3.connect((folder/"station.mmdb").as_uri()+"?mode=ro", uri=True) as db:
            stock, = db.execute("select count(*) from CurrentFloorStatesRTree f join ObjectDB o "
                                "on o.ObjectID=f.CurrentFloor where o.ObjectName in ('NorthPlatform','SouthPlatform') "
                                "and ? between FirstFrame and LastFrame", (case["cut"]-1,)).fetchone()
        if stock != w["platform_stock"]:
            raise ValueError(f"Platform stock at cutoff differs in {folder}")
        result["platform_at_issue"] = stock
    else:
        cfg["dwell_s"].update(existing=w["existing_residual_s"], new=w["new_dwell_s"])
        cfg["new_visitor_dwell"] = "new"
        b = Branch(w["arrival"]+"_existing", action, order)
        result, frames = gorge(root, case, cfg, b, folder, spec["public_period_s"], None)
    packets = observations(frames, case, site, spec)
    prefix = {key: v["at_issue"] for key, v in packets.items()}
    later = {key: v["at_inspection"] for key, v in packets.items()}
    freeze(folder/"inspection.json", later)
    freeze(folder/"observations.json", prefix)
    result.update(site=name, history=index+1, history_seed=seed, order=order, world=number,
                  parameters=w, control=action, public=digest(prefix),
                  nonzero=sum(row[-1] > 0 for row in prefix["0"]), inspection=digest(later))
    freeze(folder/"result.json", result)
    return result


def command(args):
    root = args.workspace.resolve()
    spec = read(root/"config/experiments/protocols/trc_sites.json")
    sites = spec["sites"]
    templates = {c["scene"]: c for c in read(root/spec["base_protocol"])["tasks"]}
    counts = {n: {"histories": s["histories"], "worlds": len(worlds(s)), "controls": len(s["controls"])}
              for n, s in sites.items()}
    if any(getattr(args, k) is not None for k in ("policy", "assessment", "initializer", "reference", "bank_dir")):
        raise ValueError("This preset materializes the benchmark independently of the decision method")
    if args.config and args.stage != "run":
        raise ValueError("Cell selection applies only to run")
    if args.stage == "plan":
        return {"id": spec["id"], "sites": counts, "proposed_query_budgets": spec["proposed_query_budgets"],
                "appendix_only": spec["appendix_only"]}
    if args.stage not in ("collect", "run"):
        raise ValueError("Use collect for independent histories or run for physical qualification / selected cells")
    jobs = []
    if args.config:
        selection = read(args.config)
        if set(selection) != {"site", "history", "world", "control"} or selection["site"] not in sites:
            raise ValueError("Expected site, history (1-based), world (0-based), control")
        site = sites[selection["site"]]
        i, w, action = selection["history"], selection["world"], selection["control"]
        if type(i) != int or type(w) != int or not 1 <= i <= site["histories"] or not 0 <= w < len(worlds(site)) or action not in site["controls"]:
            raise ValueError("Unregistered benchmark cell")
        jobs.append((selection["site"], i-1, w, action))
    else:
        for name, site in sites.items():
            if args.stage == "collect":
                jobs.extend((name, i, 0, site["controls"][0]) for i in range(site["histories"]))
            else:
                for w in spec["pilot_world_indices"]:
                    jobs.extend((name, 0, w % len(worlds(site)), a) for a in (site["controls"][0], site["pilot_action"]))
    workers = 2 if args.workers is None else args.workers
    if workers < 1:
        raise ValueError("Positive worker count required")
    storage = (args.out or root/"artifacts/unified").resolve()/spec["id"]
    sys.path.insert(0, str(root/"scripts"))
    from crowd_control_agent.orchestration.native_identity import native_identity
    with exclusive(storage):
        native = native_identity(root, {"tasks": [templates[n] for n in sites]})
        extra = [Path(__file__), *(root/"src/crowd_control_agent/experiments").glob("bund_*worker.py"),
                 root/"src/crowd_control_agent/experiments/bund_controls.py"]
        freeze(storage/"registration.json", {"protocol": spec, "native": native,
                "sources": {p.name: sha(p) for p in extra}})
        cfg = read(root/templates["bund_waterfront"]["model"])
        for path, restrict in [("split.mm", True), ("both.mm", False)]:
            if not (storage/path).exists():
                paired_gate_model(root/cfg["model"], storage/path, cfg["issue_s"], cfg["issue_s"]+cfg["control_s"], restrict=restrict)
        freeze(storage/"gate_models.json", {n: sha(storage/n) for n in ("both.mm", "split.mm")})
        with ThreadPoolExecutor(workers) as pool:
            panel = list(pool.map(lambda job: materialize(root, storage, spec, templates, job), jobs))
        for name, site in sites.items():
            group = [r for r in panel if r["site"] == name]
            for h in {r["history"] for r in group}:
                matched = [r for r in group if r["history"] == h]
                if len({r["public"] for r in matched}) != 1 or not matched[0]["nonzero"]:
                    raise ValueError(f"{name} history {h} lacks a common nonempty observation")
                for n in {r["world"] for r in matched}:
                    if len({r["demand"] for r in matched if r["world"] == n}) != 1:
                        raise ValueError("Unpaired visitors across controls")
            if args.stage == "collect" and len({r["public"] for r in group}) != len(group):
                raise ValueError(f"Duplicate released histories at {name}")
        if not args.config:
            freeze(storage/(args.stage+".json"), panel)
        else:
            row, = panel
            site_name = row["site"]
            anchor = storage/site_name/f'h{row["history"]:02d}'/"w00"/sites[site_name]["controls"][0]/"result.json"
            if not anchor.is_file():
                materialize(root, storage, spec, templates, (site_name, row["history"]-1, 0, sites[site_name]["controls"][0]))
            if row["public"] != read(anchor)["public"]:
                raise ValueError("Selected cell is incompatible with the released decision history")
        return {"storage": str(storage), "verified_cells": len(panel), "sites": counts}
