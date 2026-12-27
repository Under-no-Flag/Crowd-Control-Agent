"""SOCP projections of both safety channels along a verified A5o ledger."""

import json
from types import SimpleNamespace

import numpy as np
from scipy.spatial import ConvexHull

from .decision_geometry import csv_out, load_xz, replay
from ..experiments.relaxation import inputs, Joint, LayeredModel, rep, split_margin
from ..provenance import write


def surface(env, ids):
    """Joint support, including the exact coordinate directions and two planar sections of the unit sphere."""
    import clarabel
    from scipy import sparse

    ix = list(dict.fromkeys([*env.idx, *ids]))
    n = len(ix)
    f = np.linalg.cholesky(env.K[np.ix_(ix, ix)])
    target = f[[ix.index(i) for i in ids]]
    obs = f[[ix.index(i) for i in env.idx]]
    a = np.vstack([obs[env.upper], -obs, np.zeros(n), np.eye(n)])
    b = np.r_[
        (env.y + env.upper_noise)[env.upper], env.noise - env.y, env.B, np.zeros(n)
    ]
    m = len(a) - n - 1
    cones = ([clarabel.NonnegativeConeT(m)] if m else []) + [
        clarabel.SecondOrderConeT(n + 1)
    ]
    settings = clarabel.DefaultSettings()
    settings.verbose = False
    solver = clarabel.DefaultSolver(
        sparse.csc_matrix((n, n)), np.zeros(n), sparse.csc_matrix(a), b, cones, settings
    )
    i = np.arange(480) + 0.5
    z = 1 - 2 * i / len(i)
    angle = (i - 0.5) * np.pi * (3 - np.sqrt(5))
    r = np.sqrt(1 - z * z)
    t = np.arange(96) * np.pi / 48
    x, y, zero = np.cos(t), np.sin(t), np.zeros_like(t)
    pts = []
    for direction in np.vstack(
        (
            np.eye(3),
            -np.eye(3),
            np.c_[r * np.cos(angle), r * np.sin(angle), z],
            np.c_[x, y, zero],
            np.c_[x, zero, y],
        )
    ):
        solver.update(q=-direction @ target)
        res = solver.solve()
        v = np.asarray(res.x)
        if (
            str(res.status) not in ("Solved", "AlmostSolved")
            or np.linalg.norm(v) > env.B + 1e-6
            or np.max(a[:m] @ v - b[:m], initial=0.0) > 1e-6
        ):
            raise ValueError("Invalid RKHS support witness")
        pts.append(target @ v)
    pts = np.asarray(pts)
    bounds = np.array([[-env.support(j, -1), env.support(j)] for j in ids])
    err = float(np.max(abs(np.c_[pts.min(axis=0), pts.max(axis=0)] - bounds)))
    if err > 2e-6:
        raise ValueError(f"Axis support mismatch {err}")
    pts = np.unique(pts.round(7), axis=0)
    hull = ConvexHull(pts)
    pts = pts[hull.vertices]
    hull = ConvexHull(pts)
    return dict(
        pts=pts.tolist(),
        faces=hull.simplices.tolist(),
        bounds=bounds.tolist(),
        normals=hull.equations[:, :3].round(5).tolist(),
        volume=float(hull.volume),
        error=err,
    )


def report(args, spec, p):
    if (
        p["simulation"]
        or args.out is None
        or spec["history"] != "fzm1-v07"
        or spec["track"] != "n15"
        or spec["worlds"] != [9, 13, 19]
        or spec["action"] != "u2"
        or args.workers
        or args.assessment
        or args.policy
        or args.initializer
        or args.frozen_workspace
    ):
        raise ValueError("Expected the registered offline V4 geometry example")
    options = SimpleNamespace(
        workspace=args.workspace,
        out=args.workspace / spec["replay"],
        reference=args.workspace / spec["cache"],
    )
    (job,) = [
        j
        for j in rep.jobs(options, dict(p, budget_order=[32]), True)
        if j[0]["history"] == spec["history"] and j[0]["track"] == spec["track"]
    ]
    t, macro, cache = inputs(job)
    cfg = job[3]
    anchors = load_xz(options.out / "input/anchor.xz", p["anchor_sha256"])
    (anchor,) = [
        a
        for a in anchors
        if (a["history"], a["tag"], a["method"]) == (t.history_id, "n15", "A5o")
    ]
    run, _ = replay(t, macro, job[-1], anchor, cfg)
    d = run["decision"]
    keys = list(map(tuple, anchor["calls"]))
    if d["search_q"] != 28 or d["action"] != "u2" or d["confirm_q"] != 4:
        raise ValueError("Unexpected decision")
    action = spec["action"]
    models = [
        cls(t, macro, soft=tuple(cfg["soft"]), radius=cfg["radius"])
        for cls in (LayeredModel, Joint)
    ]
    ids = [models[0].index[w, action] for w in spec["worlds"]]
    unseen = [
        models[0].index[w.world_id, action]
        for w in t.pool
        if (w.world_id, action, t.search_seeds[0]) not in keys[:28]
    ]
    if len(unseen) != 28:
        raise ValueError("Unexpected comparison set")
    folder = args.out / "figures/data"
    folder.mkdir(parents=True, exist_ok=True)
    frames = []
    metrics = []
    shapes = []
    memo = {}
    for n in range(29):
        frame = {
            "n": n,
            "key": keys[n - 1][:2] if n else None,
            "step": n in {s["n"] for s in run["steps"]},
        }
        if n:
            k = keys[n - 1]
            models = [m.hypothetical_update({k: cache[k]}) for m in models]
        h, b = models
        for g in "HS":
            e, tier, rad = h.safety_model(g, action)
            joint = b.model(g)
            if not e.feasible or not joint.feasible or max(e.B, joint.B) > h.radius_cap:
                raise ValueError("Unexpected loss of feasibility")
            meta = {
                "tier": tier,
                "radii": {a: float(h.safety_model(g, a)[2]) for a in t.actions},
                "shared": float(joint.B),
                "expanded": [a for a in t.actions if h.safety_model(g, a)[1] == 2],
            }
            for side, env in [("h", e), ("g", joint)]:
                key = (
                    g,
                    float(env.B),
                    tuple(env.idx),
                    tuple(env.y),
                    tuple(env.upper_noise),
                )
                if key not in memo:
                    mesh = surface(env, ids)
                    mesh["mean"] = float(
                        np.mean(
                            [env.support(j, 1) + env.support(j, -1) for j in unseen]
                        )
                    )
                    memo[key] = len(shapes)
                    shapes.append(mesh)
                meta[side] = memo[key]
            frame[g] = meta
            metrics.append(
                dict(
                    query=n,
                    world=k[0] if n else "",
                    action=k[1] if n else "",
                    channel=g,
                    tier=tier,
                    R_u2=rad,
                    R_u5=meta["radii"]["u5"],
                    R_global=joint.B,
                    **{
                        s + "_" + v: shapes[meta[s]][v]
                        for s in ("h", "g")
                        for v in ("mean", "volume", "error")
                    },
                )
            )
        frames.append(frame)
    checks = []
    for g, n in [("H", 7), ("S", 14)]:
        j, _, _ = h.samples[g][n - 1]
        k = keys[n - 1]
        prev = LayeredModel(
            t, macro, soft=tuple(cfg["soft"]), radius=cfg["radius"]
        ).hypothetical_update({k: cache[k] for k in keys[: n - 1]})
        old = prev.model(g).support(j)
        lower = h.samples[g][n - 1][1] - h.noise[g][j]
        if (
            frames[n - 1][g]["tier"]
            or lower <= old
            or frames[n][g]["expanded"] != [k[1]]
        ):
            raise ValueError("Conflict changed")
        checks.append(
            dict(query=n, channel=g, previous_upper=old, new_lower=float(lower))
        )
    confirm = [
        dict(
            world=w,
            action=u,
            safe=bool(cache[w, u, s].safe),
            cost=float(cache[w, u, s].J),
            margins=list(split_margin(cache[w, u, s], h.soft)),
        )
        for w, u, s in keys[28:]
    ]
    data = dict(
        history=t.history_id,
        track="n15",
        worlds=spec["worlds"],
        frames=frames,
        conflicts=checks,
        surfaces=shapes,
        confirm=confirm,
        box=anchor["box"],
        native_runs=0,
    )
    emit(folder, data)
    csv_out(folder / "evolution.csv", metrics)
    (folder / "projection.json").write_text(
        json.dumps(data, allow_nan=False, separators=(",", ":"))
    )
    write(folder / "decision.json", dict(checks=checks, decision=d, confirm=confirm))
    return dict(
        meshes=len(shapes), max_error=max(s["error"] for s in shapes), conflicts=checks
    )


def emit(folder, data):
    """Emit vector hulls, common orthographic camera and stepwise radius traces."""
    frames = data["frames"]
    meshes = data["surfaces"]
    mat = np.array([[91, 54, 0], [-27, 43, 105]])
    camera = np.cross(*mat)
    camera = camera / np.linalg.norm(camera)

    def points(x):
        return "--".join(f"({a:.4f},{b:.4f})" for a, b in x)

    def outline(p):
        return points(p[ConvexHull(p).vertices])

    for g, color in zip("HS", ["ocean", "sea"]):
        for j, n in enumerate((7, 14, 28)):
            row = frames[n][g]
            body = meshes[row["h"]]
            control = meshes[row["g"]]
            before = meshes[frames[(0, 7, 14)[j]][g]["h"]]
            p = np.array(body["pts"])
            xy = p @ mat.T
            old = np.array(before["pts"]) @ mat.T
            new = np.array(control["pts"]) @ mat.T
            lines = []

            def draw(style, ps):
                lines.append(r"\draw[" + style + "] " + outline(ps) + "--cycle;")

            draw("old", old)
            for f, normal in zip(body["faces"], body["normals"]):
                if normal @ camera < 0:
                    continue
                s = int(np.clip(78 - np.dot(normal, [-33, -27, 31]), 23, 99))
                lines.append(r"\facet{%s}{%d}{%s}" % (color, s, points(xy[f])))
            draw(color + "!83!ink,line width=.45pt", xy)
            if row["g"] != row["h"]:
                draw("comparison", new)
            lines.append(
                r"\widthbars{%s}{%.3f}{%.3f}" % (color, body["mean"], control["mean"])
            )
            (folder / f"{g}{n}.tex").write_text("\n".join(lines) + "\n")
        traces = []
        for name, style in [
            ("shared", "comparison"),
            ("u5", "other"),
            ("u2", color + ",line width=1.15pt"),
        ]:
            if g == "S" and name == "u5":
                continue
            curve = []
            for n, fr in enumerate(frames):
                v = fr[g]["shared"] if name == "shared" else fr[g]["radii"][name]
                if n:
                    curve.append((n, curve[-1][1]))
                curve.append((n, v))
            traces.append(r"\draw[" + style + "] " + points(curve) + ";")
        (folder / f"{g}trace.tex").write_text("\n".join(traces) + "\n")
    template = folder.parent / "view.template"
    if template.exists():
        (folder.parent.parent / "v4-hier.html").write_text(
            template.read_text().replace(
                "__DATA__", json.dumps(data, allow_nan=False, separators=(",", ":"))
            )
        )
