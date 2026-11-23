"""Independently score the two registered Paper B mechanisms on post-decision native futures."""
import argparse
import csv
import hashlib
import json
import sqlite3
import struct
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

from build_paper_b_residual_bank import publish
from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT, sha
from run_paper_b_residual_validation import NativeBank
from score_paper_b_residual_validation import require, verify_files, verify_hash


CONFIG = ROOT / "config/paper_b_branch_family_validation.json"


def minimizers(values):
    if not values:
        return []
    floor = min(values.values())
    return [key for key, value in values.items() if value == floor]


def gap(values):
    ordered = sorted(values.values())
    return ordered[1]-ordered[0] if len(ordered)>1 else None


def assess_worlds(cells, family, actions, limit, tolerance):
    """Assess an equally weighted pair; preserve exact ties and separate queue/service gates."""
    require(len(cells) == 2 and len(actions) == len(set(actions)) == 3 and actions[0] == "baseline",
            "Expected two worlds, a baseline and two distinct alternatives")
    local_safe, acceptable, optima, regret, delta = {}, {}, {}, {}, {}
    for world, matrix in cells.items():
        require(set(matrix) == set(actions), f"Incomplete native action grid in {world}")
        delta[world] = {a: matrix[a]["total_J"] - matrix["baseline"]["total_J"] for a in actions}
        safe = [a for a in actions if max(matrix[a]["peaks"]) <= limit]
        local_safe[world] = safe
        acceptable[world] = [a for a in safe if delta[world][a] <= tolerance]
        safe_costs = {a:matrix[a]["total_J"] for a in safe}
        optima[world] = minimizers(safe_costs)
        regret[world] = {a:matrix[a]["total_J"] - min(safe_costs.values()) for a in safe}
    common = [a for a in actions if all(a in allowed for allowed in acceptable.values())]
    common_safe = [a for a in actions if all(a in allowed for allowed in local_safe.values())]
    mean_cost = {a:mean(matrix[a]["total_J"] for matrix in cells.values()) for a in common}
    worst_regret = {a:max(values[a] for values in regret.values()) for a in common}
    mean_best, robust_best = minimizers(mean_cost), minimizers(worst_regret)
    all_feasible = len(common) == len(actions)
    local_winners = [o[0] for o in optima.values() if len(o) == 1]
    separate_local = len(set(local_winners)) == 2
    unique_split = len(robust_best) == len(mean_best) == 1 and robust_best != mean_best
    compromise = (unique_split and separate_local and robust_best[0] not in local_winners)
    menu_intersection_empty = (all(local_safe.values()) and not common_safe
                               and all(acceptable.values()) and not common)
    require(family in ("blind_cohort", "regret_compromise"), "Unknown mechanism")
    signature = bool(menu_intersection_empty if family == "blind_cohort" else all_feasible and compromise)
    return dict(signature=signature, queue_feasible=local_safe, acceptable=acceptable,
                all_three_acceptable=all_feasible, common_safe=common_safe, common_acceptable=common,
                any_world_has_no_queue_feasible_action=not all(local_safe.values()),
                queue_feasible_optima=optima, distinct_strict_local_optima=separate_local,
                paired_delta_J=delta, local_regret=regret, equal_weight_mean_cost=mean_cost,
                equal_weight_mean_minimizers=mean_best, worst_regret=worst_regret,
                mean_runner_up_gap=gap(mean_cost), minimax_runner_up_gap=gap(worst_regret),
                minimax_regret_minimizers=robust_best, strict_mean_minimax_split=unique_split,
                strict_compromise_wins_neither=compromise)


def verify_frames(path, cfg, action, limit, terminal, family):
    with path.open(encoding="utf8", newline="") as stream:
        frames = [{k:int(v) for k,v in r.items()} for r in csv.DictReader(stream)]
    issue, horizon = cfg["cutoff_s"], cfg["evaluation_s"]
    require([r["second"] for r in frames] == list(range(issue, issue+horizon+1)), f"Missing native frame in {path}")
    limits = cfg["admission_capacity_per_s"][action]
    peaks, first, duration = [0, 0], [None, None], [0, 0]
    prev, integral, end_pending = None, 0, 0
    arrivals=hashlib.sha256()
    for row in frames:
        require(min(row[k] for k in ("active","approaching","walking","q_a","q_b")) >= 0 and
                row["active"] > 5000, f"Invalid population or state count in {path}")
        requests = [row["requests_"+s] for s in ("a","b")]
        arrivals.update(struct.pack("<iii",row["second"],*requests))
        admitted = [row["admitted_"+s] for s in ("a","b")]
        exits = [row["completed_"+s] for s in ("a","b")]
        queue = [row["q_"+s] for s in ("a","b")]
        require(all(0 <= exits[i] <= admitted[i] <= requests[i]-queue[i] for i in (0,1))
                and sum(requests)-sum(queue)-sum(admitted)==row["approaching"]
                and sum(admitted)-sum(exits)==row["walking"], f"Request ledger imbalance in {path}")
        dt = row["second"]-issue
        created = cfg["grid_rows"]*cfg["grid_columns"]
        if family == "blind_cohort":
            created += 2 * cfg["external_people_per_direction_per_s"] * min(dt,cfg["external_arrival_window_s"])
        require(created == row["active"]+sum(exits), f"Birth/exit conservation failed in {path}")
        if prev is not None:
            actual_limits = [row["service_limit_"+s] for s in ("a","b")]
            require(actual_limits == limits, f"Unregistered quota in {path} at {dt}")
            for i, side in enumerate(("a","b")):
                served = admitted[i]-prev["admitted_"+side]
                available = prev["q_"+side]
                if family == "regret_compromise":
                    available += requests[i]-prev["requests_"+side]
                require(served == min(available,limits[i]) and requests[i]>=prev["requests_"+side]
                        and exits[i]>=prev["completed_"+side], f"Invalid admission or cumulative count in {path}")
                peaks[i] = max(peaks[i], queue[i])
                if queue[i] > limit:
                    first[i] = first[i] if first[i] is not None else dt
                    duration[i] += 1
            end_pending = sum(queue)+row["approaching"]+row["walking"]
            integral += end_pending
        prev = row
    return dict(burden=integral, pending_at_end=end_pending, total_J=integral+terminal*end_pending,
                peaks=peaks, first_violation_s=first, seconds_above=duration,
                minimum_ledger_population=min(r["active"] for r in frames),
                final_active=prev["active"], final_requests=requests, final_completed=exits,
                terminal_queue=queue, applied_limit=limits, demand_trace_sha256=arrivals.hexdigest())


def verify_native(row, packet, physical, limit, terminal, family):
    frames, database = Path(row["frames"]), Path(row["database"])
    require(frames.name == "frames.csv" and database.name=="result.mmdb" and frames.parent == database.parent,
            "Reference files do not belong to the same native branch")
    verify_hash(frames, row["frames_sha256"])
    verify_hash(database, row["database_sha256"])
    branch = frames.parent
    require(branch.name == row["action"] and branch.parent.name==row["world"], "Native branch identity mismatch")
    exp = branch.parent.parent
    cfg = load(exp/"effective_config.json")
    require(cfg["seed"]==row["history_seed"] and cfg["postcutoff_order_seed"]==row["order_seed"]
            and cfg["cutoff_s"]==packet["issue"] and cfg["queue_limit_per_direction_people"]==limit,
            "Native seeds, issue time or threshold differ from registration")
    fixed = lambda data:{k:v for k,v in data.items() if k not in ("seed","postcutoff_order_seed")}
    require(fixed(cfg)==fixed(physical), "Reference mechanism, action or horizon changed")
    result = verify_frames(frames,cfg,row["action"],limit,terminal,family)
    with sqlite3.connect(database.resolve().as_uri()+"?mode=ro",uri=True) as connection:
        frames_in_db, left, right, minimum = connection.execute(
            "SELECT COUNT(*),MIN(FrameNumber),MAX(FrameNumber),MIN(PopulationCount) FROM Population").fetchone()
    end = cfg["cutoff_s"] + cfg["evaluation_s"]
    require((frames_in_db,left,right)==(end,0,end-1) and minimum > 5000, "Native population/time gate failed")
    replay = load(exp/"replay_verification.json")
    matched = [r for r in replay["branches"] if (exp/r["replay"]).resolve() == (branch/"replay.mm").resolve()]
    require(replay["success"] and len(matched)==1 and matched[0]["connected"] and
            matched[0]["public_archive_sha256"]==row["history_sha256"]==packet["history"],
            "Native futures do not reproduce the released public history")
    receipt = load(branch/"native.json")
    require(receipt["success"] and receipt["final_second"]==end and
            receipt["completions"]==result["final_completed"] and
            receipt["births"]==result["final_active"]+sum(result["final_completed"]), "Native completion audit failed")
    require((result["burden"],result["pending_at_end"],result["peaks"]) ==
            (row["J"],row["pending_at_end"],row["peaks"]), "Recalculated native outcomes disagree with published cells")
    require(result["minimum_ledger_population"]==receipt["min_active"], "Native ledger population readback mismatch")
    require(min(result["minimum_ledger_population"],minimum)==row["minimum_population"] and
            receipt["full_history_sha256"]==row["full_history_sha256"], "Published population floor or history changed")
    result.update(minimum_database_population=minimum, frames_in_database=frames_in_db,
                  database_sha256=row["database_sha256"], frames_sha256=row["frames_sha256"],
                  public_history_sha256=row["history_sha256"], full_history_sha256=receipt["full_history_sha256"])
    if family == "blind_cohort":
        ledger_path = Path(row["cohort_ledger"])
        require(ledger_path == branch/"cohort_ids.json","Wrong blind-cohort ledger")
        verify_hash(ledger_path,row["cohort_sha256"])
        ledger,setup = load(ledger_path),load(exp/"cohort.json")
        people = ledger["agents"]
        require(ledger["destination"]==setup["destination"][row["world"]]
                and len(people)==cfg["internal_request_window_s"]*setup["hidden_rate"]
                and len({aid for aid,_,_ in people})==len(people)
                and all(abs(x)>setup["camera_half_width_m"] for _,x,_ in people),
                "Hidden group is not the nominated set outside the observed camera strip")
        result["hidden_cohort"] = dict(people=len(people), destination=ledger["destination"],
            booked_source_sha256=ledger["booked_source_sha256"],
            members_sha256=hashlib.sha256(json.dumps(people,separators=(",",":")).encode("utf8")).hexdigest())
    return result


def reference_plan(registered):
    if "reference_events" in registered:
        return registered["reference_events"]
    result = {}
    for e,r in registered["events"].items():
        role = registered.get("public_history_role",{}).get(e,"new")
        result[e] = dict(role="new" if role=="new_history" else role,history_seed=r["history_seed"],
                         order_seeds=r["orders"] if "orders" in r else r["order_seeds"])
    return result


def contrast(decisions, family, oracle):
    methods={r["method"]:r["decision"] for r in decisions}
    primary, average = methods["residual"],methods["mean"]
    if family=="blind_cohort":
        correct = primary["status"]=="no_common" and not primary["menu"] and primary["action"] is None
    else:
        correct = (primary["status"]=="ranked" and set(primary["menu"])==set(oracle["common_acceptable"])
            and oracle["minimax_regret_minimizers"]==[primary["action"]]
            and oracle["equal_weight_mean_minimizers"]==[average["action"]])
    return dict(reference_signature=oracle["signature"], mean_action=average["action"], residual_action=primary["action"],
        residual_status=primary["status"], issued_actions_differ=average["action"]!=primary["action"],
        mechanism_and_signed_decisions_match=bool(oracle["signature"] and correct))


def score_policy(row, family, oracle, cells, limit, tolerance):
    decision = row["decision"]
    issued = decision["action"]
    executed = issued if issued is not None else "baseline"
    outcomes = {}
    for world, matrix in cells.items():
        require(executed in matrix, f"Unknown executable policy {executed}")
        c = matrix[executed]
        delta = oracle["paired_delta_J"][world][executed]
        violation = max(c["peaks"]) > limit
        service_harm = delta > tolerance
        outcomes[world] = dict(executed=executed, total_J=c["total_J"], paired_delta_J=delta,
            peaks=c["peaks"], burden=c["burden"], pending=c["pending_at_end"], queue_violation=violation,
            material_service_harm=service_harm, harmful=violation or service_harm,
            regret_if_queue_feasible=oracle["local_regret"][world].get(executed),
            avoidable_queue_violation=violation and bool(oracle["queue_feasible"][world]))
    menu = set(decision["menu"])
    require(menu <= set(matrix), "Signed menu contains an unknown action")
    if issued is not None:
        require(issued in menu, "Issued action outside signed menu")
    common = set(oracle["common_acceptable"])
    if family == "blind_cohort":
        expected = (decision["status"]=="no_common" and issued is None and not menu and not decision["conditions"])
    else:
        expected = decision["status"]=="ranked" and menu==common and oracle["minimax_regret_minimizers"]==[issued]
    return dict(status=decision["status"], issued=issued, executed=executed, menu=decision["menu"],
        matched_work_worlds=row.get("worlds",[]), observation_distance=row.get("source_distance"),
        target_signature_detected=expected if oracle["signature"] else None,
        matches_mean_winner=oracle["equal_weight_mean_minimizers"]==[issued],
        matches_minimax_winner=oracle["minimax_regret_minimizers"]==[issued],
        declared_menu_false_accept=sorted(menu-common), missed_common_actions=sorted(common-menu),
        direct_new=issued is not None and issued!="baseline", direct_keep=issued=="baseline",
        conditional_fallback=issued is None and bool(decision["conditions"]), outcomes=outcomes,
        cost=row["cost"])


def summarize_policies(runs, decisions, family, limit, tolerance):
    """Equal weights for histories, then paired orders, then worlds. Report raw counts separately."""
    detailed, grouped = [], defaultdict(list)
    for r in decisions:
        event = r["event"]
        per_order = []
        for order, block in runs[event].items():
            result = score_policy(r,family,block["oracle"],block["cells"],limit,tolerance)
            detailed.append(dict(event=event, order_seed=order, method=r["method"], budget=r["budget_name"], **result))
            per_order.append(result)
        grouped[r["budget_name"],r["method"]].append(per_order)
    summary = {}
    for (budget,method), histories in grouped.items():
        all_calls = [calls for group in histories for calls in group]
        all_rows = [v for p in all_calls for v in p["outcomes"].values()]
        selected = [v for p in all_calls if p["direct_new"] for v in p["outcomes"].values()]
        defaults = [v for p in all_calls if p["issued"] is None for v in p["outcomes"].values()]
        def weighted(groups,key):
            return mean(mean(mean(v[key] for v in p["outcomes"].values()) for p in g) for g in groups) if groups else None
        directs = [g for g in histories if g[0]["direct_new"]]
        summary.setdefault(budget,{})[method] = dict(histories=len(histories), paired_orders=len(all_calls),
            reference_realizations=len(all_rows), signatures_evaluable=sum(p["target_signature_detected"] is not None for p in all_calls),
            signatures_correct=sum(p["target_signature_detected"] is True for p in all_calls),
            direct_new_histories=len(directs), direct_keep_histories=sum(g[0]["direct_keep"] for g in histories),
            default_histories=sum(g[0]["issued"] is None for g in histories),
            issued_status_counts=dict(Counter(g[0]["status"] for g in histories)),
            harmful_recommended=sum(v["harmful"] for v in selected), recommended_realizations=len(selected),
            harmful_rate_given_new=weighted(directs,"harmful"), harmful_all=sum(v["harmful"] for v in all_rows),
            harmful_all_rate=weighted(histories,"harmful"), harmful_when_default=sum(v["harmful"] for v in defaults),
            queue_violations_all=sum(v["queue_violation"] for v in all_rows),
            material_service_harm_all=sum(v["material_service_harm"] for v in all_rows),
            mean_executed_delta_J=weighted(histories,"paired_delta_J"),
            total_search_calls=sum(g[0]["cost"]["search"] for g in histories),
            total_confirmation_calls=sum(g[0]["cost"]["confirmation"] for g in histories))
    return detailed,summary


def score(directory, family, config=CONFIG):
    # The first reads are public and signed. Keep the reference unopened until all decision checks succeed.
    seal_path = directory/"decision_seal.json"
    seal = load(seal_path)
    verify_hash(directory/"decisions.json",seal["decisions"])
    verify_hash(directory/"public.json",seal["public"])
    verify_files(ROOT,seal["inputs"])
    verify_files(directory,seal["outputs"])
    study = load(config)
    parent = load(ROOT/study["parent_preset"])
    limit = parent["risk"]["queue_limit_people"]
    terminal, tolerance = parent["loss"]["terminal_pending_s"], parent["loss"]["material_person_s"]
    design = load(directory/"design.json")
    plan = reference_plan(load(directory/"study.json"))
    normalized=directory/"reference_events.json"
    if normalized.is_file():
        doc=load(normalized)
        require(doc["study_sha256"]==sha(directory/"study.json") and doc["reference_events"]==plan,
                "Normalized reference plan differs from the original signed registration")
    required={p.resolve().relative_to(ROOT).as_posix() for p in
              (config,ROOT/study["parent_preset"],directory/"study.json",directory/"design.json",
               directory/"public.json",directory/"search.json",directory/"confirmation.json")}
    require(required <= set(seal["inputs"]), "A policy or study registration is outside the decision freeze")
    physical, actions = design["physical_config"], design["actions"]
    require(physical["queue_limit_per_direction_people"]==limit, "Working risk threshold differs from score threshold")
    worlds = list(design["worlds"])
    require(len(worlds)==2 and len(actions)==3, "Incomplete family design")
    packets = load(directory/"public.json")
    require(set(plan)==set(packets), "Reference history registration and public packets differ")
    require(all(p["available_at"] <= p["issue"] for p in packets.values()), "Unsigned late public information")
    for e,p in packets.items():
        verify_hash(Path(p["public_positions"]),p["public_positions_sha256"])
        require(plan[e]["role"] in ("anchor","new") and
                ((plan[e]["history_seed"]==physical["seed"])==(plan[e]["role"]=="anchor")),
                "New history reuses the work history seed or anchor has a different seed")
    if family == "blind_cohort":
        rates = [tuple(v["rates"]) for v in design["worlds"].values()]
        require(len(set(rates))==1 and all(tuple(p["booked"])==rates[0] for p in packets.values()),
                "Hidden destinations must have identical booked rates")
    decisions = load(directory/"decisions.json")
    budgets = {b["name"]:b for b in parent["budgets"]}
    banks={phase:NativeBank(directory,phase,design,terminal) for phase in ("search","confirmation")}
    expected = {(e,b,m) for e in packets for m in study["decision_methods"] for b in budgets}
    keys = [(r["event"],r["budget_name"],r["method"]) for r in decisions]
    require(len(keys)==len(expected) and set(keys)==expected, "Missing, duplicate or extra signed policy")
    for r in decisions:
        cost, budget=r["cost"],budgets[r["budget_name"]]
        require(all(type(cost[k]) is int and cost[k]>=0 for k in ("search","confirmation","total"))
                and cost["search"]+cost["confirmation"]==cost["total"] <= budget["search"]+budget["confirmation"],
                "Policy uses more than its registered budget")
        single_stage=r["method"] in ("rule","visible_count_rule","point","mean","blackbox")
        phase_limits={"search":budget["search"]+budget["confirmation"],"confirmation":0} if single_stage else budget
        require(all(cost[p] <= phase_limits[p] for p in banks), "Policy crossed its registered stage budget")
        signed=r["decision"]
        controls=[signed] if signed["action"] is not None else []
        for item in controls+signed["conditions"]:
            action=item["action"]
            require(action in actions and item["controls"]["rate_people_per_s"]==physical["admission_capacity_per_s"][action]
                    and item["controls"]["applies_for_s"]==physical["evaluation_s"], "Signed intervention does not match native action")
        require(r["trace"] in seal["outputs"], "Unsigned policy query trace")
        trace=load(directory/r["trace"])
        for phase,key in (("search","seed"),("confirmation","replicate")):
            sampled=trace[phase]["trace"]
            require(len(sampled)==cost[phase]==trace[phase]["used"] and
                    len({(x["world"],x["action"],x[key]) for x in sampled})==len(sampled),
                    "Repeated or miscounted policy query")
            for x in sampled:
                receipt=banks[phase].query(x["world"],x["action"],x[key])
                require(receipt["J"]==x["J"] and receipt["g"]==x["g"], "Signed query and native receipt differ")
                if r["method"]=="residual" and phase=="search":
                    baseline=banks[phase].query(x["world"],actions[0],x[key])
                    require(x["dJ"]==x["J"]-baseline["J"] and
                            abs(x["residual_dJ"]-(x["dJ"]-x["coarse_dJ"])) < 1e-7 and
                            all(abs(z-(g-c)) < 1e-7 for z,g,c in zip(x["residual_g"],x["g"],x["coarse_g"],strict=True)),
                            "Micro-minus-physics correction does not match native paired outcomes")

    reference = load(directory/"reference.json")
    require(reference["decision_sha256"]==sha(seal_path), "Reference points to a different decision freeze")
    source_orders = set(design["search_seeds"]) | set(design["confirmation_seeds"])
    grouped = defaultdict(lambda:defaultdict(dict))
    event_seeds = defaultdict(set)
    native_paths = set()
    for row in reference["rows"]:
        event, order, world, action = (row[k] for k in ("event","order_seed","world","action"))
        require(event in packets and world in worlds and action in actions and order not in source_orders,
                "Unknown reference cell or overlap with work orders")
        require(row["history_seed"]==plan[event]["history_seed"] and order in plan[event]["order_seeds"],
                "Unregistered reference seed")
        event_seeds[event].add(row["history_seed"])
        matrix = grouped[event][order].setdefault(world,{})
        db = Path(row["database"]).resolve()
        require(action not in matrix and db not in native_paths, "A native branch was counted twice")
        require(db.stat().st_mtime_ns >= seal_path.stat().st_mtime_ns, "Reference database predates issued decisions")
        native_paths.add(db)
        matrix[action] = verify_native(row, packets[event], physical,limit,terminal,family)

    require(set(grouped)==set(packets), "Missing reference history")
    require(all(len(s)==1 for s in event_seeds.values()) and
            len(set.union(*event_seeds.values()))==len(packets), "Reference history seeds are repeated or mixed")
    runs, history_stats = {}, {}
    for e, orders in grouped.items():
        require(set(orders)==set(plan[e]["order_seeds"]), "Missing registered reference paired order")
        blocks = {}
        for order,cells in orders.items():
            require(set(cells)==set(worlds) and all(set(v)==set(actions) for v in cells.values()),
                    "Reference order is missing a matched future or action")
            all_cells=[c for v in cells.values() for c in v.values()]
            require(all(len({c["demand_trace_sha256"] for c in v.values()})==1 for v in cells.values()),
                    "Actions were exposed to different directional demand in the same world and order")
            require(len({c["full_history_sha256"] for c in all_cells})==1,
                    "Counterfactual action or destination has changed the predecision trajectory")
            if family == "blind_cohort":
                cohorts = [c["hidden_cohort"] for c in all_cells]
                require(len({(g["members_sha256"],g["booked_source_sha256"]) for g in cohorts})==1 and
                        len({g["destination"] for g in cohorts})==2,
                        "Hidden destinations vary without matching individual cohorts")
            oracle=assess_worlds(cells,family,actions,limit,tolerance)
            issued = {b:[r for r in decisions if r["event"]==e and r["budget_name"]==b] for b in budgets}
            blocks[order] = dict(cells=cells,oracle=oracle,signed_contrast={
                b:contrast(rows,family,oracle) for b,rows in issued.items()})
        runs[e] = blocks
        # A replicate-sensitive outcome is visible in the per-order entries even when the mean response is stable.
        avg = {w:{a:dict(total_J=mean(v[w][a]["total_J"] for v in orders.values()),
                            peaks=[mean(v[w][a]["peaks"][i] for v in orders.values()) for i in (0,1)])
                    for a in actions} for w in worlds}
        cell_oracle=assess_worlds(avg,family,actions,limit,tolerance)
        history_stats[e] = dict(role=plan[e]["role"],paired_orders=list(orders),history_seed=next(iter(event_seeds[e])),
            individual_signatures=sum(b["oracle"]["signature"] for b in blocks.values()),
            cell_mean_oracle=cell_oracle,signed_contrast_at_cell_means={
                b:contrast(rows,family,cell_oracle) for b,rows in issued.items()})
    detailed,method_summary = summarize_policies(runs,decisions,family,limit,tolerance)
    by_role = {}
    for role in sorted({p["role"] for p in plan.values()}):
        subset=[r for r in decisions if plan[r["event"]]["role"]==role]
        _,by_role[role]=summarize_policies(runs,subset,family,limit,tolerance)
    native_cells = [r for b in runs.values() for o in b.values() for matrix in o["cells"].values() for r in matrix.values()]
    output = dict(family=family,decision_seal_sha256=sha(seal_path),reference_sha256=sha(directory/"reference.json"),
        evaluator_sha256=sha(Path(__file__)),histories=history_stats, native_runs=len(native_cells),
        distinct_public_histories=len({p["history"] for p in packets.values()}),
        minimum_population=min(min(c["minimum_ledger_population"],c["minimum_database_population"]) for c in native_cells),
        native_outcomes={e:{str(seed):v for seed,v in orders.items()} for e,orders in runs.items()},
        methods_by_history_role=by_role,methods_all_including_anchors=method_summary,decisions=detailed)
    publish(directory/"independent_scores.json",output)
    return output


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config",type=Path,default=CONFIG)
    parser.add_argument("--family",choices=["blind_cohort","regret_compromise"])
    parser.add_argument("--directory",type=Path)
    args = parser.parse_args()
    registered = load(args.config)["families"]
    if args.directory and not args.family:
        parser.error("--directory needs --family")
    for name in ([args.family] if args.family else registered):
        folder=args.directory or ROOT/registered[name]
        out = score(folder,name,args.config)
        print(f"{name}: {len(out['histories'])} histories, {out['native_runs']} native branches, minimum {out['minimum_population']}")
