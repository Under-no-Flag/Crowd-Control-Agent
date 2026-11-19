"""Exact work-weight simplex extension and independent reference readback for T10."""
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path

from check_paper_b_baseline_t07 import sha
from decide_paper_b_multi_history import outcome_reader
from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT
from run_paper_b_screen_region_factorial import immutable
from run_paper_b_t10_coverage import verify
from score_paper_b_calendar_bridge import branch_score


def sides(p, line):
    return line[0]*p[0] + line[1]*p[1] + line[2]


def edges(poly):
    return zip(poly, poly[1:] + poly[:1])


def clip(poly, line, sign):
    result = []
    for a, b in edges(poly):
        da, db = sides(a,line), sides(b,line)
        if sign*da >= 0:
            result.append(a)
        if da*db < 0:
            result.append(tuple(x+(y-x)*da/(da-db) for x,y in zip(a,b)))
    return result


def partition(lines):
    polys = [[(F(0),F(0)),(F(1),F(0)),(F(0),F(1))]]
    for line in lines:
        divided = []
        for poly in polys:
            values = [sides(p,line) for p in poly]
            if min(values) < 0 < max(values):
                divided.extend(clip(poly,line,s) for s in (-1,1))
            else:
                divided.append(poly)
        polys = divided
    probes = set()
    twice_area = 0
    for poly in polys:
        area = sum(x*v-y*u for (x,y),(u,v) in edges(poly))
        assert area > 0
        twice_area += area
        probes.update(poly)
        for a,b in edges(poly):
            probes.add(tuple((x+y)/2 for x,y in zip(a,b)))
        probes.add(tuple(sum(axis)/len(poly) for axis in zip(*poly)))
    assert twice_area == 1
    return probes


def possibilities(row, actions, read):
    if not row["queries"]:
        assert row["action"] is None
        return [{"action":None, "witness":None}]
    vals = {}
    for a in actions:
        vals[a] = []
        for s in row["splits"]:
            data = [read((h,s),a) for h in row["sources"]]
            vals[a].append([sum(c["g"][k] for c in data) for k in (0,1)]+[sum(c["J"] for c in data)])
    def line(values):
        l,m,h = values
        return (l-m,h-m,m)
    lines = [line([v[k] for v in vals[a]]) for a in actions for k in (0,1)]
    lines += [line([x[2]-y[2] for x,y in zip(vals[a],vals[b])]) for a,b in combinations(actions,2)]
    probes = partition(lines) | {(F(1,3),F(1,3))}
    outcomes = {}
    for l,h in sorted(probes):
        weights = (l,1-l-h,h)
        assert min(weights)>=0
        scores = {a:[sum(x*y for x,y in zip(weights,k)) for k in zip(*v)] for a,v in vals.items()}
        feasible = [a for a in actions if max(scores[a][:2])<=0]
        chosen = min(feasible,key=lambda a:scores[a][2]) if feasible else None
        if l==h==F(1,3):
            assert chosen==row["action"]
        outcomes.setdefault(chosen,list(map(str,weights)))
    return [dict(action=a,witness=w) for a,w in outcomes.items()]


def main():
    config = load(ROOT/"config/paper_b_t10_weight_sensitivity.json")
    out, source = (ROOT/config[k] for k in ("output","source"))
    _, work, reg, _ = verify(source)
    prior = load(out/"audit.json")
    assert all(sha(out/name)==v for name,v in prior["outputs"].items())
    templates = {p.stem:load(p) for p in (work/"templates").glob("*.json")}
    read = outcome_reader(templates,reg)
    decisions = [r for r in load(source/"evaluation_decisions.json") if r["method"]=="mean"]
    first = load(out/"transitions.json")
    outputs=[]
    for r in decisions:
        outcomes = possibilities(r,reg["actions"],read)
        uniform=r["action"]
        restricted=next(t for t in first if (t["event"],t["budget"])==(r["event"],r["budget"]))
        assert {d["action"] for d in restricted["sweep"]} <= {d["action"] for d in outcomes}
        outputs.append(dict(event=r["event"],budget=r["budget"],uniform=uniform,possibilities=outcomes,
                            signed_varies=len(outcomes)>1,
                            execution_varies=len({d["action"] or reg["actions"][0] for d in outcomes})>1))
    immutable(out/"simplex.json",outputs)
    native = [r for r in load(source/"inventory.json") if r["series"]=="reference"]
    truth = load(source/"reference.json")
    def recheck(row):
        p=Path(row["database"]).parent
        cfg=load(p.parents[1]/"effective_config.json")
        result=branch_score(p,cfg,row["world"],row["action"])
        assert result==truth[row["event"]][row["world"]][row["action"]]
        assert result["database_sha256"]==row["sha256"]
        return result["minimum_population"]
    with ThreadPoolExecutor(max_workers=4) as workers:
        minimum=min(workers.map(recheck,native))
    assert len(native)==len({r["database"] for r in native})==prior["cells"] and minimum==prior["minimum"]
    immutable(out/"readback.json",dict(native_databases=len(native),minimum=minimum,simplex=sha(out/"simplex.json"),
              audit=sha(out/"audit.json"),code=sha(Path(__file__)),variation={
                  str(b):{k:sum(r[k] for r in outputs if r["budget"]==b) for k in ("signed_varies","execution_varies")}
                  for b in sorted({r["budget"] for r in outputs})}))


if __name__=="__main__":
    main()
