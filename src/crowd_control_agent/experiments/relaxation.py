"""Matched replay of A5o with joint versus arm-specific H/S relaxation."""

from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import patch
import json
import lzma
import numpy as np

from ..analysis import opportunity as op
from ..methods.assessment.paper_b_v2 import physres_v4 as v4
from ..methods.assessment.paper_b_v2.rkhs_socp_v4 import (
    LayeredModel,
    split_margin,
    compress,
)
from ..provenance import read, write, sha, digest
from . import opportunity_replay as rep
from .track_a.phase3_core import plain


class Joint(LayeredModel):
    """Counterfactual in a replay worker only. Keep the common prior, slabs and cap."""

    def model(self, g, action=None):
        env = super().model(g, action)
        if action is None and g in ("H", "S") and not env.feasible:
            env = self._inflate(env)
            self.models[g, None] = env
            # Joint radii must be recomputed on every update, even for unchanged arms.
            self._joint_infeasible = self._joint_infeasible - {g}
        return env

    def _joint_safety(self, g):
        return self.model(g) if g in ("H", "S") else super()._joint_safety(g)


def inputs(job):
    meta, part, public, cfg, _, _, cells = job
    row = part["tasks"][0]
    t = replace(rep.restore_task(row), certification_seeds=(), budget=meta["budget"])
    cache = {
        (t.pool[w].world_id, a, t.search_seeds[i]): rep.branch(y)
        for i, w, a, y in cells
    }
    if len(cache) != len(cells):
        raise ValueError("Duplicate key")
    return t, rep.get_macro(row, public, meta["n"]), cache


def replay(job):
    meta, _, _, cfg, *_ = job
    t, macro, cache = inputs(job)
    reg = rep.builtin_method_registry(
        include_v22=True, include_v3=True, include_v4=True
    )
    result = {}
    for name, cls in (("hier", LayeredModel), ("global", Joint)):
        with patch.object(v4, "LayeredModel", cls):
            result[name] = rep.decide(reg, "A5o", t, macro, cache.get, cfg, None)
    return plain(dict(meta, decisions=result))


def command(args, p):
    if (
        p["budget"] != 32
        or p["simulation"]
        or args.out is None
        or args.stage not in {"run", "diagnose", "report", "plan"}
        or (args.config and args.stage not in {"run", "diagnose"})
    ):
        raise ValueError("Only offline B=32 comparison with explicit output directory")
    folder = args.workspace / p["source"]
    presets = args.workspace / "config/experiments/presets"
    parent = read(presets / (p["parent"] + ".json"))
    options = SimpleNamespace(
        workspace=args.workspace, out=folder, reference=args.workspace / p["reference"]
    )
    jobs = list(rep.jobs(options, dict(parent, budget_order=[p["budget"]]), True))
    if len(jobs) != 92 or p["simulation"]:
        raise ValueError("Expected both tracks of 46 histories, offline only")
    out = args.out
    if args.stage == "plan":
        return dict(tasks=len(jobs), budget=p["budget"], native_runs=0)
    out.mkdir(parents=True, exist_ok=True)
    if args.stage == "run":
        if args.config and (
            read(args.config) != {"resume": True} or not (out / "extra.xz").exists()
        ):
            raise ValueError("Resume requires the validated incremental cache")
        if (out / "extra.xz").exists():
            add_cells(jobs, out / "extra.xz", folder)
            if args.config:
                jobs = [j for j in jobs if requires_run(out, j[0])]
        result = batch(out / "policy", jobs, replay, args.workers)
        gaps = []
        for f in sorted((out / "policy").glob("*.json")):
            r = read(f)
            for method, d in r["decisions"].items():
                if "gap" in d:
                    w, a, seed = d["gap"]
                    gaps.append(
                        dict(
                            scene=r["scene"],
                            method=method,
                            noise_tag=r["track"],
                            history_id=r["history"],
                            world_index=w,
                            action=a,
                            seed=seed,
                        )
                    )
        write(out / "gaps.json", gaps)
        return dict(result, missing=len(gaps))
    return analyse(args, p, jobs, folder, parent, presets)


def batch(folder, jobs, fn, workers):
    folder.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(max_workers=workers or 4) as pool:
        tasks = [pool.submit(fn, j) for j in jobs]
        for f in as_completed(tasks):
            r = f.result()
            write(folder / (r["history"] + "-" + r["track"] + ".json"), r)
    return dict(completed=len(tasks))


def requires_run(out, m):
    f = out / "policy" / (m["history"] + "-" + m["track"] + ".json")
    return not f.exists() or any("gap" in d for d in read(f)["decisions"].values())


def add_cells(jobs, path, folder):
    from .track_a import phase3_core as c
    from ..analysis.v4_projection import compact

    src = json.load(lzma.open(folder / "input/cells.json.xz"))
    mapping = {
        (m["scene"], m["track"], m["history"]): (
            rep.restore_task(part["tasks"][0]),
            cells,
        )
        for m, part, _, _, _, _, cells in jobs
    }
    for site, tag, h, w, a, seed, x in json.load(lzma.open(path)):
        t, cells = mapping[site, tag, h]
        c.checked(x, "cell_sha256")
        key = [tag, h, w, a, seed]
        if (
            key != [x[f] for f in c.CELL_FIELDS]
            or x["registration"] != src[site]["registration"]
            or x["simulation_threads"] != 1
            or x["platform"] != "linux"
            or t.pool[w].world_id != w
        ):
            raise ValueError("Wrong matched branch")
        k = [t.search_seeds.index(seed), w, a]
        v = compact(c.cache_result(x))
        prev = [r[3] for r in cells if r[:3] == k]
        if prev and prev != [v]:
            raise ValueError("Branch mismatch")
        if not prev:
            cells.append(k + [v])


def predict(args):
    job, keys, held, source = args
    meta, _, _, cfg, *_ = job
    t, macro, cache = inputs(job)
    search = [tuple(k) for k in keys if k[2] == t.search_seeds[0]]
    fixed = set((w, a) for w, a, s in search)
    if source.startswith("q"):
        search = search[: int(source[1:])]
    obs = {k: cache[k] for k in search}
    if len(obs) != len(search) or len(held) != len(t.pool):
        raise ValueError("Incomplete ledger or pool")
    models = [
        cls(
            t, macro, soft=tuple(cfg["soft"]), radius=cfg["radius"]
        ).hypothetical_update(obs)
        for cls in (LayeredModel, Joint)
    ]
    m, b = models
    state = {}
    for w, (key, seed, arms) in zip(t.pool, held, strict=True):
        if meta["track"] == "n00":
            continue
        if (
            key != digest(dict(w.features))
            or seed in t.search_seeds
            or seed != job[1]["tasks"][0]["certification_seeds"][0]
        ):
            raise ValueError(
                (meta["history"], w.world_id, key, digest(dict(w.features)), seed)
            )
        for a, margins in arms.items():
            h, s = split_margin(SimpleNamespace(facility_margins=margins), m.soft)
            state[w.world_id, a] = [min(float(compress(h)), 0.35), float(compress(s))]
    result = []
    screen = [v4.posterior(model, rep.Rule(**cfg["thresholds"]))[1] for model in models]
    for gi, g in enumerate(("H", "S")):
        joint = m.model(g)
        if not np.array_equal(joint.idx, b.model(g).idx) or not b.model(g).feasible:
            raise ValueError("Missing joint witness")
        for i, (w, a) in enumerate(m.cells):
            if (w, a) in fixed or a == "u0":
                continue
            target = state[w, a][gi] if state else None
            row = dict(
                channel=g,
                w=w,
                arm=a,
                truth=target,
                split=int(not joint.feasible),
                noise=float(m.noise[g][i]),
            )
            row.update(h_label=str(screen[0][i]), g_label=str(screen[1][i]))
            for name, model in zip(("h", "g"), models):
                env, tier, radius = model.safety_model(g, a)
                if name == "h":
                    row["tier"] = tier
                center = float(model.prior[g][i] + env.mean[i])
                if name == "g" and joint.feasible:
                    lo, hi = row["h_lo"], row["h_hi"]
                    if (
                        abs(center - row["h_center"]) > 1e-10
                        or radius != row["h_radius"]
                    ):
                        raise ValueError("Unexpected change without conflict")
                else:
                    lo, hi = map(float, model.interval(g, i))
                if not np.isfinite([lo, hi, center]).all() or lo > hi:
                    raise ArithmeticError("Invalid bounds")
                row.update(
                    {
                        name + "_lo": lo,
                        name + "_hi": hi,
                        name + "_center": center,
                        name + "_radius": float(radius),
                        name + "_cap": int(radius > model.radius_cap),
                    }
                )
            result.append(row)
    return dict(meta, source=source, search=len(search), values=result)


def analyse(args, p, jobs, folder, parent, presets):
    out = args.out
    path = folder / "input/anchor.xz"
    if sha(path) != parent["anchor_sha256"]:
        raise ValueError("Changed anchor")
    archived = {
        (a["history"], a["tag"]): a
        for a in json.load(lzma.open(path))
        if a["method"] == "A5o"
    }
    if args.stage == "diagnose":
        held = json.load(lzma.open(out / "held.xz"))
        if sha(out / "held.xz") != p["held_sha256"]:
            raise ValueError("Changed evaluation projection")
        source = "anchor"
        if args.config:
            if read(args.config) != {"ledger": "global"}:
                raise ValueError("Unexpected sensitivity option")
            source = "global"
            add_cells(jobs, out / "extra.xz", folder)
        for site, (index, hh) in held.items():
            bank = json.load(
                lzma.open(
                    args.workspace
                    / p["reference"]
                    / ("source/" + site + "_ta_val.json.xz")
                )
            )
            if index != bank["index"]:
                raise ValueError("Unexpected label bank")
        queue = []
        for j in jobs:
            m = j[0]
            h, tag = m["history"], m["track"]
            keys = (
                archived[h, tag]["calls"]
                if source == "anchor"
                else read(out / "policy" / (h + "-" + tag + ".json"))["decisions"][
                    "global"
                ]["calls"]
            )
            if source == "global" and requires_run(out, m):
                raise ValueError("Global policy has missing results")
            queue.append((j, keys, held[m["scene"]][1][h], source))
        if source == "anchor":
            for q in p["prefixes"]:
                batch(
                    out / f"q{q}",
                    [(*item[:-1], f"q{q}") for item in queue],
                    predict,
                    args.workers,
                )
        return batch(out / source, queue, predict, args.workers)
    if args.stage == "report":
        return report(args, p, jobs, folder, parent, presets, archived)
    raise ValueError("Expected run, diagnose or report")


def diffci(x, y, seed):
    """History-level paired percentile bootstrap. No pooling across tracks or sites."""
    if not len(x) or len(x) != len(y):
        raise ValueError("Paired histories required")
    d = np.subtract(x, y)
    lo, hi = np.quantile(
        np.random.default_rng(seed).choice(d, (10000, len(d))).mean(axis=1),
        [0.025, 0.975],
    )
    return dict(
        hier=float(np.mean(x)),
        joint=float(np.mean(y)),
        diff=float(d.mean()),
        lo=float(lo) if len(d) > 1 else None,
        hi=float(hi) if len(d) > 1 else None,
        less=int(sum(d < -1e-8)),
        more=int(sum(d > 1e-8)),
        tie=int(sum(abs(d) <= 1e-8)),
    )


def measurements(values):
    y = np.array([r["truth"] for r in values])
    channel = values[0]["channel"]
    result = {"n": len(y), "split": values[0]["split"]}
    for k in "hg":
        lower, u, z = [
            np.array([r[k + "_" + s] for r in values]) for s in ("lo", "hi", "center")
        ]
        stats = dict(
            width=u - lower,
            latent=u - lower - 2 * np.array([r["noise"] for r in values]),
            cap=[r[k + "_cap"] for r in values],
        )
        if y[0] is not None:
            stats.update(
                mae=abs(y - z),
                mid_mae=abs(y - (lower + u) / 2),
                rmse=(y - z) ** 2,
                coverage=(lower <= y) & (y <= u),
                false_safe=(u <= 0) & (y > 0),
                safe=u <= 0,
                miss_center=(z <= 0) & (y > 0),
                false_alarm=(z > 0) & (y <= 0),
                correct=(z > 0) == (y > 0),
                positive=y > 0,
                excess=np.maximum(y - u, 0) + np.maximum(lower - y, 0),
            )
            if channel == "H":
                stats.update(clipped_mae=abs(y - np.minimum(z, 0.35)), over=z > 0.35)
        for metric, v in stats.items():
            value = float(np.mean(v))
            result[k + "_" + metric] = value**0.5 if metric == "rmse" else value
    return result


def predict_tables(out, seed, sources):
    records = []
    for source in sources:
        files = sorted((out / source).glob("*.json"))
        if len(files) != 92:
            raise ValueError("Incomplete matched panel")
        for path in files:
            data = read(path)
            for g in "HS":
                values = [v for v in data["values"] if v["channel"] == g]
                for subset, panel in [
                    ("all", values),
                    (
                        "critical",
                        [
                            v
                            for v in values
                            if v["truth"] is not None
                            and -0.15 <= v["truth"] <= float(compress(0.15))
                        ],
                    ),
                    (
                        "within_cap",
                        [v for v in values if not v["h_cap"] and not v["g_cap"]],
                    ),
                    (
                        "narrow",
                        [
                            v
                            for v in values
                            if v["h_hi"] - v["h_lo"] < v["g_hi"] - v["g_lo"] - 1e-8
                        ],
                    ),
                    ("tier1", [v for v in values if v["tier"] == 1]),
                    ("tier2", [v for v in values if v["tier"] == 2]),
                ]:
                    if not panel:
                        continue
                    records.append(
                        dict(
                            ledger=source,
                            scene=data["scene"],
                            track=data["track"],
                            history=data["history"],
                            channel=g,
                            subset=subset,
                            **measurements(panel),
                        )
                    )
    summaries = []
    fields = ["ledger", "scene", "track", "channel", "subset"]
    for key in sorted(set(tuple(r[k] for k in fields) for r in records)):
        group = [r for r in records if tuple(r[k] for k in fields) == key]
        for k in group[0]:
            if k.startswith("h_"):
                summaries.append(
                    dict(
                        zip(fields, key),
                        metric=k[2:],
                        histories=len(group),
                        split=sum(r["split"] for r in group),
                        cells=sum(r["n"] for r in group),
                        **diffci(
                            [r[k] for r in group],
                            [r["g_" + k[2:]] for r in group],
                            seed,
                        ),
                    )
                )
    return records, summaries


def policy_tables(args, p, jobs, folder, parent, presets, archived):
    data = json.load(lzma.open(folder / "input/cells.json.xz"))
    truth = op.truth(
        args.workspace, parent, read(presets / "paper_b_stage25_selection.json"), data
    )
    results = []
    for m, part, *_ in jobs:
        h, tag = m["history"], m["track"]
        policy = read(args.out / "policy" / (h + "-" + tag + ".json"))["decisions"]
        saved = archived[h, tag]
        seed = part["tasks"][0]["search_seeds"][0]
        info = truth[m["scene"], h]
        for name, d in dict(policy, archived=saved).items():
            if "gap" in d:
                raise ValueError("Missing query in " + h + tag)
            box = d["box"]
            a, tr = op.st._action(
                dict(action="u0" if box else d["action"], conditional_thresholds=box),
                info[0],
                op.st.CONDITIONAL,
            )
            search = sum(k[2] == seed for k in d["calls"])
            q = len(d["calls"])
            row = op.score(m, name, info, a, tr, q, search, q - search, int(bool(box)))
            row.update(
                offer=box["action"] if box else d["action"],
                same_calls=int(d["calls"] == saved["calls"]),
                same_output=int(
                    box == saved["box"]
                    and (bool(box) or d["action"] == saved["action"])
                ),
            )
            results.append(row)
    summary = []
    for tag in ["n15", "n00"]:
        for site in ["fzm", "itw", "all"]:
            groups = {
                method: sorted(
                    [
                        r
                        for r in results
                        if r["track"] == tag
                        and (site == "all" or r["scene"] == site)
                        and r["method"] == method
                    ],
                    key=lambda r: r["history"],
                )
                for method in ("archived", "hier", "global")
            }
            for name in ("archived", "hier"):
                x, y = groups[name], groups["global"]
                for k in (
                    "issued",
                    "triggered",
                    "acted",
                    "EIR",
                    "ECR",
                    "EMR",
                    "saving",
                    "HAIR",
                    "viol",
                    "hard",
                    "rdr",
                    "wes",
                    "queries",
                    "search",
                    "confirm",
                ):
                    summary.append(
                        dict(
                            scene=site,
                            track=tag,
                            reference=name,
                            metric=k,
                            n=len(x),
                            **diffci(
                                [float(r[k]) for r in x],
                                [float(r[k]) for r in y],
                                p["bootstrap_seed"],
                            ),
                        )
                    )
    return results, summary


def save_csv(path, rows):
    import csv

    fields = list(dict.fromkeys(k for r in rows for k in r))
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def report(args, p, jobs, folder, parent, presets, archived):
    out = args.out
    records, summary = predict_tables(
        out,
        p["bootstrap_seed"],
        ["anchor", "global"] + [f"q{q}" for q in p["prefixes"]],
    )
    results, paired = policy_tables(args, p, jobs, folder, parent, presets, archived)
    for file, rows in (
        ("prediction", records),
        ("contrast", summary),
        ("decision", results),
        ("effect", paired),
    ):
        save_csv(out / (file + ".csv"), rows)
    audit_pool(args, parent, presets, archived, seed=p["bootstrap_seed"])
    export_results(args, p, parent)
    return dict(forecasts=len(records), scores=len(results))


def audit_pool(args, parent, presets, archived, seed):
    """Evaluate eligibility on unseen cells, then apply frozen policies on the whole n15 pool."""
    import gzip
    from collections import Counter
    from . import stage25_selection as st

    stage = read(presets / "paper_b_stage25_selection.json")
    original = json.load(gzip.open(args.workspace / parent["source_stage1"]))
    if (
        digest(original)
        != read(presets / "paper_b_qualification_replay.json")["projection_sha256"]
    ):
        raise ValueError("Invalid evaluation projection")
    rule = st.modes(stage)["M-Mitig"]
    rows = []
    screens = []
    for path in sorted((args.out / "anchor").glob("*-n15.json")):
        data = read(path)
        site, h = data["scene"], data["history"]
        panel = stage["panels"][site]
        raw = original[site]["histories"][h]
        soft = st.soft_metrics(raw["menu"], panel, "Tax-S")
        policies = read(args.out / "policy" / path.name)["decisions"]
        labels = {}
        for i, w in enumerate(raw["worlds"]):
            pairs = st.pair_panel([w], panel, soft)
            grades = {a: p.classify(rule)[0] for a, p in pairs.items()}
            labels.update({(i, a): g for a, g in grades.items()})
            for name, d in dict(policies, archived=archived[h, "n15"]).items():
                dec = dict(
                    action="u0" if d["box"] else d["action"],
                    conditional_thresholds=d["box"],
                )
                a, tr = st._action(dec, w["features"], st.CONDITIONAL)
                if name != "archived" and (a != "u0") != (i in d["ids"]):
                    raise ValueError("Trigger membership mismatch")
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
                    soft,
                    rule,
                )
                rows.append(
                    dict(
                        scene=site,
                        method=name,
                        w=i,
                        possible=int(bool(set(grades.values()) & op.OK)),
                        **y,
                    )
                )
        for ledger in ("anchor", "global"):
            values = read(args.out / ledger / path.name)["values"]
            for name in ("h", "g"):
                counts = Counter(dict(tp=0, fp=0, fn=0, tn=0, unknown=0))
                for v in values:
                    if v["channel"] != "H":
                        continue
                    label = labels[v["w"], v["arm"]]
                    pred = v[name + "_label"] in op.OK
                    if label == "?":
                        counts["unknown"] += 1
                    else:
                        counts[
                            ("t" if pred == (label in op.OK) else "f")
                            + ("p" if pred else "n")
                        ] += 1
                screens.append(
                    dict(ledger=ledger, scene=site, history=h, model=name, **counts)
                )
    paired = []
    for site in ("fzm", "itw"):
        histories = sorted(set(r["history_id"] for r in rows if r["scene"] == site))
        for metric in ("EIR", "HAIR", "viol", "hard", "rdr", "wes"):
            samples = []
            for method in ("archived", "global"):
                samples.append(
                    [
                        np.mean(
                            [
                                r[metric]
                                for r in rows
                                if r["history_id"] == h and r["method"] == method
                            ]
                        )
                        for h in histories
                    ]
                )
            paired.append(
                dict(
                    scene=site,
                    metric=metric,
                    n=len(histories),
                    **diffci(*samples, seed=seed),
                )
            )
    save_csv(args.out / "pool_effect.csv", paired)
    save_csv(args.out / "pool.csv", rows)
    save_csv(args.out / "screen.csv", screens)


def export_results(args, p, parent):
    from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
    from pathlib import Path
    from datetime import datetime, timezone
    import platform
    import scipy

    out = args.out
    for name in ["held", "extra", "native"]:
        f = out / (name + (".json" if name == "native" else ".xz"))
        if sha(f) != p[name + "_sha256"]:
            raise ValueError("Unexpected projection " + name)
    new = {r["cell_sha256"]: r["round"] for r in read(out / "native.json")}
    cells = []
    for scene, tag, h, w, a, seed, x in json.load(lzma.open(out / "extra.xz")):
        started = datetime.fromtimestamp(
            x["receipt"]["process"]["started_unix_ns"] / 1e9, timezone.utc
        )
        cells.append(
            dict(
                scene=scene,
                track=tag,
                history=h,
                w=w,
                action=a,
                seed=seed,
                started_utc=started.isoformat(),
                new=int(x["cell_sha256"] in new),
                round=new.get(x["cell_sha256"], 0),
                wall_s=x["sim_wall_s"],
                threads=x["simulation_threads"],
                digest=x["cell_sha256"],
            )
        )
    if len(new) != 13 or sum(r["new"] for r in cells) != len(new):
        raise ValueError("Missing native branches")
    save_csv(out / "cells.csv", cells)
    data = [
        "prediction.csv",
        "contrast.csv",
        "decision.csv",
        "effect.csv",
        "pool.csv",
        "screen.csv",
        "cells.csv",
        "native.json",
        "pool_effect.csv",
        "held.xz",
        "extra.xz",
    ]
    config = args.workspace / "config/experiments/presets"
    manifest = dict(
        inputs={f: sha(out / f) for f in data},
        parent=parent["id"],
        preset=p,
        versions=dict(
            python=platform.python_version(),
            numpy=np.__version__,
            scipy=scipy.__version__,
        ),
        code={
            f.name: sha(f)
            for f in (
                Path(__file__),
                Path(v4.__file__),
                Path(rep.__file__),
                Path(v4.__file__).with_name("rkhs_socp.py"),
                Path(v4.__file__).with_name("rkhs_socp_v4.py"),
                config / "paper_b_stage25_selection.json",
                config / "paper_b_relaxation.json",
            )
        },
        native_added=sum(c["new"] for c in cells),
    )
    write(out / "manifest.json", manifest)
    dest = args.workspace / p["archive"]
    dest.parent.mkdir(exist_ok=True, parents=True)
    with ZipFile(dest, "w") as z:
        for f in [out / k for k in data + ["manifest.json"]] + sorted(
            (out / "policy").glob("*.json")
        ):
            z.writestr(
                ZipInfo(f.relative_to(out).as_posix()),
                f.read_bytes(),
                compress_type=ZIP_DEFLATED,
            )
