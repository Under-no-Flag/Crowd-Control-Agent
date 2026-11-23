"""Audit signed Paper B search forecasts against paired, held-out microscopic seeds."""
import argparse
from collections import Counter
from math import isclose
from pathlib import Path
from statistics import mean

import numpy as np

from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT, dump, sha
from paper_b_residual_search import _length_scaled_kernel, _posterior_output, run_search
from run_paper_b_residual_reference import CONFIG
from run_paper_b_residual_validation import NativeBank
from score_paper_b_residual_validation import require, verified_design


def disjoint_orders(work, confirmation):
    for seeds in (work, confirmation):
        require(len(seeds) >= 3 and len(seeds) == len(set(seeds)), "Need at least three distinct order seeds per phase")
    require(set(work).isdisjoint(confirmation), "Working and confirmation order seeds overlap")


def paired_truth(bank, worlds, actions):
    """Mean g and mean of same-seed action minus incumbent cost."""
    cells = {}
    for w in worlds:
        controls = [bank.query(w, actions[0], seed)["J"] for seed in bank.seeds]
        for a in actions:
            runs = [bank.query(w, a, seed) for seed in bank.seeds]
            cells[w, a] = dict(g=[mean(col) for col in zip(*(r["g"] for r in runs), strict=True)],
                               dJ=mean(r["J"] - b for r, b in zip(runs, controls, strict=True)))
    return cells


def zero_trend_on_same_cells(worlds, actions, scenarios, search):
    """Use the searcher's own covariance and noise with the physical trend removed."""
    settings = search["settings"]
    x = {w: [*scenarios[w]["rates"], scenarios[w]["dwell_s"]] for w in worlds}
    kernel = _length_scaled_kernel(x, worlds, settings["length_scale"])
    result = {}
    for a in actions:
        idx = [i for i, w in enumerate(worlds) if a in search["cells"][w]]
        measured = [search["cells"][worlds[i]][a] for i in idx]
        def field(key, channel=None):
            def column(name):
                return [c[name] if channel is None else c[name][channel] for c in measured]
            return _posterior_output(kernel, idx, column(key), column(key + "_se"),
                                     np.zeros(len(worlds)), settings[key + "_prior_sd"], settings["beta"])[0]
        g = [field("g", j) for j in (0, 1)]
        delta = np.zeros(len(worlds)) if a == actions[0] else field("dJ")
        for i, w in enumerate(worlds):
            result[w, a] = dict(g=[float(col[i]) for col in g], dJ=float(delta[i]))
    return result


def equal_budget_blackbox(worlds, actions, scenarios, search, seeds, cap):
    """Replay uniform search using only signed black-box purchases, at the residual's actual cost."""
    signed = {(r["world"], r["action"], r["seed"]): r for r in search["trace"]}
    initial = list(dict.fromkeys(r["world"] for r in search["allocations"] if r["reason"] == "initial"))
    x = {w: [*scenarios[w]["rates"], scenarios[w]["dwell_s"]] for w in worlds}
    def query(w, a, s):
        require((w, a, s) in signed, "Equal-budget black-box replay requested an unsigned sample")
        return signed[w, a, s]
    return run_search(x, {}, actions, seeds, cap, query, initial_worlds=initial,
                      method="blackbox", settings=search["settings"])


def allocation_counts(search):
    """Verify charges and distinguish acquisition targets from their paid paired controls."""
    seen, seen_keys = set(), set()
    reasons, charges, targets = Counter(), Counter(), Counter()
    count = 0
    for allocation in search["allocations"]:
        reason = allocation["reason"]
        key = allocation["world"], allocation["action"]
        reasons[reason] += 1
        end = count + allocation["cost"]
        batch = search["trace"][count:end]
        require(end == allocation["spent"] and len(batch) == allocation["cost"], "Allocation charge mismatch")
        targets["initial" if reason == "initial" else "repeat" if key in seen_keys else "new"] += 1
        for row in batch:
            run = row["world"], row["action"], row["seed"]
            require(run not in seen and row["reason"] == reason, "Invalid search purchase")
            seen.add(run)
            seen_keys.add(run[:2])
        charges[reason] += len(batch)
        count = end
    require(count == search["used"] == len(search["trace"]), "Unaccounted search charge")
    sizes = Counter(c["n"] for group in search["cells"].values() for c in group.values())
    require(sum(sizes.values()) == len(seen_keys) and sum(n * v for n, v in sizes.items()) == count,
            "Search cell counts disagree with purchases")
    return dict(native_calls=count, search_cap=search["budget"], sampled_cells=len(seen_keys),
                acquisition_targets=dict(initial=targets["initial"], new=targets["new"], repeat=targets["repeat"]),
                allocations_by_reason=dict(reasons), calls_by_reason=dict(charges),
                cells_by_repetitions=dict(sorted(sizes.items())))


def compare(rows, threshold, band):
    """A row is one worldwide action cell and a pair of held-out and predicted means."""
    def summarize(values):
        errors = [abs(t - p) for t, p in values]
        return dict(cells=len(values), mae=mean(errors) if errors else None,
                    actual_above=sum(t > threshold for t, p in values),
                    predicted_within_actual_above=sum(p <= threshold < t for t, p in values),
                    predicted_above_actual_within=sum(t <= threshold < p for t, p in values))
    return dict(all=summarize(rows), near_threshold=summarize([(t, p) for t, p in rows
                if abs(t - threshold) <= band]), threshold=threshold, band=band)


def acquired_boundaries(search, truth, baseline, limit, tolerance):
    """Describe where the sealed adaptive purchases landed using the held-out means."""
    details = []
    for purchase in search["allocations"]:
        if purchase["reason"] == "initial":
            continue
        w, a = purchase["world"], purchase["action"]
        outcome = truth[w, a]
        details.append(dict(world=w, action=a, reason=purchase["reason"], cost=purchase["cost"], score=purchase["score"],
                            held_g=outcome["g"], held_dJ=outcome["dJ"],
                            near_local_redline=any(abs(g) <= .1 * limit for g in outcome["g"]),
                            near_service_threshold=a != baseline and abs(outcome["dJ"]-tolerance) <= .1*tolerance))
    return details


def score_predictions(truth, predictions, measured, baseline, limit, tolerance):
    require(set(truth) == set(predictions), "Forecast panel differs from reference panel")
    result = {}
    for name, keys in (("all", list(truth)), ("measured", [k for k in truth if k in measured]),
                       ("unmeasured", [k for k in truth if k not in measured])):
        result[name] = dict(worlds=len({k[0] for k in keys}), action_cells=len(keys))
        for j in (0, 1):
            pairs = [(truth[k]["g"][j], predictions[k]["g"][j]) for k in keys]
            result[name][f"g_{'AB'[j]}"] = compare(pairs, 0, 0.1 * limit)
        pairs = [(truth[k]["dJ"], predictions[k]["dJ"]) for k in keys if k[1] != baseline]
        result[name]["dJ"] = compare(pairs, tolerance, 0.1 * tolerance)
    return result


def example(search, work, coarse, baseline, design):
    r = next(r for r in search["trace"] if r["action"] != baseline)
    w, a, s = (r[k] for k in ("world", "action", "seed"))
    native = work.query(w, a, s)
    inc = work.query(w, baseline, s)
    physical = coarse[w][a]
    cdelta = physical["J"] - coarse[w][baseline]["J"]
    delta = native["J"] - inc["J"]
    residual_g = [g - cg for g, cg in zip(native["g"], physical["g"], strict=True)]
    require(isclose(r["dJ"], delta) and isclose(r["residual_dJ"], delta - cdelta)
            and np.allclose(r["residual_g"], residual_g), "Signed residual does not reproduce")
    return dict(world=w, action=a, order_seed=design["search_seeds"][s], native_g=native["g"],
                physical_g=physical["g"], residual_g=residual_g, native_action_J=native["J"],
                native_incumbent_J=inc["J"], native_dJ=delta, physical_dJ=cdelta, residual_dJ=delta-cdelta)


def audit(config):
    spec = load(config)
    out, folder = ROOT / spec["output"], ROOT / spec["bank"]
    require((out / "decision_seal.json").is_file(), "Freeze decisions before accessing microscopic or search results")
    _, seal = verified_design(out, folder, spec, config)
    design = load(folder / "design.json")
    disjoint_orders(design["search_seeds"], design["confirmation_seeds"])
    world_set, actions = set(design["worlds"]), design["actions"]
    require(len(world_set) == 10 and len(actions) == 3, "Expected the registered ten-world, three-action panel")
    terminal = spec["loss"]["terminal_pending_s"]
    work, held = (NativeBank(folder, role, design, terminal) for role in ("search", "confirmation"))
    truth = paired_truth(held, sorted(world_set), actions)
    coarse = load(out / "physical.json")["cells"]
    physical = {(w, a): dict(g=coarse[w][a]["g"], dJ=coarse[w][a]["J"] - coarse[w][actions[0]]["J"])
                for w, a in truth}
    decisions = [r for r in load(out / "decisions.json") if r["panel"] == "mechanism" and r["event"] == "all_ten"
                 and r["method"] in {"residual", "blackbox"}]
    report = dict(decision_seal_sha256=sha(out / "decision_seal.json"), audit_source_sha256=sha(Path(__file__)),
                  working_order_seeds=design["search_seeds"], evaluation_order_seeds=design["confirmation_seeds"],
                  independent_initial_histories=1, evaluation_native_runs=len(held.rows),
                  estimand="Unweighted MAE of cell mean versus the mean of separate order seeds; dJ excludes the structural zero incumbent.",
                  interpretation="Mechanism-model diagnostic in one shared history. Confirmation seeds are held out from search fitting but are used by the certification stage. Independent decision performance uses prospective and transfer reference panels.",
                  threshold_rule="Positive g or dJ above material tolerance is an exceedance. Near threshold means within 10% of the queue limit or material service tolerance, inclusive.",
                  partitions="Metrics share the signed residual search's measured/unmeasured split. Blackbox_same_work uses identical residual work samples. Blackbox_equal_search replays uniform black-box acquisition at the residual's actual search cost. Blackbox is the signed original, which can spend both stages' budget on search.",
                  budgets={})
    for budget in spec["budgets"]:
        selected = [r for r in decisions if r["budget_name"] == budget["name"]]
        require(len(selected) == 2 and {r["method"] for r in selected} == {"residual", "blackbox"},
                "Missing or duplicate signed mechanism methods")
        searches = {}
        for r in selected:
            require(set(r["worlds"]) == world_set and r["trace"] in seal["traces"], "Incomplete or unsigned panel")
            searches[r["method"]] = load(out / r["trace"])["search"]
        residual, blackbox = searches["residual"], searches["blackbox"]
        worlds = next(r["worlds"] for r in selected if r["method"] == "residual")
        require(all(set(residual["posterior"][w]) == set(actions) for w in worlds), "Incomplete residual predictions")
        seen = {k for k in truth if k[1] in residual["cells"][k[0]]}
        bb_seen = {k for k in truth if k[1] in blackbox["cells"][k[0]]}
        equal = equal_budget_blackbox(worlds, actions, design["worlds"], blackbox, work.seeds, residual["used"])
        require(equal["used"] <= residual["used"], "Equal-budget replay overspent")
        preds = {method: {k: s["posterior"][k[0]][k[1]] for k in truth} for method, s in searches.items()}
        preds.update(coarse=physical, blackbox_same_work=zero_trend_on_same_cells(worlds, actions, design["worlds"], residual),
                     blackbox_equal_search={k: equal["posterior"][k[0]][k[1]] for k in truth})
        limit, tol = spec["risk"]["queue_limit_people"], spec["loss"]["material_person_s"]
        result = dict(allocations={m: allocation_counts(s) for m, s in dict(searches, blackbox_equal_search=equal).items()},
                      global_search_rejections=residual["rejected"],
                      held_seed_calls_also_used_for_certification={r["method"]: r["cost"]["confirmation"] for r in selected},
                      reference_cells=sorted([list(k) for k in truth]),
                      residual_measured=sorted([list(k) for k in seen]), blackbox_measured=sorted([list(k) for k in bb_seen]),
                      residual_adaptive_targets=acquired_boundaries(residual, truth, actions[0], limit, tol),
                      metrics={m: score_predictions(truth, p, seen, actions[0], limit, tol) for m, p in preds.items()},
                      blackbox_own_split=score_predictions(truth, preds["blackbox"], bb_seen, actions[0], limit, tol))
        report["budgets"][budget["name"]] = result
        if "example" not in report:
            report["example"] = example(residual, work, coarse, actions[0], design)
    dump(out / "prediction_audit.json", report)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=CONFIG)
    print(list(audit(parser.parse_args().config)["budgets"]))
