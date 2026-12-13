"""Score the December revision of Paper B on the sealed two-order replays."""
import csv
import hashlib
import json
from collections import defaultdict
from statistics import mean, median

import numpy as np

from crowd_control_agent.csv_output import csv_rows
from ..provenance import read, write
from .decision_metrics import all_pass, any_pass, feasible_rate
from .wes_replay import excess, repair


TASK_KEY = ("panel", "site", "history", "world", "delay", "policy")


def key(row):
    return tuple(row[k] for k in TASK_KEY)


def number(value):
    return None if value == "NA" else float(value)


def flag(value):
    return {"True": True, "False": False, "NA": None}[value]


def repairs(archive, spec):
    # The release binds array positions to world IDs; do not assume their order.
    replay = repair(archive, spec)
    screens = read(archive / spec["repair_release"])["screens"]
    result = {}
    for screen, cases in replay.items():
        for case, receipt in zip(cases, screens[screen]["early"]["outcomes"], strict=True):
            for action, native in (("early", "trial_database"), ("usual", "baseline_database")):
                result[receipt[native]] = case[action]
    return result


def branch_severity(row, detail, repair_db):
    """Return bounds and the observed bottleneck; unknown geometry can raise the upper end."""
    db = row["action_database"]
    if db == "NA":
        return 0., None, "", None, None
    if row["panel"] == "repair":
        r = repair_db[db]
        return r["wes_low"], r["wes_high"], "5/6/7入口" if r["wes_low"] else "", max(0, r["peak"]-45), None
    parts = json.loads(detail["components"])
    if row["site"] == "gorge":
        peak = int(row["queue_peak"])
        parts.append(dict(name="plaza_queue", limit=95, peak=peak, wes=excess(peak, 95),
                          gated=excess(peak, 95), peak_episode_s=None))
    winner = max(parts, key=lambda r: r["gated"])
    lo = winner["gated"]
    hi = lo
    if row["site"] == "station":
        hi = max(lo, excess(int(row["containing_peak"]), 140))
    if row["site"] == "bund_waterfront":
        hi = max(lo, float(detail["all_floor_upper_bound_pct"]))
    if lo == 0:
        return lo, hi, "", 0, 0
    # An instantaneous peak may belong to a short, ineligible episode.
    seconds = winner["peak_episode_s"] if winner["wes"] == lo else None
    return lo, hi, winner["name"], round(lo*winner["limit"]/100, 6), seconds


def load_tasks(root, archive, spec):
    data = {}
    for name, expected in spec["inputs"].items():
        path = root/name
        if hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != expected:
            raise ValueError(f"Changed historical input {name}")
        if path.suffix == ".csv":
            with path.open(encoding="utf-8-sig", newline="") as stream:
                data[path.stem.split("_")[-1]] = list(csv.DictReader(stream))
    spatial = {(key(r), r["order"]): r for r in data["逐项"]}
    repair_db = repairs(archive, spec)
    branches = defaultdict(dict)
    for r in data["分支"]:
        task, order = key(r), int(r["order"])
        if order in branches[task]:
            raise ValueError(f"Duplicate replay order {task}, {order}")
        detail = spatial.get((task, str(order)))
        if detail and detail["action_database"] != r["action_database"]:
            raise ValueError(f"Different physical replays for {task}")
        branches[task][order] = branch_severity(r, detail, repair_db)

    tasks = []
    for r in data["任务"]:
        pair = branches.pop(key(r))
        if set(pair) != {0, 1}:
            raise ValueError(f"Unpaired replay {key(r)}")
        winner = max(pair, key=lambda i: pair[i][0])
        lo, _, facility, over, seconds = pair[winner]
        upper = [s[1] for s in pair.values()]
        hi = max(upper) if None not in upper else None
        spatial_fail = True if lo > 0 else False if hi == 0 else None
        old_pass = flag(r["spatial"])
        if old_pass != (None if spatial_fail is None else not spatial_fail):
            raise ValueError(f"Inconsistent spatial event {key(r)}")
        tasks.append(dict(zip(TASK_KEY, key(r)), condition=r["condition"], group=r["group"],
                          draw=flag(r["is_draw"]), action=r["action"], assigned=not flag(r["default"]),
                          activated=flag(r["activated"]), feasible=flag(r["feasible"]), alert=flag(r["alert"]),
                          spatial_fail=spatial_fail, k_min=sum(s[0]>0 for s in pair.values()),
                          k_max=sum(v is None or v>0 for v in upper), wes_low=lo, wes_high=hi,
                          witness_order=winner if lo else None, facility=facility, excess_units=over,
                          episode_seconds=seconds, base=number(r["base_cost"]), observed_cost=number(r["cost"]),
                          observed_floor=number(r["cost_lower"]), visits_gain=number(r["delta_visits"])))
    if branches:
        raise ValueError("Unenrolled branches")
    return tasks


def score(tasks, epsilon, delta, switch):
    menus = defaultdict(list)
    for original in tasks:
        r = original.copy()
        fee = switch if r["assigned"] else 0
        cost = r["observed_cost"]
        base = r["base"]
        cost = None if cost is None else cost+fee
        floor = r["observed_floor"]+fee
        gain = base-cost if base is not None and cost is not None else None
        better = gain > delta if gain is not None else False if base is not None and base-floor <= delta else None
        loss = gain < -epsilon if gain is not None else True if base is not None and floor-base > epsilon else None
        qualify = all_pass([r["assigned"], r["feasible"], better])
        fail = r["spatial_fail"]
        adverse = all_pass([r["assigned"], any_pass([fail, loss])])
        pure_loss = all_pass([r["assigned"], None if fail is None else not fail, loss])
        r.update(cost=cost, cost_floor=floor, gain=gain, qualify=qualify, service_loss=loss,
                 aiar=adverse, active_spatial=all_pass([r["assigned"], fail]), pure_loss=pure_loss,
                 hit=all_pass([qualify, r["activated"]]), rdr=100*gain/base if gain is not None and base else None)
        menus[key(r)[:-1]].append(r)
    for policies in menus.values():
        actions = {r["action"]: r for r in policies if r["action"] == r["policy"]}
        if not actions or any(r["action"] not in actions for r in policies):
            raise ValueError("Selected action is absent from the archived menu")
        opportunity = any_pass([a["qualify"] for a in actions.values()])
        overloaded = all_pass([a["spatial_fail"] for a in actions.values()])
        certified = [a["cost"] for a in actions.values() if a["cost"] is not None and a["feasible"] is True]
        possible = [a["cost_floor"] for a in actions.values() if a["feasible"] is not False]
        best = min(certified, default=None)
        exact = best is not None and best == min(possible)
        for r in policies:
            others = [a["qualify"] for name,a in actions.items() if name != r["action"]]
            # If the chosen physical rule can be dormant, an opportunity need not be a hit.
            if r["activated"] is not True:
                others.append(r["qualify"])
            regret = r["cost"]-best if exact and r["feasible"] is True and r["cost"] is not None else None
            if regret is not None and regret < 0:
                raise ValueError("Selected feasible action beats the archived oracle")
            r.update(opportunity=opportunity, other_opportunity=any_pass(others), overloaded=overloaded,
                     oracle="empty" if not possible else "exact" if exact else "incomplete",
                     optimum=best if exact else None, regret=regret,
                     npr=100*regret/r["base"] if regret is not None and r["base"] else None)
    return [r for rows in menus.values() for r in rows]


def interval(rows, field):
    return [sum(r[field] is True for r in rows), sum(r[field] is not False for r in rows)]


def severity_stats(rows):
    low = sorted(r["wes_low"] for r in rows)
    high = sorted(r["wes_high"] for r in rows if r["wes_high"] is not None)
    # Unknown upper endpoints go last; type-7 interpolation uses at most two order statistics.
    rank = .95*(len(rows)-1)
    p95_low = float(np.quantile(low,.95))
    p95_high = max(p95_low,float(np.interp(rank, range(len(high)), high))) if rank<=len(high)-1 else None
    return dict(n=len(rows), exact=sum(r["wes_low"]==r["wes_high"] for r in rows),
                mean=[mean(low), mean(high) if len(high)==len(low) else None],
                p95=[p95_low,p95_high])


def summarize(rows):
    pairs = [r for r in rows if r["gain"] is not None]
    gains = [r["gain"] for r in pairs]
    rates = [r["rdr"] for r in pairs if r["rdr"] is not None]
    base = sum(r["base"] for r in pairs)
    exact = [r for r in rows if r["regret"] is not None]
    nprs = [r["npr"] for r in exact if r["npr"] is not None]
    alert_pairs = [(r["alert"],r["overloaded"]) for r in rows if r["overloaded"] is not None]
    tp,fp,fn = (alert_pairs.count(p) for p in ((True,True),(True,False),(False,True)))
    assigned = [r for r in rows if r["assigned"]]
    return dict(n=len(rows), histories=len({r["history"] for r in rows}), assigned=sum(r["assigned"] for r in rows),
                **{f:interval(rows,f) for f in ("activated","active_spatial","pure_loss","aiar","spatial_fail",
                                                "opportunity","hit")},
                chr_pct=[100*v/len(assigned) for v in interval(assigned,"aiar")] if assigned else None,
                sear=feasible_rate(rows), wes=severity_stats(rows),
                paired_wes=severity_stats(pairs) if pairs else None,
                paired=len(pairs), gain=mean(gains) if gains else None, total_base=base, total_gain=sum(gains),
                rdr=100*sum(gains)/base if base else None, median_rdr=median(rates) if rates else None,
                better=sum(g>0 for g in gains), worse=sum(g<0 for g in gains), ties=gains.count(0),
                failed=sum(r["feasible"] is False for r in rows), spatial_failed=interval(rows,"spatial_fail")[0],
                empty=sum(r["oracle"]=="empty" for r in rows), unknown_oracle=sum(r["oracle"]=="incomplete" for r in rows),
                scored=len(exact), regret=mean(r["regret"] for r in exact) if exact else None,
                npr=mean(nprs) if nprs else None,
                alert=dict(known=len(alert_pairs),tp=tp,fp=fp,fn=fn,f1=2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else None))


def groups(tasks):
    cells = defaultdict(list)
    for r in tasks:
        panel, site, policy = r["panel"], r["site"], r["policy"]
        if panel == "publication":
            cells[f"常规/{site}/{policy}"].append(r)
            cells[f"原登记分层/{site}/{r['group']}/{policy}"].append(r)
        elif panel == "repair":
            cells[f"检修/{site}/{policy}"].append(r)
        elif r["delay"] == "0" and r["action"] == policy:
            cells[f"核验条件/{site}/{r['condition']}/{policy}"].append(r)
        elif r["draw"] and r["delay"] == ("20" if site=="station" else "10") and policy.endswith("/0.15"):
            cells[f"现场策略/{site}/{policy}"].append(r)
    return cells


def paired_uncertainty(rows, baseline, rng, n):
    from scipy.stats import binomtest, PermutationMethod, wilcoxon
    pairs = [(r["gain"],r["base"]) for r in rows if r["gain"] is not None]
    values = np.asarray(pairs)
    reps = values[rng.integers(len(pairs), size=(n,len(pairs)))].sum(axis=1)
    positive = reps[:,1]>0
    usual = {r["history"]:r for r in baseline}
    safety = [(r["spatial_fail"],usual[r["history"]]["spatial_fail"]) for r in rows]
    jointly_known = [(a,b) for a,b in safety if a is not None and b is not None]
    adverse = jointly_known.count((True,False))
    restored = jointly_known.count((False,True))
    costs = values[:,0]
    common = [(r["regret"],usual[r["history"]]["regret"]) for r in rows]
    regret_diff = [a-b for a,b in common if a is not None and b is not None]
    return dict(gain95=np.quantile(reps[:,0]/len(pairs),[.025,.975]).tolist(),
                aggregate95=np.quantile(100*reps[positive,0]/reps[positive,1],[.025,.975]).tolist(),
                n=len(pairs), nonzero_bootstrap_denominators=int(sum(positive)),
                wilcoxon=float(wilcoxon(costs,method=PermutationMethod(n_resamples=np.inf)).pvalue)
                if any(costs) else 1., spatial_common=len(jointly_known), adverse_only=adverse, base_only=restored,
                mcnemar=binomtest(adverse,adverse+restored).pvalue if adverse+restored else 1.,
                regret_common=len(regret_diff), regret_diff=mean(regret_diff) if regret_diff else None,
                regret_baseline_scored=sum(r["regret"] is not None for r in baseline))


def command(args, spec):
    if args.stage not in ("plan", "diagnose") or args.out is None or any(
            x is not None for x in (args.config,args.workers,args.initializer,args.policy,args.assessment)):
        raise ValueError("Use plan or diagnose and --out pointing to the sealed archive root")
    root, archive = args.workspace.resolve(), args.out.resolve()
    if args.stage == "plan":
        return dict(preset=spec, archive=str(archive))
    inputs = load_tasks(root, archive, spec)
    params = [spec[k] for k in ("epsilon_loss","delta","switch_cost_per_assignment")]
    primary = score(inputs, *params)
    cells = groups(primary)
    summary = {k:summarize(rows) for k,rows in cells.items()}
    keys = [f"常规/{site}/{policy}" for site,policy in spec["fixed_actions"].items()]
    baselines = [cells[k.rsplit("/",1)[0]+("/usual" if cells[k][0]["site"]=="station" else "/two_way")] for k in keys]
    rng = np.random.default_rng(spec["bootstrap_seed"])
    uncertainty = {k:paired_uncertainty(cells[k],base,rng,spec["bootstrap_samples"])
                   for k,base in zip(keys,baselines,strict=True)}
    for stat in ("wilcoxon","mcnemar"):
        adjusted = 0.
        for i,res in enumerate(sorted(uncertainty.values(),key=lambda v:v[stat])):
            adjusted = max(adjusted,min(1.,(len(keys)-i)*res[stat]))
            res[stat+"_holm"] = adjusted
    sensitivity = {}
    for i, name in enumerate(("epsilon","delta","switch")):
        for value in spec["sensitivity_person_s"]:
            changed = params.copy()
            changed[i] = value
            if changed != params:
                scans = groups(score(inputs,*changed))
                sensitivity[f"{name}={value}"] = {k:summarize(scans[k]) for k in [*keys,"检修/bund_waterfront/early"]}
    dest, stem = root/"doc/record/assets", spec["id"]
    csv_rows(dest/(stem+"_任务.csv"),primary)
    write(dest/(stem+"_汇总.json"), dict(preset=spec, groups=summary, bootstrap=uncertainty, sensitivity=sensitivity))
    from .revised_metrics_figure import render
    render(dest,stem,[cells[k] for k in keys],baselines)
    return dict(tasks=len(primary), groups=len(cells), output=str(dest))
