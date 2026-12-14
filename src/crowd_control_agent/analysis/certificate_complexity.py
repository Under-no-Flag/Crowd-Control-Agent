"""Offline fixed-decision diagnostics. No held-out data enters the search snapshot."""
import argparse
import json
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

from . import paper_b_v2_multi_order as replay
from .paper_b_v2_diagnostic import _resolve_bank_adapter
from ..methods.assessment.paper_b_v2.contracts import BASELINE
from ..methods.assessment.paper_b_v2.registry import run_method
from ..methods.assessment.paper_b_v2.rkhs_socp import Envelope, RkhsSocpUncertaintySet, compress, grouped, physical


def _cover(matrix, prices):
    """Rows are required hypotheses or constraints, columns are priced blocks."""
    m = np.asarray(matrix, bool)
    prices = np.asarray(prices)
    if not len(m):
        return 0, 0
    if not m.any(axis=1).all():
        return None, None
    remaining = m
    greedy = 0
    while len(remaining):
        j = np.argmax(remaining.sum(axis=0)/prices)
        greedy += int(prices[j])
        remaining = remaining[~remaining[:, j]]
    fit = milp(prices, integrality=np.ones(len(prices)), bounds=Bounds(0, 1),
               constraints=LinearConstraint(m.astype(float), 1, np.inf), options={"mip_rel_gap": 0.})
    if not fit.success or not (m@np.rint(fit.x) >= 1).all() or fit.fun > greedy+1e-7:
        raise ArithmeticError("Invalid MILP or greedy cover")
    return round(fit.fun), greedy


def elimination(eliminated, violations, prices):
    """Independent coverage requires a single block excluding every witness of a row."""
    E, V = np.asarray(eliminated, bool), np.asarray(violations, bool)
    if not V.any(axis=1).all():
        raise ValueError("Library contains a non-counterexample")
    single = np.array([E[mask].all(axis=0) for mask in V.T if mask.any()])
    joint_cost, greedy = _cover(E, prices)
    single_cost, greedy_single = _cover(single, prices)
    if single_cost and greedy_single > (1+np.log(len(single)))*single_cost+1e-8:
        raise ArithmeticError("Weighted greedy bound violated")
    if single_cost is not None and (joint_cost is None or joint_cost > single_cost):
        raise ArithmeticError("Joint inference cannot cost more")
    # For each h independently, marginal gain is 1 exactly when q excludes h
    # and the current union has not. Check all column pairs, including ties.
    eq = sub = True
    for col in E.T:
        survivors = ~col
        after = survivors[:, None] & ~E
        certified = ~((V.any(axis=1)[:, None] & after).any(axis=0))
        eq &= np.array_equal(certified, (E | col[:, None]).all(axis=0))
        gains = (E & survivors[:, None]).sum(axis=0)
        sub &= bool(np.all((0 <= gains) & (gains <= E.sum(axis=0))))
    if not (eq and sub):
        raise ArithmeticError("Elimination audit failed")
    return dict(B_joint=joint_cost, B_single=single_cost, greedy=greedy, greedy_single=greedy_single,
                gain=None if single_cost is None else single_cost-joint_cost,
                equivalence=eq, monotone_submodular=sub, library_size=len(E))


def kernel_complexity(kernel, radius, gamma, price=1):
    """Exact equal-price block enumeration with mandatory-point pruning.

    A block measures one world for the fixed action. Multiple kernels impose
    simultaneous power constraints. The CRN companion is charged in price.
    """
    kernels = np.asarray(kernel, float)
    if kernels.ndim == 2:
        kernels = kernels[None, :, :]
    n = kernels.shape[1]
    if radius == 0:
        return 0
    threshold = (gamma/radius)**2+1e-10

    def condition(k, j):
        col = k[:, :, j]
        gain = col[:, :, None]*col[:, None, :]
        return k-gain/np.maximum(col[:, j, None, None], 1e-15)

    def power(k):
        return k.diagonal(axis1=1, axis2=2).max(axis=0)

    # Branch on the worst residual. Excluding i is impossible when even
    # observing every other available point cannot bring its power down.
    def mandatory(k, available):
        if not available:
            return []
        sub = k[:, available][:, :, available]
        try:
            diag = np.linalg.inv(sub).diagonal(axis1=1, axis2=2)
            if (diag <= 0).any():
                return []
            return [i for i, required in zip(available, (1/diag > threshold).any(axis=0)) if required]
        except np.linalg.LinAlgError:
            return []

    best = n
    def visit(k, available, count):
        nonlocal best
        if count >= best:
            return
        worst = power(k)
        if worst.max() <= threshold:
            best = count
            return
        if count+1 >= best or not available:
            return
        required = mandatory(k, available)
        if required:
            for j in required:
                k = condition(k, j)
            visit(k, [i for i in available if i not in required], count+len(required))
            return
        # An excluded target must remain reachable even in the best completion.
        if len(available)+count < n:
            cross = k[:, available, :]
            sub = cross[:, :, available]
            residual = k.diagonal(axis1=1, axis2=2)-(cross*(np.linalg.pinv(sub, hermitian=True)@cross)).sum(axis=1)
            if residual.max() > threshold:
                return
        pivot = max(available, key=worst.__getitem__)
        rest = [i for i in available if i != pivot]
        visit(condition(k, pivot), rest, count+1)
        visit(k, rest, count)

    visit(kernels, list(range(n)), 0)
    return price*best


@lru_cache(maxsize=128)
def _power_table(n, kernel_bytes, radius, levels, price):
    K = np.frombuffer(kernel_bytes, dtype=float).reshape(-1, n, n)
    return [(float(g), kernel_complexity(K, radius, g, price)) for g in levels]


def _witnesses(K, prior, noise, truth, radius):
    """Prior, one-observation and leave-one-out primal extremizers."""
    # h_i = B K(i,.) / sqrt(K(i,i)), attaining the prior support.
    witnesses = prior+radius*K/np.sqrt(K.diagonal())[:, None]
    # For each candidate single block i, maximize every target j subject
    # to that slab. Otherwise prior extremizers can all be excluded by one
    # observation even when that observation cannot certify the targets.
    # Decompose K_j into components parallel and orthogonal to K_i.
    single = []
    for i, variance in enumerate(K.diagonal()):
        if variance <= 0:
            continue
        reach = radius*np.sqrt(variance)
        lo = max(-reach, truth[i]-prior[i]-noise[i])
        hi = min(reach, truth[i]-prior[i]+noise[i])
        if lo > hi:
            continue
        value = np.clip(witnesses[:, i]-prior[i], lo, hi)
        parallel = K[i]/variance
        residual = K-np.outer(K[:, i], parallel)
        norm2 = residual.diagonal()
        spare = np.maximum(0., radius**2-value**2/variance)
        scale = np.sqrt(np.divide(spare, norm2, out=np.zeros_like(spare), where=norm2 > 1e-12))
        single.append(prior+np.outer(value, parallel)+scale[:, None]*residual)
    # Hard witnesses agree with every other measured world. A remaining
    # positive support is a genuine one-block necessity in the finite library.
    local = []
    for j in range(len(truth)):
        others = [i for i in range(len(truth)) if i != j]
        env = Envelope(K, others, (truth-prior)[others], noise[others], radius)
        if not env.feasible:
            continue
        _, value, t = env.support(j, audit=True)
        if prior[j]+value <= 0:
            continue
        witness = prior.copy()
        witness[others] += env.F@t[:-1]
        witness[j] += value
        local.append(witness)
    return np.vstack([witnesses, *single, *([local] if local else [])]), len(local)


def _library(model, action, observed, held):
    """Safety of one public action. Each block observes all groups at one world.

    A single-channel primal adversary leaves other channels unspecified.
    Held orders instead specify all channels simultaneously.
    """
    ids = list(model.macro)
    idx = [model.index[w, action] for w in ids]
    panels = [[grouped(model.public, order[w][action]) for w in ids] for order in (observed, *held)]
    groups = tuple(sorted(set().union(*(row.keys() for panel in panels for row in panel))))
    if any(set(row) != set(groups) for panel in panels for row in panel):
        groups = ("margin",)
        panels = [[{"margin": order[w][action].margin} for w in ids] for order in (observed, *held)]
    n = len(ids)
    native_bad = np.zeros((len(held), len(groups)*n), bool)
    native_excluded = np.zeros((len(held), n), bool)
    kernels, exclusions, violations = [], [], []
    local = 0
    for col, g in enumerate(groups):
        K = model.kernels[g][np.ix_(idx, idx)]
        kernels.append(K)
        prior, noise = model.prior[g][idx], model.noise[g][idx]
        truth, *native = compress([[row[g] for row in panel] for panel in panels])
        H, count = _witnesses(K, prior, noise, truth, model.radius)
        local += count
        bad = H[(H > 0).any(axis=1)]
        exclusions.append(abs(bad-truth) > noise+1e-7)
        mask = np.zeros((len(bad), n*len(groups)), bool)
        span = slice(col*n, (col+1)*n)
        mask[:, span] = bad > 0
        violations.append(mask)
        native_bad[:, span] = np.asarray(native) > 0
        native_excluded |= abs(np.asarray(native)-truth) > noise+1e-7
    keep = native_bad.any(axis=1)
    E = np.vstack((*exclusions, native_excluded[keep]))
    V = np.vstack((*violations, native_bad[keep]))
    price = 1 if action == BASELINE else 2
    result = elimination(E, V, np.full(n, price))
    result.update(primal_witnesses=len(E)-int(keep.sum()), local_witnesses=local,
                  groups=groups, native_witnesses=int(keep.sum()),
                  uneliminable=int((~E.any(axis=1)).sum()))
    aggregate = model.prior["margin"][idx]
    gaps = abs(aggregate[aggregate != 0])
    levels = np.unique(np.quantile(gaps, [.25, .5, .75])) if len(gaps) else [.05, .1, .2]
    nk = _power_table(len(ids), np.asarray(kernels).tobytes(), model.radius, tuple(levels), price)
    if any(b[1] > a[1] for a, b in zip(nk, nk[1:])):
        raise ArithmeticError("Non-monotone power complexity")
    return result, nk


def envelope_audit(model, held):
    """Audit aggregate future margin on all cells, with primal checks on both endpoints."""
    if not model.feasible:
        return dict(empty=True, violations=None, tested=0, violating_groups=model.violating_groups,
                    violation_rate=None, tightening=None, max_duality_gap=None)
    gaps, linear, exact = [], [], []
    for g in model.safety_groups:
        e = model.model(g)
        linear.append(np.array([model.interval(g, i, False) for i in range(len(model.cells))]))
        exact.append(np.array([model.interval(g, i) for i in range(len(model.cells))]))
        for i in range(len(model.cells)):
            for sign in (-1, 1):
                key = i, sign, None
                if key not in e.gaps:
                    e.support(i, sign, audit=True)
                gaps.append(e.gaps[key])
    linear = np.max(linear, axis=0)
    exact = np.max(exact, axis=0)
    if np.any(exact[:, 1]-linear[:, 1] > 1e-6) or np.any(linear[:, 0]-exact[:, 0] > 1e-6):
        raise ArithmeticError("Recovery wider than fixed estimator")
    truth = np.array([[o[w][a].margin for w, a in model.cells] for o in held])
    lo, hi = np.maximum(physical(exact), model.floor[:, None]).T
    misses = (truth < lo-1e-7) | (truth > hi+1e-7)
    per_action = {}
    for a in model.task.actions:
        mask = model.arms == a
        per_action[a] = dict(linear_safe=int((np.maximum(linear[mask, 1], model.floor[mask]) <= 0).sum()),
                             socp_safe=int((hi[mask] <= 0).sum()), worlds=int(mask.sum()),
                             violations=int(misses[:, mask].sum()), tested=misses[:, mask].size)
    return dict(empty=False, per_action=per_action, violations=int(misses.sum()), tested=truth.size, violation_rate=float(misses.mean()),
                tightening=float(1-np.diff(exact).mean()/np.diff(linear).mean()),
                max_duality_gap=max(gaps), groups=model.safety_groups, primal_checks=len(gaps))


def analyze_history(history, adapter, budgets, folds=None):
    n = len(history.native_seeds)
    splits = replay._splits(n, "m5" if n >= 5 else "m3")
    rows = []
    for fold, (s, c, e) in enumerate(splits):
        if folds is not None and fold >= folds:
            break
        c, e = replay._indices(c), replay._indices(e)
        task = replay.MultiOrderReplay(history, s, c, e).fold_task(max(budgets))
        macro = {w.world_id: {a: adapter.predict_macro(task, w, a) for a in task.actions} for w in task.pool}
        prior = RkhsSocpUncertaintySet(task, macro)
        target = min(task.actions[1:] or task.actions, key=lambda a: max(r[a].margin for r in macro.values()))
        runs = []
        for budget in budgets:
            online, search = {}, {}
            for name, method in (("v22", "ours_physres_active_v2_2"), ("v3", "ours_physres_active_v3")):
                backend = replay.MultiOrderReplay(history, s, c, e)
                result = run_method(method, backend.fold_task(budget), adapter, backend, confirmation_reps=2)
                audit = backend.audit(result)
                if audit["eval_order_leaks"] or not audit["confirmation_independent"] or audit["charged_queries"] != result.queries_used:
                    raise ValueError("Invalid online audit")
                online[name] = dict(B_online=result.queries_used, eval_order_leaks=audit["eval_order_leaks"],
                                    wall_s=result.wall_s, action=result.action, regime=result.regime_estimate,
                                    search_seed=backend.search_seed, confirmation_seeds=backend.confirm_seeds,
                                    evaluation_seeds=backend.eval_seeds, paid_keys=backend.calls,
                                    confirmed_independently=audit["confirmation_independent"],
                                    tail_worlds=result.diagnostics.get("tail_worlds"),
                                    certified_baseline=result.certified_baseline, alert=result.alert)
                if name == "v3":
                    search = {k: history.outcomes[s][k[0]][k[1]] for k in backend.calls if k[2] == backend.search_seed}
            runs.append((budget, online, prior.hypothetical_update(search)))
        # Held-out realizations are introduced only after all online decisions.
        held = [history.outcomes[i] for i in e]
        library, power = _library(prior, target, history.outcomes[s], held)
        for budget, online, model in runs:
            for item in online.values():
                item["efficiency"] = item["B_online"]/library["B_joint"] if library["B_joint"] else None
            rows.append(dict(history=task.history_id, search=s, confirmation=c, evaluation=e,
                             target=target, budget=budget, online=online, T1=envelope_audit(model, held),
                             T2=library, T3=power, assumptions=model.assumption_provenance))
    return rows


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bank", type=Path, action="append", required=True)
    parser.add_argument("--budgets", default="12,16,24,32")
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--folds", type=int, help="First N registered role splits per history for smoke checks")
    parser.add_argument("--skip-b5", action="store_true", help="Accepted for parity. No neural methods here.")
    args = parser.parse_args(argv)
    budgets = tuple(map(int, args.budgets.split(",")))
    if min(budgets) < 0 or (args.folds is not None and args.folds < 1):
        parser.error("Invalid budgets or fold count")
    if args.data.resolve() == args.report.resolve() or any(
            out.resolve().is_relative_to(bank.resolve()) for bank in args.bank for out in (args.report, args.data)):
        parser.error("Choose distinct outputs outside input banks")
    data = []
    lines = ["# Paper B development diagnostics", "",
             "Repeated order splits within a history are dependent. Banks and tracks are separate.",
             "T1 tests the transformed maximum of facility bounds on all cells. Widths use transformed units. "
             "The primal gap covers all group endpoints per feasible run.",
             "T2 includes prior, single-slab and leave-one-out extremizers plus unsafe held orders. T2 and T3 restrict queries to the public minimax-margin intervention column with its paid "
             "baseline companion. Only intervention safety enters the finite library and power test. "
             "Online spend covers the entire policy. Ratios describe spend, not a competitive guarantee. "
             "NA means incompatible, impossible, or undefined. No independent validation claim.", ""]
    for bank in args.bank:
        adapter, loader = _resolve_bank_adapter(bank, Path.cwd())
        histories, manifest = replay.load_bank(bank, adapter, task_loader=loader, bank_label=bank.name)
        tracks = {h.track for h in histories}
        if len(tracks) != 1:
            raise ValueError("Mixed tracks")
        cached = replay._PublicMacroCache(adapter)
        rows = []
        for h in histories:
            rows.extend(analyze_history(h, cached, budgets, args.folds))
            print(bank.name, h.task.history_id, len(rows), flush=True)
        orders = len(histories[0].native_seeds)
        data.append(dict(bank=str(bank), track=histories[0].track, orders=orders, rows=rows))
        lines += [f"## {bank.name} · Track {histories[0].track} · M={orders}", "",
                  "|History|Split|Budget|Empty|Violation rate|Tightening|Gap|Joint|Single|Gain|Online v3/v22|Ratio v3/v22|Power (gap, cost)|",
                  "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        def fmt(v):
            return "NA" if v is None else f"{v:.5g}" if isinstance(v, float) else str(v)
        for row in rows:
            t, lib, online = row["T1"], row["T2"], row["online"]
            cells = [row["history"], (row["search"], row["confirmation"]), row["budget"], t["empty"],
                     t["violation_rate"], t["tightening"], t["max_duality_gap"],
                     lib["B_joint"], lib["B_single"], lib["gain"],
                     *("/".join(fmt(online[v][key]) for v in ("v3", "v22")) for key in ("B_online", "efficiency")),
                     ", ".join(f"({g:.3g}, {k})" for g, k in row["T3"])]
            lines.append("|"+"|".join(map(fmt, cells))+"|")
        lines.append("")
        lines.append(f"Empty version space rate {sum(r['T1']['empty'] for r in rows)/len(rows):.3%}")
    for path in (args.data, args.report):
        path.parent.mkdir(parents=True, exist_ok=True)
    args.data.write_text(json.dumps(data, indent=2, allow_nan=False), encoding="utf-8")
    args.report.write_text("\n".join(lines)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
