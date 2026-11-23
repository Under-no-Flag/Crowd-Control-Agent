"""Score signed Paper B policies on prospective and historical transfer futures.

The design supplies two equally weighted futures per independent decision history.
Read working-library data only to verify fingerprints. Conditional policies cannot
use private world labels as a field observation. Retain the incumbent on fallback.
"""
import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT, dump, sha
from run_paper_b_residual_reference import CONFIG, make_native_config


def require(value, message):
    if not value:
        raise ValueError(message)


def verify_hash(path, fingerprint):
    require(sha(path) == fingerprint, f"Fingerprint changed: {path}")


def verify_files(root, ids):
    root = root.resolve()
    for name, fingerprint in ids.items():
        path = (root/name).resolve()
        require(path.is_relative_to(root), f"Fingerprint path outside {root}: {name}")
        verify_hash(path, fingerprint)


def verified_design(out, bank, spec, config):
    seal = load(out/"decision_seal.json")
    for key, name in (("decisions","decisions.json"), ("design","design_seal.json"),
                      ("public","public.json"), ("physical","physical.json")):
        verify_hash(out/name, seal[key])
    verify_files(ROOT, seal["inputs"])
    verify_files(out, seal["traces"])
    design = load(out/"design_seal.json")
    verify_hash(config, design["config_sha256"])
    verify_hash(bank/"design.json", design["bank_design"])
    verify_files(ROOT/"scripts", design["native_sources"])
    verify_hash(ROOT/"scripts/run_paper_b_residual_reference.py", design["reference_generator"])
    packets = load(out/"public.json")
    require(set(packets) == {e["id"] for e in spec["prospective"]}, "Prospective packet panel differs from design")
    for e in spec["prospective"]:
        p = packets[e["id"]]
        require(p["available_at"] <= p["issue"] and (p["booked"], p["total"]) == (e["booked"], e["total"]),
                f"Delayed or inconsistent prospective packet for {e['id']}")
    return packets, seal


def verified_prospective(out, spec, bank, packets):
    stored = load(out/"reference.json")
    require(set(stored) == set(packets), "Missing or extra prospective reference histories")
    base = load(bank/"design.json")["physical_config"]
    for event in spec["prospective"]:
        h = event["id"]
        directory = Path(spec["native_root"])/"reference"/h
        cfg = make_native_config(base, event, "reference")
        require(load(directory/"effective_config.json") == cfg, f"Reference config changed on {h}")
        replay = load(directory/"replay_verification.json")
        require(replay["success"] and len(replay["branches"]) == 2*len(base["admission_capacity_per_s"])
                and all(r["connected"] and r["public_archive_sha256"] == packets[h]["history"]
                        for r in replay["branches"]), f"Reference worlds do not share the published history for {h}")
        require(set(stored[h])==set(cfg["world_requests_per_s"]), f"Unexpected futures for {h}")
        for w, rates in cfg["world_requests_per_s"].items():
            require(set(stored[h][w])==set(cfg["admission_capacity_per_s"]), f"Incomplete action grid for {h}")
            for a, capacity in cfg["admission_capacity_per_s"].items():
                branch = directory/w/a
                c = stored[h][w][a]
                verify_hash(branch/"result.mmdb",c["database_sha256"])
                verify_hash(branch/"frames.csv",c["frames_sha256"])
                require(c["rates"]==rates, f"Different request schedule for {branch}")
                # Separate reader from the generator: use the state identity
                # for integrated burden and reconcile with cumulative counts.
                c.update(read_fresh_cell(branch/"frames.csv",c,cfg,capacity,spec["risk"]["queue_limit_people"]))
    return stored


def read_fresh_cell(path, expected, cfg, capacity, limit):
    with path.open(newline="") as f:
        rows = list(csv.DictReader(f))
    require([int(r["second"]) for r in rows] == list(range(cfg["cutoff_s"], cfg["cutoff_s"]+cfg["evaluation_s"]+1)),
            f"Frame time gap in {path}")
    minimum = min(int(r["active"]) for r in rows)
    require(minimum > 5000 and minimum == expected["minimum_population"], f"Invalid population in {path}")
    peaks, first, duration = [0,0], [None,None], [0,0]
    J = 0
    for dt, r in enumerate(rows[1:], 1):
        pending = sum(int(r[k]) for k in ("q_a","q_b","approaching","walking"))
        balance = sum(int(r["requests_"+side])-int(r["completed_"+side]) for side in ("a","b"))
        require(pending==balance, f"Request loss in {path} at {dt}")
        require([int(r["service_limit_a"]), int(r["service_limit_b"])] == capacity, f"Quota mismatch in {path}")
        J += pending
        for j,side in enumerate(("a","b")):
            q = int(r["q_"+side])
            peaks[j] = max(peaks[j],q)
            if q > limit:
                if first[j] is None:
                    first[j] = dt
                duration[j] += 1
    require((peaks,J,pending)==(expected["peaks"],expected["J"],expected["pending_at_end"]),
            f"Independent score differs from reference at {path}")
    return {"first_violation_s":first, "seconds_above":duration}


def verified_transfer(t10):
    audit = load(t10/"audit.json")
    verify_hash(t10/"reference.json", audit["outputs"]["reference"])
    verify_hash(t10/"events.json", load(t10/"seal.json")["design"])
    verify_files(t10/"public/evaluation", load(t10/"evaluation_seal.json")["packets"])
    truth = load(t10/"reference.json")
    levels = {e["id"]: e["level"] for e in load(t10/"events.json") if e["split"] == "evaluation"}
    require(set(levels) == set(truth) and len(truth) == 36, "T10 retained evaluation panel is incomplete")
    return truth, levels


def long_reference(t10):
    verify_hash(t10/"window_cells.json", load(t10/"clearance_audit.json")["outputs"]["window_cells"])
    verify_hash(t10/"completion_cells.json", load(t10/"completion_audit.json")["cells"])
    by_time = {}
    def add(t, event, w, a, cell):
        cells = by_time.setdefault(t, {}).setdefault(event, {}).setdefault(w, {})
        require(a not in cells, "Duplicate time-window reference cell")
        cells[a] = cell
    for r in load(t10/"window_cells.json"):
        add(r["t"],r["event"],r["world"],r["action"],dict(J=r["loss"],pending_at_end=r["pending"],
            peaks=[r["peak"]], violation=r["violation"]))
    for r in load(t10/"completion_cells.json"):
        # At 900s the archived scalar is a cumulative violation flag, not a
        # per-side peak. No artificial peak magnitude is imputed.
        add(900,r["event"],r["world"],r["action"],dict(J=r["J"],pending_at_end=r["pending_end"],
            violation=r["violation"]))
    return by_time


def score_event(row, truth, limit, tolerance, terminal):
    require(set(truth) == {"low", "high"}, "The design requires two equiprobable reference futures")
    actions = tuple(truth["low"])
    require("baseline" in actions and set(actions) == set(truth["high"]), "Incomplete matched action grid")
    decision = row["decision"]
    action = decision["action"]
    if action is not None:
        require(action in actions, f"Unknown issued action {action}")
    menu = set(decision["menu"])
    require(menu <= set(actions), "Unrecognized action in published menu")
    conditions = decision.get("conditions", [])
    conditional = action is None and (bool(conditions) or "conditional" in decision["status"].lower())
    executed = action or "baseline"
    outcomes = {}
    action_truth = {a: {} for a in actions}
    for w, cells in truth.items():
        totals, unsafe = {}, {}
        for a,c in cells.items():
            if "minimum_population" in c:
                require(c["minimum_population"] > 5000, "Reference population is below the research requirement")
            require(c["pending_at_end"] >= 0 and c["J"] >= 0, "Invalid service accounting")
            totals[a] = c["J"] + terminal*c["pending_at_end"]
            if "peaks" in c:
                unsafe[a] = max(c["peaks"]) > limit
                require("violation" not in c or bool(c["violation"]) == unsafe[a], "Peak disagrees with fixed limit")
            else:
                unsafe[a] = c["violation"]
        safe = [a for a in actions if not unsafe[a]]
        feasible = [a for a in safe if totals[a]-totals["baseline"] <= tolerance]
        for a in actions:
            action_truth[a][w] = dict(violation=unsafe[a],delta_J=totals[a]-totals["baseline"],
                                      acceptable=a in feasible)
        delta = totals[executed]-totals["baseline"]
        excess = (max(0,max(cells[executed]["peaks"])-limit) if "peaks" in cells[executed] else None)
        outcomes[w] = dict(executed=executed, violation=unsafe[executed], service_harm=delta>tolerance,
            harmful=unsafe[executed] or delta>tolerance, delta_J=delta, total_J=totals[executed],
            burden=cells[executed]["J"], pending=cells[executed]["pending_at_end"],
            first_violation_s=cells[executed].get("first_violation_s"), seconds_above=cells[executed].get("seconds_above"),
            peaks=cells[executed].get("peaks"),
            peak_excess=excess, feasible_actions=safe, acceptable_actions=feasible,
            avoidable_violation=bool(unsafe[executed] and safe), no_safe_action=not safe,
            service_regret=(totals[executed]-min(totals[a] for a in safe) if not unsafe[executed] else None))
    common = set.intersection(*(set(v["acceptable_actions"]) for v in outcomes.values()))
    common_safe = set.intersection(*(set(v["feasible_actions"]) for v in outcomes.values()))
    return dict(panel=row["panel"], event=row["event"], method=row["method"], budget_name=row["budget_name"],
                status=decision["status"], direct_new=action is not None and action != "baseline",
                direct_keep=action == "baseline", default=action is None, conditional_fallback=conditional,
                declared_conditions=len(conditions), condition_verified=None, issued=action,
                menu=sorted(menu), reference_common=sorted(common), reference_common_safe=sorted(common_safe),
                menu_false_accept=sorted(menu-common), common_actions_left_out=sorted(common-menu),
                conditional_ground_truth=None, outcomes=outcomes, action_truth=action_truth, cost=row["cost"])


def aggregate(events):
    require(len({r["event"] for r in events}) == len(events), "More than one score per independent history")
    records = [(r,v) for r in events for v in r["outcomes"].values()]
    n = len(events)
    direct = [v for r,v in records if r["direct_new"]]
    explicit = [v for r,v in records if not r["default"]]
    known = [v["service_regret"] for _,v in records if v["service_regret"] is not None]
    peaks = [v["peak_excess"] for _,v in records if v["peak_excess"] is not None]
    def rate(hits, total):
        return hits/total if total else None
    def operating(rows):
        harms = sum(v["harmful"] for v in rows)
        return dict(futures=len(rows), harmful=harms, harm_rate=rate(harms,len(rows)),
                    violations=sum(v["violation"] for v in rows), service_harm=sum(v["service_harm"] for v in rows))
    new = sum(r["direct_new"] for r in events)
    keep = sum(r["direct_keep"] for r in events)
    return dict(events=n, reference_futures=len(records), new_events=new, explicit_keep_events=keep,
        new_coverage=rate(new,n), explicit_coverage=rate(new+keep,n), direct_new=operating(direct),
        all_explicit=operating(explicit), defaults=operating([v for r,v in records if r["default"]]),
        conditional_fallback_events=sum(r["conditional_fallback"] for r in events),
        conditional_signal_verified_events=0, condition_satisfaction_rate=None, condition_error_rate=None,
        all_executed=operating([v for _,v in records]), mean_delta_J=mean(v["delta_J"] for _,v in records) if n else None,
        mean_service_regret_given_safe=mean(known) if known else None, regret_defined_futures=len(known),
        avoidable_violations=sum(v["avoidable_violation"] for _,v in records),
        no_safe_action_futures=sum(v["no_safe_action"] for _,v in records),
        max_peak_excess=max(peaks,default=None), mean_peak_excess=mean(peaks) if peaks else None,
        peak_magnitude_available=len(peaks), menu_false_accept_pairs=sum(len(r["menu_false_accept"]) for r in events),
        menu_claim_pairs=sum(len(r["menu"]) for r in events),
        reference_common_pairs=sum(len(r["reference_common"]) for r in events),
        reference_common_pairs_left_out=sum(len(r["common_actions_left_out"]) for r in events),
        false_accept_histories=sum(bool(r["menu_false_accept"]) for r in events),
        common_option_histories=sum(bool(r["reference_common"]) for r in events),
        status_counts=dict(Counter(r["status"] for r in events)),
        cost_totals={k:sum(r["cost"][k] for r in events) for k in ("search","confirmation","total")},
        mean_native_runtime_sum_s=(mean(r["cost"]["native_seconds_sum"] for r in events)
                                   if n and all("native_seconds_sum" in r["cost"] for r in events) else None),
        mean_policy_replay_s=(mean(r["cost"]["policy_replay_seconds"] for r in events)
                              if n and all("policy_replay_seconds" in r["cost"] for r in events) else None))


def method_metrics(events):
    by_method = defaultdict(list)
    for event in events:
        by_method[event["budget_name"],event["method"]].append(event)
    output = {}
    for (budget,method), rows in sorted(by_method.items()):
        output.setdefault(budget,{})[method] = aggregate(rows)
    return output


def score(config):
    spec = load(config)
    out, bank, t10 = (ROOT/spec[k] for k in ("output","bank","t10"))
    public, seal = verified_design(out, bank, spec, config)
    transfer, levels = verified_transfer(t10)
    panels = {"prospective":verified_prospective(out, spec, bank, public), "transfer":transfer}
    dec = load(out/"decisions.json")
    rows = [r for r in dec if r["panel"] != "mechanism"]
    budgets = {b["name"]: b for b in spec["budgets"]}
    expected = {(p,e,m,b) for p,g in panels.items() for e in g for m in spec["methods"] for b in budgets}
    keys = [(r["panel"],r["event"],r["method"],r["budget_name"]) for r in rows]
    require(set(keys)==expected and len(keys)==len(expected), "Missing, duplicate or unexpected signed decision")
    limit = spec["risk"]["queue_limit_people"]
    tol, terminal = (spec["loss"][k] for k in ("material_person_s","terminal_pending_s"))
    events, transcript_costs = [], {}
    for r in rows:
        cost = r["cost"]
        caps = budgets[r["budget_name"]]
        cap = caps["search"]+caps["confirmation"]
        require(all(type(cost[k]) is int and cost[k]>=0 for k in ("search","confirmation","total"))
                and cost["total"] == cost["search"]+cost["confirmation"] <= cap,
                f"Decision cost outside registered budget: {r['event']} / {r['method']}")
        if r["method"] in ("rule","point","mean","blackbox"):
            require(cost["confirmation"]==0, "Unexpected microscopic confirmation for a single-stage method")
        else:
            require(cost["search"]<=caps["search"] and cost["confirmation"]<=caps["confirmation"], "Phase budget exceeded")
        name = r["trace"]
        require(name in seal["traces"], f"Unsigned query transcript {name}")
        if name not in transcript_costs:
            t = load(out/name)
            sizes = {}
            for phase in ("search","confirmation"):
                samples = t[phase]["trace"]
                require(t[phase]["used"]==len(samples), f"Duplicate charges or missing {phase} samples at {name}")
                ids = [(v["world"],v["action"],v["seed"] if phase=="search" else v["replicate"]) for v in samples]
                require(len(set(ids))==len(ids), f"Duplicate native call in {name}")
                sizes[phase] = len(samples)
            transcript_costs[name] = sizes
        require(all(cost[k]==v for k,v in transcript_costs[name].items()), "Receipt does not match native query transcript")
        events.append(score_event(r, panels[r["panel"]][r["event"]], limit, tol, terminal))
    out_panels = {p:method_metrics([r for r in events if r["panel"]==p]) for p in panels}
    high = {h for h,l in levels.items() if l==1}
    near = {h for h,t in transfer.items() if abs(max(max(c["baseline"]["peaks"]) for c in t.values())-limit)<=18}
    groups = {"higher_preload":high,"near_limit":near,"higher_preload_and_near_limit":high&near}
    subgroups = {g:dict(events=sorted(ids), methods=method_metrics([r for r in events if r["panel"]=="transfer" and
                     r["event"] in ids])) for g,ids in groups.items()}
    long = []
    for t,truth in sorted(long_reference(t10).items()):
        require(len(truth)==6 and all(levels[h]==0 for h in truth), "Unexpected long-window panel")
        for r in rows:
            if r["panel"]=="transfer" and r["event"] in truth:
                s = score_event(r, truth[r["event"]], limit, tol, terminal)
                s["horizon_s"] = t
                long.append(s)
    long_summary = {str(t):method_metrics([r for r in long if r["horizon_s"]==t]) for t in sorted({r["horizon_s"] for r in long})}
    files = [out/"decision_seal.json",out/"reference.json",t10/"audit.json",t10/"evaluation_seal.json",
             t10/"clearance_audit.json",t10/"completion_audit.json", t10/"seal.json"]
    summary = dict(panels=out_panels, transfer_subgroups=subgroups, transfer_long_windows=long_summary,
                   input_hashes={str(p.relative_to(ROOT)):sha(p) for p in files},
                   conditions="No independently released verification signal; private future IDs never authorize a conditional action.",
                   horizon="Follow-up only for the six registered low-preload transfer events. Decisions fixed at 140s.",
                   unit="Each history has two equally weighted futures. Prospective and historical transfer remain separate.")
    dump(out/"scored_events.json",events)
    dump(out/"long_scored_events.json",long)
    difficult = [r for r in events if r["menu_false_accept"] or any(v["harmful"] for v in r["outcomes"].values())
                 or not r["reference_common"] or r["conditional_fallback"]]
    dump(out/"difficult_events.json",difficult)
    dump(out/"scores.json",summary)
    files = ["scored_events.json","long_scored_events.json","difficult_events.json","scores.json"]
    dump(out/"score_audit.json",dict(code=sha(Path(__file__)), config=sha(config),
         verified_native_prospective_branches=sum(len(c) for t in panels["prospective"].values() for c in t.values()),
         outputs={name:sha(out/name) for name in files}, panel_event_counts={p:len(t) for p,t in panels.items()}))
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config",type=Path,default=CONFIG)
    score(parser.parse_args().config)
