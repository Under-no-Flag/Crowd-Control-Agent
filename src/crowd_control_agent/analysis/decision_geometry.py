"""Offline geometry diagnostics. Observe original A5o decisions without changing the solver."""

import csv
import io
from zipfile import ZipFile
from dataclasses import replace
import json
import lzma
import sys

import numpy as np

from ..provenance import read, sha, digest
from ..methods.assessment.paper_b_v2 import physres_v4
from ..methods.assessment.paper_b_v2.registry import builtin_method_registry
from ..experiments.opportunity_replay import decide, plain
from ..experiments.v4_replay import get_macro
from .v4_panels import read_bank, restore_task, branch


def load_xz(path, key):
    if sha(path) != key:
        raise ValueError(f"Changed replay input {path.name}")
    with lzma.open(path) as f:
        return json.load(f)


def csv_out(dest, records):
    with dest.open("w", newline="", encoding="utf8") as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)


def transfer(base, action):
    """Return raw kernel coordinates plus the alternative axis for the exact fold."""
    b, v = base.facility_margins, action.facility_margins
    j = max(sorted(b), key=b.get)
    other = [k for k in b if k != j]
    x = b[j] - v[j]
    y = max(v[k] - b[k] for k in other)
    alt = max(v[k] for k in other) - b[j]
    z = action.margin - base.margin
    if abs(base.margin - b[j]) > 1e-8 or abs(z - max(-x, alt)) > 1e-8 or alt > y + 1e-8:
        raise ValueError("Inconsistent facility maxima")
    return dict(
        x=x,
        y=y,
        alternative=alt,
        z=z,
        old=j,
        new=max(sorted(v), key=v.get),
        switched=int(z + x > 1e-6),
        worse=int(x > 1e-6 and z > 1e-6),
    )


def replay(t, macro, sub, anchor, cfg):
    # The registered solver returns the winning score only. Observe its full local
    # vector at return time in this thread, without a second scoring implementation.
    history = t.history_id
    cache = {(t.pool[w].world_id, u, t.search_seeds[i]): row for i, w, u, row in sub}
    snapshots = {}
    ranks = []
    models = {}

    def capture(frame, event, result):
        if event != "return" or result is None:
            return
        if frame.f_code is physres_v4.designs.__code__:
            v = frame.f_locals
            model = v["model"]
            n = len(model.observations)
            if n in (6, 7):
                models[n] = model
            best = result[0] if result else None
            snapshots[n] = dict(
                n=n,
                action=best.action if best else "",
                grade=best.grade if best else "",
                covered=len(best.worlds) if best else 0,
                worlds=list(best.worlds) if best else [],
                box=best.box if best else {},
                witnesses=list(best.witnesses) if best else [],
                radii={u: model.safety_model("H", u)[2] for u in t.actions},
                measured=[[w, u] for w, u, _ in model.observations],
            )
        elif frame.f_code is physres_v4.next_query.__code__:
            v = frame.f_locals
            model = v["model"]
            n = len(model.observations)
            for j, ix in enumerate(v["ix"]):
                if not v["ok"][j]:
                    continue
                w, u = model.cells[ix]
                ranks.append(
                    dict(
                        n=n,
                        world=w,
                        action=u,
                        cost=int(v["cost"][j]),
                        gain=float(v["rank"][j]),
                        chosen=int(v["at"] == j),
                    )
                )

    reg = builtin_method_registry(include_v22=True, include_v3=True, include_v4=True)

    def lookup(key):
        return branch(cache[key])

    prev = sys.getprofile()
    try:
        sys.setprofile(capture)
        decision = plain(
            decide(
                reg,
                "A5o",
                replace(t, budget=32, certification_seeds=()),
                macro,
                lookup,
                cfg,
                None,
            )
        )
    finally:
        sys.setprofile(prev)
    if (
        list(map(list, decision["calls"])) != anchor["calls"]
        or decision["status"] != "pass"
        or json.loads(json.dumps(decision["box"])) != anchor["box"]
    ):
        raise ValueError(f"Replay mismatch in {history}")
    for q in ranks:
        if q["chosen"]:
            i = q["n"] + q["cost"] - 1
            if [q["world"], q["action"]] != anchor["calls"][i][:2]:
                raise ValueError("Score winner differs from paid query")
    if len([r for r in ranks if r["chosen"]]) + 1 != len(snapshots):
        raise ValueError("Incomplete gain trace")
    return dict(
        steps=list(snapshots.values()),
        ranks=ranks,
        decision=decision,
        features={w.world_id: dict(w.features) for w in t.pool},
    ), models


def gather(root, spec, p, folder):
    configs = root / "config/experiments/presets"
    protocol = read(configs / "paper_b_v4_replay.json")
    stage = read(configs / "paper_b_stage25_selection.json")
    cache = root / spec["cache"]
    inputs = root / spec["replay"] / "input"
    public = cache / "verified/public"
    keys = read(public / "manifest.json")["macros"]
    track = spec["track"]
    anchor = {
        x["history"]: x
        for x in load_xz(inputs / "anchor.xz", p["anchor_sha256"])
        if x["tag"] == track and x["method"] == "A5o"
    }
    cells = load_xz(inputs / "cells.json.xz", p["cells_sha256"])
    with ZipFile(root / p["archive"]) as archive:
        (heldout,) = [
            r
            for r in csv.DictReader(
                io.StringIO(archive.read("history.csv").decode("utf-8-sig"))
            )
            if r["history"] == spec["active"]
            and r["track"] == track
            and r["budget"] == "32"
            and r["method"] == "A5o"
        ]
        if (
            heldout["triggered"] != "False"
            or heldout["issued"] != "1"
            or heldout["action"] != "u0"
        ):
            raise ValueError("Held-out decision changed")
    points = []
    traces = {}
    for bank in p["validation"]:
        scene = bank[:3]
        data = read_bank(cache / "source", bank, protocol["archive_sha256"][bank])
        for part in data["parts"]:
            if part["tag"] != track:
                continue
            row = part["tasks"][0]
            k = digest(row)
            if sha(public / (k + ".json.gz")) != keys[k]:
                raise ValueError("Macro mismatch")
            t = restore_task(row)
            macro = get_macro(row, public)
            h = t.history_id
            for w, values in macro.items():
                for u in t.actions[1:]:
                    points.append(
                        dict(
                            scene=scene,
                            history=h,
                            world=w,
                            action=u,
                            **transfer(values["u0"], values[u]),
                        )
                    )
            if h not in (spec["slice"], spec["active"]):
                continue
            settings = dict(
                protocol,
                thresholds=stage["anchor"],
                soft=stage["panels"][scene]["soft"],
                radius=stage["calibrated_radii"][t.scene_id],
                focus_after=stage["focus_after"],
                focus_share=stage["focus_share"],
            )
            result, models = replay(
                t, macro, cells[scene]["cells"][track][h], anchor[h], settings
            )
            csv_out(folder / (h + "-scores.csv"), result.pop("ranks"))
            if h == spec["slice"]:
                result["geometry"] = geometry(models)
            else:
                result["heldout"] = heldout
            traces[h] = result
    if len(points) != 7360 or set(traces) != {spec["slice"], spec["active"]}:
        raise ValueError("Incomplete geometry inputs")
    csv_out(folder / "transfer.csv", points)
    (folder / "traces.json").write_text(json.dumps(traces, indent=1, allow_nan=False))


def joint_projection(env, xyz):
    """Support points of the constrained RKHS projection, retaining all six slabs."""
    import clarabel
    from scipy import sparse

    indices = list(dict.fromkeys([*env.idx, *xyz]))
    size = len(indices)
    factor = np.linalg.cholesky(env.K[np.ix_(indices, indices)])
    target = factor[[indices.index(j) for j in xyz]]
    observed = factor[[indices.index(j) for j in env.idx]]
    A = np.vstack([observed, -observed, np.zeros(size), np.eye(size)])
    b = np.r_[env.y + env.upper_noise, env.noise - env.y, env.B, np.zeros(size)]
    cones = [
        clarabel.NonnegativeConeT(2 * len(observed)),
        clarabel.SecondOrderConeT(size + 1),
    ]
    settings = clarabel.DefaultSettings()
    settings.verbose = False
    solver = clarabel.DefaultSolver(
        sparse.csc_matrix((size, size)),
        np.zeros(size),
        sparse.csc_matrix(A),
        b,
        cones,
        settings,
    )
    samples = []
    for i in range(900):
        z = 1 - 2 * (i + 0.5) / 900
        r = np.sqrt(1 - z * z)
        theta = np.pi * (3 - np.sqrt(5)) * i
        direction = np.array([r * np.cos(theta), r * np.sin(theta), z])
        solver.update(q=-direction @ target)
        result = solver.solve()
        w = np.array(result.x)
        if (
            str(result.status) not in ("Solved", "AlmostSolved")
            or np.linalg.norm(w) > env.B + 1e-6
            or np.max(abs(observed @ w - env.y) - env.noise) > 1e-6
        ):
            raise ValueError("Invalid projected support point")
        samples.append((target @ w).tolist())
    return samples


def geometry(models):
    old, new = models[6], models[7]
    e = old.model("H")
    recovered, tier, r = new.safety_model("H", "u5")
    idx = new.index[17, "u5"]
    if (
        tier != 2
        or list(recovered.idx) != [idx]
        or not e.feasible
        or new.model("H").feasible
    ):
        raise ValueError("Expected joint to single-arm transition")
    xyz = [old.index[17, u] for u in ("u2", "u4", "u5")]
    xyz2 = [new.index[w, "u5"] for w in (0, 4, 17)]
    ranges = {}
    for n, model in models.items():
        ranges[n] = {}
        for u in model.task.actions:
            env, _, _ = model.safety_model("H", u)
            j = model.index[17, u]
            ranges[n][u] = [-env.support(j, -1), env.support(j)]
    return dict(
        radius=e.B,
        recovered=r,
        lower=(recovered.y - recovered.noise).item(),
        upper=(recovered.y + recovered.upper_noise).item(),
        joint=e.K[np.ix_(xyz, xyz)].tolist(),
        points=joint_projection(e, xyz),
        individual=recovered.K[np.ix_(xyz2, xyz2)].tolist(),
        ranges=ranges,
    )


def command(args, p):
    spec = read(args.config)
    if spec.get("report") == "v4_geometry":
        from .v4_geometry import report
        return report(args, spec, p)
    if spec.get("report") == "rkhs_evolution":
        from .rkhs_evolution import report

        return report(args, spec, p)
    if (
        spec.get("slice") != "fzm1-v09"
        or spec.get("active") != "fzm1-v14"
        or spec.get("track") != "n15"
        or p["simulation"] is not False
        or args.out is None
        or spec["report"] != "decision_geometry"
        or set(spec)
        != {"report", "cache", "replay", "maps", "flows", "track", "slice", "active"}
        or any(
            getattr(args, k, None) is not None
            for k in (
                "assessment",
                "initializer",
                "policy",
                "workers",
                "frozen_workspace",
            )
        )
    ):
        raise ValueError("Expected offline decision geometry report and --out")
    folder = args.out
    folder.mkdir(parents=True, exist_ok=True)
    gather(args.workspace, spec, p, folder)
    from .geometry_figures import render

    render(args.workspace, spec, folder)
    return dict(native_runs=0, report=str(folder))
