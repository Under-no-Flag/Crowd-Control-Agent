"""Offline comparisons of cross-action sharing, using the same A5o search and checks."""

from types import SimpleNamespace
from unittest.mock import patch
import json
import lzma
import numpy as np
from scipy.spatial.distance import cdist
from ..provenance import read, write, sha, digest
from ..methods.assessment.paper_b_v2 import physres_v4 as v4
from ..methods.assessment.paper_b_v2.rkhs_socp_v4 import (
    LayeredModel,
    split_margin,
    compress,
)
from . import relaxation as rx, opportunity_replay as rep
from .track_a.phase3_core import plain


class Independent(LayeredModel):
    """Keep K_aa exactly, replace only K_ab for distinct actions, including u0."""

    constant = False

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        same = np.equal.outer(self.arms, self.arms)
        d = np.sqrt(3 / self.x.shape[1]) * cdist(self.x, self.x) / 0.85
        cross = 0.2 * (1 + d) * np.exp(-d) if self.constant else 0.0
        for k in self.kernels.keys() - {"delta", "J"}:
            self.kernels[k] = np.where(same, self.kernels[k], cross)


class Constant(Independent):
    constant = True


MODELS = {"signed": LayeredModel, "constant": Constant, "independent": Independent}


def replay(item):
    job, done = item
    t, macro, cache = rx.inputs(job)
    reg = rep.builtin_method_registry(
        include_v22=True, include_v3=True, include_v4=True
    )
    for name, cls in MODELS.items():
        if name in done and "gap" not in done[name]:
            continue
        with patch.object(v4, "LayeredModel", cls):
            done[name] = rep.decide(reg, "A5o", t, macro, cache.get, job[3], None)
    return plain(dict(job[0], decisions=done))


def filename(m):
    return m["history"] + "-" + m["track"] + ".json"


def command(args, p):
    out = args.out
    if out is None or p["simulation"] or args.config or p["budget"] != 32:
        raise ValueError("Expected explicit output and fixed offline comparison")
    presets = args.workspace / "config/experiments/presets"
    prev = read(presets / (p["parent"] + ".json"))
    folder = args.workspace / prev["source"]
    old = args.workspace / p["cache"]
    parent = read(presets / (prev["parent"] + ".json"))
    options = SimpleNamespace(
        workspace=args.workspace,
        out=folder,
        reference=args.workspace / prev["reference"],
    )
    jobs = list(rep.jobs(options, dict(parent, budget_order=[p["budget"]]), True))
    if len(jobs) != 92 or len({filename(j[0]) for j in jobs}) != 92:
        raise ValueError("Incomplete panel")
    if args.stage == "plan":
        return dict(tasks=len(jobs), models=list(MODELS), budget=p["budget"], native=0)
    if sha(old / "extra.xz") != prev["extra_sha256"]:
        raise ValueError("Prior receipt change")
    rx.add_cells(jobs, old / "extra.xz", folder)
    if (out / "extra.xz").exists():
        rx.add_cells(jobs, out / "extra.xz", folder)
    if args.stage == "report":
        if (
            sha(old / "held.xz") != prev["held_sha256"]
            or sha(folder / "input/anchor.xz") != parent["anchor_sha256"]
        ):
            raise ValueError("Changed evaluation inputs")
        for j in jobs:
            t, _, cache = rx.inputs(j)
            for d in read(out / "policy" / filename(j[0]))["decisions"].values():
                if any(
                    tuple(key) not in cache or key[2] not in t.search_seeds[:2]
                    for key in d["calls"]
                ):
                    raise ValueError("Unvalidated query")
        return report(args, p, jobs, parent, presets, folder, old)
    if args.stage == "run":
        queue = []
        for j in jobs:
            f = out / "policy" / filename(j[0])
            done = read(f)["decisions"] if f.exists() else {}
            if any(k not in done or "gap" in done[k] for k in MODELS):
                queue.append((j, done))
        rx.batch(out / "policy", queue, replay, args.workers)
        gaps = []
        for j in jobs:
            m = j[0]
            for name, d in read(out / "policy" / filename(m))["decisions"].items():
                if "gap" in d:
                    w, a, s = d["gap"]
                    gaps.append(
                        dict(
                            scene=m["scene"],
                            method=name,
                            noise_tag=m["track"],
                            history_id=m["history"],
                            world_index=w,
                            action=a,
                            seed=s,
                        )
                    )
        write(out / "gaps.json", gaps)
        return dict(updated=len(queue), missing=len(gaps))
    if args.stage == "diagnose":
        if (
            sha(old / "held.xz") != prev["held_sha256"]
            or sha(folder / "input/anchor.xz") != parent["anchor_sha256"]
        ):
            raise ValueError("Invalid holdout or search ledger")
        held = json.load(lzma.open(old / "held.xz"))
        anchor = {
            a["history"]: a["calls"]
            for a in json.load(lzma.open(folder / "input/anchor.xz"))
            if a["method"] == "A5o" and a["tag"] == "n15"
        }
        for site, (idx, _) in held.items():
            if (
                idx
                != json.load(
                    lzma.open(options.reference / "source" / (site + "_ta_val.json.xz"))
                )["index"]
            ):
                raise ValueError("Holdout bank mismatch")
        batch = [
            (j, anchor[j[0]["history"]], held[j[0]["scene"]][1][j[0]["history"]])
            for j in jobs
            if j[0]["track"] == "n15"
        ]
        return rx.batch(out / "test", batch, diagnose, args.workers)
    raise ValueError("Expected plan, run, diagnose or report")


def diagnose(item):
    from ..analysis.decision_geometry import transfer

    job, ledger, held = item
    meta, _, _, cfg, *_ = job
    t, macro, cache = rx.inputs(job)
    actions = t.actions[1:]
    if t.actions[0] != "u0" or len(actions) != 5 or len(t.pool) != 32:
        raise ValueError("Unexpected menu")
    models = {
        k: cls(t, macro, soft=tuple(cfg["soft"]), radius=cfg["radius"])
        for k, cls in MODELS.items()
    }
    base = models["signed"]
    cells = []
    targets = {}
    for w, (key, seed, arms) in zip(t.pool, held, strict=True):
        if (
            key != digest(dict(w.features))
            or seed in t.search_seeds
            or seed != job[1]["tasks"][0]["certification_seeds"][0]
        ):
            raise ValueError("Wrong evaluation order")
        i = w.world_id
        phis = []
        for a in actions:
            j = base.index[i, a]
            mm = arms[a]
            h, s = split_margin(SimpleNamespace(facility_margins=mm), base.soft)
            H, S = min(0.35, float(compress(h))), float(compress(s))
            targets[j] = {"H": H, "S": S}
            f = transfer(macro[i]["u0"], macro[i][a])
            phi = np.tanh(np.array([f["x"], f["y"], f["z"]]) / 0.25) / np.sqrt(3.0)
            phis.append(phi)
            cells.append(
                dict(
                    w=i,
                    arm=a,
                    p1=phi[0],
                    p2=phi[1],
                    p3=phi[2],
                    raw=max(mm.values()) - macro[i][a].margin,
                    H=H - base.prior["H"][j],
                    S=S - base.prior["S"][j],
                    truthH=H,
                    truthS=S,
                )
            )
        ix = [base.index[i, a] for a in actions]
        block = base.kernels["H"][np.ix_(ix, ix)]
        np.testing.assert_allclose(
            block,
            0.2 + 0.35 * np.array(phis) @ np.array(phis).T + 0.45 * np.eye(5),
            atol=1e-12,
        )
    same = np.equal.outer(base.arms, base.arms)
    for m in models.values():
        for g in ("H", "S", "effect", "J", "delta"):
            np.testing.assert_array_equal(m.kernels[g][same], base.kernels[g][same])
    search = {tuple(k): cache[tuple(k)] for k in ledger if k[2] == t.search_seeds[0]}
    if len(search) != sum(k[2] == t.search_seeds[0] for k in ledger):
        raise ValueError("Duplicate key")
    predictions = []
    # Fixed nonadaptive folds. Use only the other four actions at 8 worlds.
    rng = np.random.default_rng(int(digest(meta)[:16], 16))
    first = rng.choice(32, 8, replace=False)
    rest = rng.permutation(np.setdiff1d(np.arange(32), first))
    folds = [set(group) for group in np.r_[first, rest].reshape(4, 8)]
    for fold, arm in [(-1, None)] + [(k, a) for k in range(4) for a in actions]:
        train = folds[fold] if arm else set()
        for name, model in models.items():
            if arm is None:
                m = model.hypothetical_update(search)
                ids = [
                    j for j in targets if (*m.cells[j], t.search_seeds[0]) not in search
                ]
            else:
                m = model.hypothetical_update({})
                fit = [
                    j
                    for j in targets
                    if m.cells[j][0] in train and m.cells[j][1] != arm
                ]
                ids = [j for j in targets if m.cells[j][1] == arm]
                if len(fit) != 32 or len(ids) != 32:
                    raise ValueError("Bad fold")
                # Same compressed channel observations and right censoring as LayeredModel._append.
                for g in ("H", "S"):
                    m.samples[g] = [
                        (
                            j,
                            targets[j][g] - m.prior[g][j],
                            g == "H" and targets[j][g] > 0,
                        )
                        for j in fit
                    ]
            for g in ("H", "S"):
                for j in ids:
                    i, a = m.cells[j]
                    env, tier, rad = m.safety_model(g, a)
                    mid = float(m.prior[g][j] + env.mean[j])
                    if arm and name == "independent" and abs(env.mean[j]) > 1e-10:
                        raise ValueError("Unexpected transfer")
                    lo, hi = m.interval(g, j)
                    if not np.isfinite([mid, lo, hi]).all() or lo > hi:
                        raise ValueError("Invalid prediction")
                    predictions.append(
                        dict(
                            fold=fold,
                            test="query"
                            if arm is None
                            else "same"
                            if i in train
                            else "new",
                            w=i,
                            arm=a,
                            method=name,
                            channel=g,
                            truth=targets[j][g],
                            prior=m.prior[g][j],
                            center=mid,
                            lo=lo,
                            hi=hi,
                            tier=tier,
                            cap=int(rad > m.radius_cap),
                        )
                    )
    return plain(dict(meta, cells=cells, predictions=predictions, search=len(search)))


def association(data):
    """Ten distinct pairs per history. No sample size from overlapping action pairs."""
    from itertools import combinations
    from scipy.stats import rankdata

    pairs, stats = [], []
    arms = sorted({r["arm"] for r in data["cells"]})
    rows = {(r["w"], r["arm"]): r for r in data["cells"]}

    def column(a, k):
        return np.array([rows[i, a][k] for i in range(32)])

    phis = {
        a: np.stack([column(a, k) for k in ("p1", "p2", "p3")], axis=1) for a in arms
    }
    for g in ("raw", "H", "S"):
        slopes = []
        for a, b in combinations(arms, 2):
            dot = (phis[a] * phis[b]).sum(1)
            x, y = column(a, g), column(b, g)
            valid = min(x.std(), y.std()) > 1e-12
            corr = None
            if valid:
                product = (x - x.mean()) * (y - y.mean()) / (x.std() * y.std())
                corr = product.mean()
                slopes.append([dot - dot.mean(), product - corr])
            pairs.append(dict(channel=g, a=a, b=b, sim=dot.mean(), corr=corr))
        valid = [r for r in pairs if r["channel"] == g and r["corr"] is not None]
        x, y = ([r[k] for r in valid] for k in ("sim", "corr"))
        if len(x) < 3 or min(np.std(x), np.std(y)) < 1e-12:
            continue
        u, v = np.hstack(slopes)
        stats.append(
            dict(
                channel=g,
                n=len(x),
                pearson=np.corrcoef(x, y)[0, 1],
                spearman=np.corrcoef(rankdata(x), rankdata(y))[0, 1],
                within=np.corrcoef(u, v)[0, 1]
                if np.std(u) > 1e-12 and np.std(v) > 1e-12
                else None,
            )
        )
    return pairs, stats


def errors(rows):
    y, mid, lo, hi, tiers, cap = (
        [r[k] for r in rows] for k in ("truth", "center", "lo", "hi", "tier", "cap")
    )
    y, mid, lo, hi = map(np.array, (y, mid, lo, hi))
    limited = np.minimum(mid, 0.35) if rows[0]["channel"] == "H" else mid
    return dict(
        n=len(rows),
        mae=np.abs(mid - y).mean(),
        limited_mae=np.abs(limited - y).mean(),
        mse=((mid - y) ** 2).mean(),
        coverage=((lo <= y) & (y <= hi)).mean(),
        width=(hi - lo).mean(),
        false_safe=((hi <= 0) & (y > 0)).mean(),
        accuracy=((mid > 0) == (y > 0)).mean(),
        split=np.mean(np.array(tiers) > 0),
        cap=np.mean(cap),
    )


def diagnostics(out, jobs):
    from collections import defaultdict

    pairs, stats, cells, summary, records = [], [], [], [], []
    for m, *_ in jobs:
        if m["track"] != "n15":
            continue
        data = read(out / "test" / filename(m))
        key = dict(scene=m["scene"], history=m["history"])
        p, s = association(data)
        for dest, src in [
            (pairs, p),
            (stats, s),
            (cells, data["cells"]),
            (records, data["predictions"]),
        ]:
            dest.extend(dict(key, **r) for r in src)
        groups = defaultdict(list)
        for r in data["predictions"]:
            for a in ("all", r["arm"]):
                groups[r["test"], r["channel"], r["method"], a].append(r)
                if r["test"] == "new" and r["fold"] == 0:
                    groups["new_first", r["channel"], r["method"], a].append(r)
        for (test, g, name, a), rs in groups.items():
            summary.append(
                dict(key, test=test, channel=g, method=name, arm=a, **errors(rs))
            )
    return {
        "pair": pairs,
        "association": stats,
        "residual": cells,
        "prediction": summary,
        "detail": records,
    }


def policies(args, jobs, parent, presets, folder, old):
    from ..analysis import opportunity as op
    import gzip

    st = op.st
    stage = read(presets / "paper_b_stage25_selection.json")
    truth = op.truth(
        args.workspace,
        parent,
        stage,
        json.load(lzma.open(folder / "input/cells.json.xz")),
    )
    original = json.load(gzip.open(args.workspace / parent["source_stage1"]))
    hidden, pool = [], []
    for meta, *_ in jobs:
        site, h, tag = meta["scene"], meta["history"], meta["track"]
        info = truth[site, h]
        decisions = read(args.out / "policy" / filename(meta))["decisions"]
        if (
            decisions["signed"]
            != read(old / "policy" / filename(meta))["decisions"]["hier"]
        ):
            raise ValueError("A5o no longer matches paired run")
        if set(decisions) != set(MODELS):
            raise ValueError("Incomplete models")
        for name, d in decisions.items():
            if "gap" in d or not len(d["calls"]) <= meta["budget"]:
                raise ValueError("Incomplete policy or invalid billing")
            box = d["box"]
            dec = dict(action="u0" if box else d["action"], conditional_thresholds=box)
            a, tr = st._action(dec, info[0], st.CONDITIONAL)
            row = op.score(
                meta,
                name,
                info,
                a,
                tr,
                len(d["calls"]),
                d["search_q"],
                d["confirm_q"],
                int(bool(box)),
            )
            row.update(
                offer=d["action"],
                same_queries=int(d["calls"] == decisions["signed"]["calls"]),
                same_offer=int(
                    (d["action"], box)
                    == (decisions["signed"]["action"], decisions["signed"]["box"])
                ),
            )
            hidden.append(row)
            if tag == "n15":
                panel = stage["panels"][site]
                for i, w in enumerate(original[site]["histories"][h]["worlds"]):
                    pairs = st.pair_panel([w], panel, info[2])
                    y = st._score(
                        dict(
                            history_id=h,
                            decision=dec,
                            queries_used=len(d["calls"]),
                            solver_wall_s=0,
                        ),
                        w["features"],
                        st.CONDITIONAL,
                        pairs,
                        info[2],
                        info[3],
                    )
                    if (y["action"] != "u0") != (i in d["ids"]):
                        raise ValueError("Threshold mismatch")
                    pool.append(
                        dict(
                            scene=site,
                            track=tag,
                            history=h,
                            method=name,
                            w=i,
                            possible=int(
                                any(
                                    p.classify(info[3])[0] in op.OK
                                    for p in pairs.values()
                                )
                            ),
                            acted=int(y["action"] != "u0"),
                            **y,
                        )
                    )
    return {"hidden": hidden, "pool": pool}


def contrasts(tables, p):
    from collections import defaultdict

    results = []
    for table, fields, metrics in [
        ("association", ["scene", "channel"], ["pearson", "spearman", "within"]),
        (
            "prediction",
            ["scene", "test", "channel"],
            [
                "mae",
                "limited_mae",
                "mse",
                "coverage",
                "width",
                "false_safe",
                "accuracy",
                "split",
                "cap",
            ],
        ),
        (
            "hidden",
            ["scene", "track"],
            [
                "possible",
                "acted",
                "EIR",
                "ECR",
                "EMR",
                "HAIR",
                "false_act",
                "wrong",
                "miss",
                "viol",
                "hard",
                "rdr",
                "wes",
                "issued",
                "queries",
            ],
        ),
        (
            "pool",
            ["scene", "track"],
            [
                "possible",
                "acted",
                "EIR",
                "ECR",
                "EMR",
                "HAIR",
                "viol",
                "hard",
                "rdr",
                "wes",
            ],
        ),
    ]:
        groups = defaultdict(list)
        for r in tables[table]:
            if table == "prediction" and r["arm"] != "all":
                continue
            groups[tuple(r[k] for k in fields)].append(r)
        for key, sub in groups.items():
            for metric in metrics:
                values = defaultdict(lambda: defaultdict(list))
                for r in sub:
                    if r[metric] is not None:
                        values[r.get("method", "signed")][r["history"]].append(
                            r[metric]
                        )
                ids = sorted(values["signed"])

                def col(name):
                    if sorted(values[name]) != ids:
                        raise ValueError("Unmatched histories")
                    return np.array([np.mean(values[name][h]) for h in ids])

                for other in (
                    ["zero"] if table == "association" else ["constant", "independent"]
                ):
                    x = col("signed")
                    y = np.zeros_like(x) if other == "zero" else col(other)
                    result = rx.diffci(x, y, p["seed"])
                    result["estimate"] = result.pop("hier")
                    result["comparison"] = result.pop("joint")
                    results.append(
                        dict(
                            table=table,
                            **dict(zip(fields, key)),
                            metric=metric,
                            control=other,
                            n=len(ids),
                            **result,
                        )
                    )
    return results


def report(args, p, jobs, parent, presets, folder, old):
    from pathlib import Path
    from zipfile import ZipFile, ZIP_DEFLATED
    import platform
    import scipy
    from ..methods.assessment.paper_b_v2 import rkhs_socp, rkhs_socp_v4
    from ..analysis import decision_geometry, opportunity

    out = args.out
    if read(out / "gaps.json") or p["bootstrap"] != 10000:
        raise ValueError("Incomplete decisions or different CI design")
    tables = policies(args, jobs, parent, presets, folder, old)
    tables.update(diagnostics(out, jobs))
    tables["contrast"] = contrasts(tables, p)
    files = []
    for k, rows in tables.items():
        path = out / (k + ".csv")
        rx.save_csv(path, rows)
        files.append(path)
    files += sorted((out / "policy").glob("*.json")) + [out / "gaps.json"]
    if (out / "extra.xz").exists():
        files += [out / "extra.xz", out / "native.json"]
    code = [
        Path(m.__file__)
        for m in [
            rx,
            v4,
            rep,
            rkhs_socp,
            rkhs_socp_v4,
            decision_geometry,
            opportunity,
            opportunity.st,
        ]
    ] + [Path(__file__)]
    inputs = [
        folder / "input/cells.json.xz",
        folder / "input/anchor.xz",
        old / "held.xz",
        old / "extra.xz",
        args.workspace / parent["source_stage1"],
        presets / "paper_b_stage25_selection.json",
        presets / "paper_b_relaxation.json",
    ]
    write(
        out / "manifest.json",
        dict(
            preset=p,
            python=platform.python_version(),
            numpy=np.__version__,
            scipy=scipy.__version__,
            inputs={str(f.relative_to(args.workspace)): sha(f) for f in inputs},
            code={f.name: sha(f) for f in code},
            results={str(f.relative_to(out)): sha(f) for f in files},
        ),
    )
    target = args.workspace / p["archive"]
    target.parent.mkdir(exist_ok=True, parents=True)
    with ZipFile(target, "w", ZIP_DEFLATED) as z:
        for f in files + [out / "manifest.json"]:
            z.write(f, f.relative_to(out))
    return dict(tables={k: len(v) for k, v in tables.items()}, archive=sha(target))
