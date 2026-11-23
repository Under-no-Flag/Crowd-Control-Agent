"""Retrospective Q1 comparison on archived compatible worlds, with held-out scoring."""
import argparse
import csv
from pathlib import Path

from decide_paper_b_multi_history import outcome_reader
from decide_paper_b_t10_coverage import passes
from experiment_paper_b_baselines import load, native_cell
from paper_b_pilot import ROOT, dump, sha


BANK = ROOT / "artifacts/paper_b_baselines"
T10 = BANK / "t10_coverage_20261119_v1"
DWELL = BANK / "l3_dwell_action_cross_20261119_v1"
METHODS = ("point", "interval", "paired", "boundary14", "boundary14_registered")


def checked(path, digest):
    if sha(path) != digest:
        raise ValueError(f"Input fingerprint mismatch: {path}")
    return load(path)


def bounds(worlds, action, baseline):
    deltas = [v[action]["J"] - v[baseline]["J"] for v in worlds]
    unpaired = max(v[action]["J"] for v in worlds) - min(v[baseline]["J"] for v in worlds)
    assert max(deltas) <= unpaired
    return dict(lower=min(deltas), paired=max(deltas), interval=unpaired)


def decisions(worlds, actions, tolerance):
    """World zero is the archived nearest admissible history with central demand."""
    base = actions[0]
    output, details = {}, []
    for method in METHODS[:3]:
        pool = worlds[:1] if method == "point" else worlds
        accepted = []
        for a in actions:
            if not pool:
                continue
            b = bounds(pool, a, base)
            # Comparing the incumbent to itself is an exact zero for every policy.
            upper = b["interval"] if method == "interval" and a != base else b["paired"]
            worst_g = max(v[a]["gmax"] for v in pool)
            if worst_g <= 0 and upper <= tolerance:
                accepted.append(a)
            details.append(dict(method=method, action=a, g=worst_g, **b, used=upper))
        def regret(a):
            return max(v[a]["J"] - min(v[x]["J"] for x in actions if v[x]["gmax"] <= 0) for v in pool)
        output[method] = dict(menu=accepted, action=min(accepted, key=regret) if accepted else None)
    return output, details


def predict():
    parent = ROOT / load(T10 / "registration.json")["parent"]
    parent_seal = load(parent / "decisions_seal.json")
    protocol = checked(parent / "registration.json", parent_seal["registration"])
    reg = checked(ROOT / protocol["parent"] / "registration.json", load(T10 / "seal.json")["work_protocol"])
    templates = {Path(n).stem: checked(parent / "templates" / n, h) for n, h in parent_seal["work"].items()}
    read = outcome_reader(templates, reg)
    frozen = load(T10 / "evaluation_seal.json")["files"]
    rows = checked(T10 / "evaluation_decisions.json", frozen["evaluation_decisions.json"])
    cutoff = checked(T10 / "operating.json", frozen["operating.json"])["original"]
    rows = {(r["event"], r["method"]): r for r in rows if r["budget"] == 14}
    actions = reg["actions"]
    predictions = {}
    for event in sorted({h for h, _ in rows}):
        old = rows[event, "point"]
        sources, splits = old["sources"], old["splits"]
        worlds = []
        for s in (splits[1], splits[0], splits[2]):
            for h in sources:
                cells = {a: read((h, s), a) for a in actions}
                worlds.append({a: dict(J=c["J"], gmax=max(c["g"])) for a, c in cells.items()})
        result, details = decisions(worlds, actions, reg["material_person_s"])
        zero, _ = decisions(worlds, actions, 0)
        boundary = rows[event, "boundary"]
        predictions[event] = dict(result=result, zero=zero, details=details, worlds=len(worlds),
                                  point_archived=old["action"], boundary14=boundary["action"],
                                  boundary14_registered=boundary["action"] if passes(boundary["quality"], cutoff) else None,
                                  state14=boundary["state"], actual_queries=len(boundary["queries"]))
    return predictions, reg


def independent_scores(reg):
    """Cross-check aggregate reference cells against the archived frame accounting."""
    audited = checked(T10 / "reference.json", load(T10 / "audit.json")["outputs"]["reference"])
    archive = Path(load(T10 / "seal.json")["root"]) / "reference"
    for event, worlds in audited.items():
        assert set(worlds) == {"low", "high"}
        for w, cells in worlds.items():
            assert set(cells) == set(reg["actions"])
            for a, cell in cells.items():
                with (archive / event / w / a / "frames.csv").open(newline="") as f:
                    frames = list(csv.DictReader(f))[1:]
                assert len(frames) == reg["window_s"] and cell["minimum_population"] > 5000
                pending = sum(sum(int(row[f"requests_{side}"]) - int(row[f"completed_{side}"])
                                  for side in ("a", "b")) for row in frames)
                peaks = [max(int(row[f"q_{side}"]) for row in frames) for side in ("a", "b")]
                assert pending == cell["J"] and peaks == cell["peaks"]
    return audited


def evaluate(policy, worlds, reg):
    actions = reg["actions"]
    base, limit, tolerance = actions[0], reg["queue_limit"], reg["material_person_s"]
    stats = {}
    for method in METHODS:
        choice = policy["result"][method]["action"] if method in policy["result"] else policy[method]
        act = choice or base
        violations = sum(max(w[act]["peaks"]) > limit for w in worlds)
        losses = [w[act]["J"] - w[base]["J"] for w in worlds]
        harms = sum(max(w[act]["peaks"]) > limit or loss > tolerance for w, loss in zip(worlds, losses))
        stats[method] = dict(direct=int(choice is not None), changed=int(act != base), violations=violations,
                             harms=harms, direct_harms=harms if choice is not None else 0,
                             direct_violations=violations if choice is not None else 0, loss=sum(losses))
    return stats


def long_windows(predictions, reg):
    cells = checked(T10 / "window_cells.json", load(T10 / "clearance_audit.json")["outputs"]["window_cells"])
    completed = checked(T10 / "completion_cells.json", load(T10 / "completion_audit.json")["cells"])
    cells += [dict(event=r["event"], world=r["world"], action=r["action"], t=900,
                   loss=r["J"], violation=r["violation"]) for r in completed]
    index = {(r["event"], r["world"], r["action"], r["t"]): r for r in cells}
    assert len(index) == len(cells)
    out = []
    for t in sorted({r["t"] for r in cells}):
        for event in sorted({r["event"] for r in cells}):
            policy = predictions[event]
            menus = []
            for w in ("low", "high"):
                menus.append([a for a in reg["actions"] if not index[event,w,a,t]["violation"]])
            common = sorted(set.intersection(*map(set, menus)))
            act = policy["boundary14"]
            executed = act or reg["actions"][0]
            violations = sum(index[event,w,executed,t]["violation"] for w in ("low","high"))
            registered = policy["boundary14_registered"]
            final = registered or reg["actions"][0]
            out.append(dict(t=t, event=event, menus=menus, common=common, boundary14=act,
                            state=policy["state14"], violations=violations, registered=registered,
                            registered_violations=sum(index[event,w,final,t]["violation"] for w in ("low","high"))))
    return out


def dwell_bounds():
    data = checked(DWELL / "cells.json", load(DWELL / "verification.json")["files"]["cells.json"])
    rows = []
    for seed in sorted({r["seed"] for r in data}):
        event = [r for r in data if r["seed"] == seed]
        assert len(event) == 6 and len({r["public_sha"] for r in event}) == 1
        assert min(r["minimum"] for r in event) > 5000
        worlds = [{r["action"]: {"J": r["net"]} for r in event if r["state"] == s}
                  for s in sorted({r["state"] for r in event})]
        assert len(worlds) == 2 and all(set(w) == {"two_way","up_only","down_only"} for w in worlds)
        for a in ("up_only", "down_only"):
            rows.append(dict(seed=seed, action=a, **bounds(worlds, a, "two_way")))
    return rows


def boundary_repeats():
    development = BANK / "dev_20261118_v1"
    folder = development / "boundary_repeats"
    protocol = load(folder / "registration.json")
    limits = load(development / "registration.json")
    reference = load(development / "work/L1/summary.json")[0]["full_history_sha256"]
    rows = []
    for seed in protocol["postcutoff_order_seeds"]:
        root = folder / str(seed)
        assert all(r["full_history_sha256"] == reference for r in load(root / "summary.json"))
        cfg = load(folder / "presets" / f"{seed}.json")
        for world in protocol["worlds"]:
            base, candidate = [native_cell(root / world / a, cfg, a, limits) for a in protocol["actions"]]
            peak = max(candidate["g"]) + protocol["queue_limit"]
            rows.append(dict(seed=seed, world=world, baseline_peak=max(base["g"]) + protocol["queue_limit"],
                             candidate_peak=peak, candidate_exceeded=int(max(candidate["g"]) > 0),
                             delta_J=candidate["J"] - base["J"]))
    with (folder / "paired_results.csv").open(newline="") as f:
        assert list(csv.DictReader(f)) == [{k: str(v) for k,v in r.items()} for r in rows]
    return rows


def opposite_world_probe(worlds, reg):
    """Mechanism diagnostic. The two choices of a single world are symmetric."""
    result = []
    for assumed, actual in (("low","high"), ("high","low")):
        source, target = worlds[assumed], worlds[actual]
        base = reg["actions"][0]
        feasible = [a for a in reg["actions"] if max(source[a]["peaks"]) <= reg["queue_limit"]
                    and source[a]["J"]-source[base]["J"] <= reg["material_person_s"]]
        choice = min(feasible, key=lambda a: source[a]["J"]) if feasible else None
        if choice is None:
            result.append(dict(assumed=assumed, actual=actual, action=None))
            continue
        peak = max(target[choice]["peaks"])
        loss = target[choice]["J"] - target[base]["J"]
        result.append(dict(assumed=assumed, actual=actual, action=choice, assumed_peak=max(source[choice]["peaks"]),
                           actual_peak=peak, actual_delta=loss, violation=peak > reg["queue_limit"],
                           harmful=peak > reg["queue_limit"] or loss > reg["material_person_s"]))
    return result


def overload_check():
    folder = ROOT / "artifacts/paper_b_stage1/full6600_20261118_v1"
    cfg = load(folder / "effective_config.json")
    limit = cfg["queue_limit_per_direction_people"]
    rows = load(folder / "summary.json")
    assert len({r["history_sha256"] for r in rows}) == 1
    assert len({r["full_history_sha256"] for r in rows}) == 1
    outcomes = {}
    for r in rows:
        assert r["success"] and r["min_active"] > 5000
        with (folder / r["world"] / r["measure"] / "frames.csv").open() as f:
            frames = list(csv.DictReader(f))[1:]
        assert len(frames) == cfg["evaluation_s"]
        peaks = [max(int(f["q_a"]), int(f["q_b"])) for f in frames]
        assert max(peaks) == r["peak_queue"] and sum(x > limit for x in peaks) == r["overflow_seconds"]
        outcomes.setdefault(r["world"], {})[r["measure"]] = max(peaks)
    assert len(outcomes) == 2 and all(set(v) == set(cfg["admission_capacity_per_s"]) for v in outcomes.values())
    return dict(limit=limit, minimum=min(r["min_active"] for r in rows), peaks=outcomes)


def run(path):
    predictions, reg = predict()
    truth = independent_scores(reg)
    design = checked(T10 / "events.json", load(T10 / "seal.json")["design"])
    levels = {r["id"]: r["level"] for r in design if r["split"] == "evaluation"}
    assert set(levels) == set(predictions) == set(truth) and len(truth) == 36
    report = {}
    for event, policy in predictions.items():
        worlds = list(truth[event].values())
        base = reg["actions"][0]
        peaks = [max(w[base]["peaks"]) for w in worlds]
        scoring_worlds = [{a: dict(J=c["J"], gmax=max(c["peaks"])-reg["queue_limit"])
                           for a,c in w.items()} for w in worlds]
        oracle, oracle_details = decisions(scoring_worlds, reg["actions"], reg["material_person_s"])
        report[event] = dict(**policy, level=levels[event], baseline_peaks=peaks, stats=evaluate(policy, worlds, reg),
                             reference_paired=oracle["paired"]["menu"], reference_interval=oracle["interval"]["menu"],
                             opposite_world_probe=opposite_world_probe(truth[event], reg),
                             reference_bounds=[v for v in oracle_details if v["method"]=="paired"])
    groups = {"all": list(report), "higher_preload": [e for e,v in report.items() if v["level"]==1],
              "crossing": [e for e,v in report.items() if min(v["baseline_peaks"])<=reg["queue_limit"]<max(v["baseline_peaks"])]}
    for pct in (5,10,20):
        groups[f"near_{pct}"] = [e for e,v in report.items()
                                 if abs(max(v["baseline_peaks"])-reg["queue_limit"]) <= reg["queue_limit"]*pct/100]
    groups["higher_preload_and_near_10"] = sorted(set(groups["near_10"]) & set(groups["higher_preload"]))
    totals = {}
    for group, members in groups.items():
        totals[group] = {m: {k: sum(report[e]["stats"][m][k] for e in members)
                              for k in next(iter(report.values()))["stats"][m]} for m in METHODS}
    sources = [T10/n for n in ("seal.json","evaluation_seal.json","audit.json","clearance_audit.json","completion_audit.json")]
    sources += [DWELL/"verification.json", BANK/"dev_20261118_v1/boundary_repeats/registration.json"]
    dump(path, dict(fingerprints={p.relative_to(ROOT).as_posix(): sha(p) for p in [Path(__file__).resolve(), *sources]},
                    actions=reg["actions"], threshold=reg["material_person_s"], limit=reg["queue_limit"],
                    groups=groups, totals=totals, events=report, windows=long_windows(predictions, reg),
                    dwell=dwell_bounds(), repeats=boundary_repeats(), overload=overload_check()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    run(parser.parse_args().output)
