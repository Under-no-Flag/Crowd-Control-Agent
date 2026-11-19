"""Reweight the sealed T10 work cells and bound paired risks on the reference futures."""
import argparse
from fractions import Fraction as F
from itertools import combinations, pairwise
from pathlib import Path

from check_paper_b_baseline_t07 import sha
from decide_paper_b_multi_history import outcome_reader
from decide_paper_b_t10_coverage import passes, verify_decisions
from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT
from run_paper_b_screen_region_factorial import immutable
from run_paper_b_t10_coverage import verify


CONFIG = ROOT / "config/paper_b_t10_weight_sensitivity.json"


def working_rule(row, actions, read):
    """Return exact transition candidates and the decision at an arbitrary rational tilt."""
    if not row["queries"]:
        assert row["action"] is None
        return [F(0), F(1)], lambda q: (None, False)
    sources, splits = row["sources"], row["splits"]
    bought = {(h, s, a) for h, s, a in row["queries"]}
    assert bought == {(h, s, a) for h in sources for s in splits for a in actions}
    # Each entry below sums a column over admitted histories. Positive common
    # normalization cancels when checking signed margins and comparing costs.
    lines = {}
    for a in actions:
        columns = []
        for split in splits:
            cells = [read((h, split), a) for h in sources]
            columns.append([sum(c["g"][0] for c in cells), sum(c["g"][1] for c in cells),
                            sum(c["J"] for c in cells)])
        lines[a] = [(mid + 2*low, 2*(high-low)) for low, mid, high in zip(*columns)]
    boundaries = [line for a in actions for line in lines[a][:2]]
    for a, b in combinations(actions, 2):
        boundaries.append(tuple(x-y for x, y in zip(lines[a][2], lines[b][2])))
    cuts = {F(0), F(1)}
    cuts.update(F(-c, m) for c, m in boundaries if m and 0 < F(-c, m) < 1)

    def select(q):
        values = {a: [c + m*q for c, m in lines[a]] for a in actions}
        feasible = [a for a in actions if max(values[a][:2]) <= 0]
        if not feasible:
            return None, False
        chosen = min(feasible, key=lambda a: values[a][2])
        supported = [s for s, mass in zip(splits, (1-q, F(1,2), q)) if mass > 0]
        masked = any(max(read((h, s), chosen)["g"]) > 0 for h in sources for s in supported)
        return chosen, masked

    return sorted(cuts), select


def choose_grid(source, work, reg, spec, out):
    verify_decisions(source)
    rows = load(source/"evaluation_decisions.json")
    templates = {p.stem: load(p) for p in (work/"templates").glob("*.json")}
    read = outcome_reader(templates, reg)
    choices, transitions = [], []
    default = reg["actions"][0]
    for row in rows:
        if row["method"] != "mean":
            continue
        cuts, select = working_rule(row, reg["actions"], read)
        assert select(F(1,2))[0] == row["action"]
        samples = sorted(set(cuts) | {(x+y)/2 for x,y in pairwise(cuts)})
        sweep = [dict(q=str(q), action=select(q)[0], masked=select(q)[1]) for q in samples]
        transitions.append(dict(event=row["event"], budget=row["budget"], boundaries=list(map(str,cuts)),
                                sweep=sweep, execution_varies=len({r["action"] or default for r in sweep})>1,
                                signed_output_varies=len({r["action"] for r in sweep})>1))
        for q in spec["work_q"]:
            a, masked = select(F(q))
            choices.append(dict(event=row["event"], budget=row["budget"], q=q, action=a, masked=masked))
    immutable(out/"work_choices.json", choices)
    immutable(out/"transitions.json", transitions)
    immutable(out/"work_seal.json", dict(design=sha(CONFIG), code=sha(Path(__file__)),
              parent=sha(source/"evaluation_seal.json"), choices=sha(out/"work_choices.json"),
              transitions=sha(out/"transitions.json")))


def bounds(contributions):
    # Each pair already carries its event weight. A shared p can only reach
    # the two column sums; event-specific p may attain either endpoint per row.
    low, high = map(sum, zip(*contributions))
    return dict(equal=float((low+high)/2), low=float(low), high=float(high),
                shared=list(map(float, sorted((low, high)))),
                eventwise=list(map(float, (sum(min(r) for r in contributions), sum(max(r) for r in contributions)))))


def measure(left, right, truth, reg):
    assert set(left) == set(right) == set(truth)
    n = len(left)
    counts = [sum(a is not None for a in policy.values()) for policy in (left,right)]
    default = reg["actions"][0]
    metrics = {k: [] for k in ("direct_risk","all_risk","violation","service","loss")}
    for event, worlds in truth.items():
        ends = []
        for w in ("low","high"):
            scores = []
            for policy, direct_n in zip((left,right), counts):
                action = policy[event]
                cell = worlds[w][action or default]
                delta = cell["J"] - worlds[w][default]["J"]
                violation = max(cell["peaks"]) > reg["queue_limit"]
                service = delta > reg["material_person_s"]
                harm = int(violation or service)
                scores.append(dict(direct_risk=F(harm * (action is not None), direct_n) if direct_n else 0,
                                   all_risk=F(harm,n), violation=F(violation,n), service=F(service,n), loss=F(delta,n)))
            ends.append({k: scores[0][k]-scores[1][k] for k in metrics})
        for k in metrics:
            metrics[k].append([end[k] for end in ends])
    return dict(direct_counts=counts, **{k: None if k=="direct_risk" and not all(counts) else bounds(v)
                                       for k,v in metrics.items()})


def score(source, reg, spec, out, primary_budget):
    signed = load(source/"audit.json")
    assert signed["frozen"] == sha(source/"evaluation_seal.json")
    assert all(sha(source/(name+".json"))==digest for name,digest in signed["outputs"].items())
    truth = load(source/"reference.json")
    decisions = load(source/"evaluation_decisions.json")
    grid = load(out/"work_choices.json")
    sweep = load(out/"transitions.json")
    sealed = load(out/"work_seal.json")
    assert sealed["choices"] == sha(out/"work_choices.json") and sealed["transitions"] == sha(out/"transitions.json")
    default = reg["actions"][0]
    def policy(method, budget, cut="natural"):
        return {r["event"]:r["action"] if passes(r["quality"],cut) else None for r in decisions
                if r["method"]==method and r["budget"]==budget}
    results = []
    for budget in sorted({r["budget"] for r in grid}):
        robust = policy("stratified",budget)
        equal = policy("mean",budget)
        for q in spec["work_q"]:
            rows = [r for r in grid if r["budget"]==budget and r["q"]==q]
            left = {r["event"]:r["action"] for r in rows}
            assert len(rows)==len(left)==len(truth)
            results.append(dict(budget=budget,q=q,masked=sum(r["masked"] for r in rows),
                      direct=sum(a is not None for a in left.values()),
                      execution_changes=sum((a or default)!=(equal[h] or default) for h,a in left.items()),
                      vs_equal=measure(left,equal,truth,reg),vs_standard=measure(left,robust,truth,reg)))
    matched = []
    for row in load(source/"matched.json"):
        if row["rival"] != "stratified":
            continue
        stats = measure(policy("boundary",primary_budget,row["left_cut"]),policy("stratified",primary_budget,row["right_cut"]),truth,reg)
        assert stats["direct_counts"] == [row["count"]]*2
        assert abs(stats["direct_risk"]["equal"] - row["risk_diff"]) < 1e-12
        matched.append(dict(count=row["count"], **stats))
    summary = {str(b): {k:sum(r[k] for r in sweep if r["budget"]==b)
                         for k in ("execution_varies","signed_output_varies")} for b in sorted({r["budget"] for r in sweep})}
    immutable(out/"paired_results.json",results)
    immutable(out/"matched_results.json",matched)
    immutable(out/"variation.json",summary)
    immutable(out/"audit.json",dict(work_seal=sha(out/"work_seal.json"),parent_audit=sha(source/"audit.json"),
              histories=len(truth),cells=sum(len(v) for worlds in truth.values() for v in worlds.values()),
              minimum=min(c["minimum_population"] for w in truth.values() for v in w.values() for c in v.values()),
              outputs={name:sha(out/name) for name in ("paired_results.json","matched_results.json","variation.json")}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase",choices=["work","score"])
    phase = parser.parse_args().phase
    spec = load(CONFIG)
    source, out = (ROOT/spec[k] for k in ("source","output"))
    _, work, reg, _ = verify(source)
    choose_grid(source,work,reg,spec,out)
    if phase=="score":
        score(source,reg,spec,out,load(work/"registration.json")["primary_budget"])
