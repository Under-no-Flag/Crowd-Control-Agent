"""Compare a joint and a per-action relaxation at one fixed, paid query prefix."""

import json
from itertools import product

import numpy as np
from scipy.spatial import ConvexHull

from ..experiments.v4_replay import get_macro
from ..methods.assessment.paper_b_v2.rkhs_socp import Envelope
from ..provenance import read, sha, digest
from .decision_geometry import csv_out, load_xz, joint_projection, replay
from .v4_panels import read_bank, restore_task


def load_prefix(root, spec, protocol):
    cfg = root / "config/experiments/presets"
    params = read(cfg / "paper_b_v4_replay.json")
    stage = read(cfg / "paper_b_stage25_selection.json")
    archive = root / spec["cache"]
    bank = "fzm_ta_val"
    batch = read_bank(archive / "source", bank, params["archive_sha256"][bank])
    hid = "fzm1-v09"
    (row,) = [
        p["tasks"][0]
        for p in batch["parts"]
        if p["tag"] == "n15" and p["tasks"][0]["history_id"] == hid
    ]
    public = archive / "verified/public"
    key = digest(row)
    if (
        sha(public / (key + ".json.gz"))
        != read(public / "manifest.json")["macros"][key]
    ):
        raise ValueError("Unexpected macro data")
    task = restore_task(row)
    settings = dict(
        params,
        thresholds=stage["anchor"],
        soft=stage["panels"]["fzm"]["soft"],
        radius=stage["calibrated_radii"][task.scene_id],
        focus_after=stage["focus_after"],
        focus_share=stage["focus_share"],
    )
    inputs = root / spec["replay"] / "input"
    cells = load_xz(inputs / "cells.json.xz", protocol["cells_sha256"])["fzm"]["cells"][
        "n15"
    ][hid]
    (anchor,) = [
        a
        for a in load_xz(inputs / "anchor.xz", protocol["anchor_sha256"])
        if a["tag"] == "n15" and a["method"] == "A5o" and a["history"] == hid
    ]
    _, models = replay(task, get_macro(row, public), cells, anchor, settings)
    return models[7], anchor["calls"][:7]


def prefix_env(env, n):
    return Envelope(
        env.K, env.idx[:n], env.y[:n], env.noise[:n], env.B, env.upper_noise[:n]
    )


def limits(env, j):
    """Check the production upper and lower support values against feasible witnesses."""
    ends = []
    for sign in (-1, 1):
        dual, primal, _ = env.support(j, sign, audit=True)
        if abs(dual - primal) > 2e-6:
            raise ArithmeticError(f"Unconfirmed support at {j}: {dual - primal}")
        ends.append(float(sign * dual))
    return ends


def compare(model):
    env = model.model("H")
    if len(env.idx) != 7 or not np.array_equal(env.noise, env.upper_noise):
        raise ValueError("Expected seven bilateral hard-channel constraints")
    prior, three, six, seven = [prefix_env(env, i) for i in (0, 3, 6, 7)]
    shared = model._inflate(seven)
    arms = model.task.actions
    separate = {a: model.safety_model("H", a)[0] for a in arms}
    if (
        not six.feasible
        or seven.feasible
        or not shared.feasible
        or [a for a in arms if separate[a].B > env.B] != ["u5"]
    ):
        raise ValueError("The specified relaxation event is absent")
    widths = []
    for j, (w, a) in enumerate(model.cells):
        row = dict(world=w, action=a, measured=int(j in env.idx))
        for name, e in [("before", six), ("global", shared), ("hier", separate[a])]:
            lo, hi = limits(e, j)
            row.update({name + "_lo": lo, name + "_hi": hi, name + "_width": hi - lo})
        widths.append(row)
    other = [
        r
        for r in widths
        if not r["measured"] and r["action"] in ("u1", "u2", "u3", "u4")
    ]
    means = {
        k: float(np.mean([r[k + "_width"] for r in other]))
        for k in ("before", "global", "hier")
    }
    stats = dict(
        n=len(other),
        mean_width=means,
        reduction=1 - means["hier"] / means["global"],
        narrower=sum(r["hier_width"] < r["global_width"] for r in other),
    )
    top = [model.index[17, a] for a in ("u2", "u4", "u5")]
    bottom = [model.index[0, "u2"], model.index[0, "u4"], top[-1]]
    if (
        env.idx[2] != top[1]
        or env.idx[5] != top[0]
        or env.idx[6] != top[2]
        or any(j in env.idx for j in bottom[:2])
    ):
        raise ValueError("Wrong observation order")
    panels = {}
    for label, e in [
        ("a", prior),
        ("b", three),
        ("c", six),
        ("reference", six),
        ("e", shared),
    ]:
        idx = bottom if label in ("e", "reference") else top
        if len(e.idx):
            points = joint_projection(e, idx)
        else:
            # Closed form for the projected ball without any observations.
            i = np.arange(900) + 0.5
            z = 1 - 2 * i / 900
            angle = (i - 0.5) * np.pi * (3 - np.sqrt(5))
            r = np.sqrt(1 - z * z)
            directions = np.column_stack((r * np.cos(angle), r * np.sin(angle), z))
            K = e.K[np.ix_(idx, idx)]
            kd = directions @ K
            points = (
                e.B * kd / np.sqrt((kd * directions).sum(axis=1))[:, None]
            ).tolist()
        panels[label] = dict(
            points=points,
            bounds=[
                limits(e, j)
                if len(e.idx)
                else [-e.B * np.sqrt(e.K[j, j]), e.B * np.sqrt(e.K[j, j])]
                for j in idx
            ],
        )
    # The separated projection has one scalar coordinate per independent action.
    box = [limits(separate[model.cells[j][1]], j) for j in bottom]
    panels["f"] = dict(points=list(product(*box)), bounds=box)
    for d in panels.values():
        d["volume"] = ConvexHull(d["points"]).volume
    a, b, c = [panels[k]["volume"] for k in "abc"]
    if not a > b > c or not env.y[6] - env.noise[6] > panels["c"]["bounds"][2][1]:
        raise ArithmeticError("Unexpected projection")
    return widths, dict(
        planes=panels,
        mean_comparison=stats,
        radius=dict(
            initial=env.B,
            joint_min=float(np.linalg.norm(seven.theta)),
            joint=shared.B,
            local=separate["u5"].B,
            factor=model.inflate_alpha,
        ),
        constraints=[
            dict(
                world=model.cells[j][0],
                action=model.cells[j][1],
                lower=float(lo),
                upper=float(hi),
            )
            for j, lo, hi in zip(env.idx, env.y - env.noise, env.y + env.upper_noise)
        ],
    )


def report(args, spec, p):
    if (
        p["simulation"] is not False
        or set(spec) != {"cache", "replay", "report"}
        or args.out is None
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
        raise ValueError("Expected an offline comparison report")
    model, calls = load_prefix(args.workspace, spec, p)
    rows, summary = compare(model)
    folder = args.out / "figures/data"
    folder.mkdir(parents=True, exist_ok=True)
    csv_out(folder / "intervals.csv", rows)
    tikz_geometry(folder, summary)
    summary.update(
        queries=calls,
        history=model.task.history_id,
        track="n15",
        channel="H",
        native_runs=0,
    )
    (folder / "geometry.json").write_text(json.dumps(summary, allow_nan=False))
    return {k: v for k, v in summary.items() if k != "planes"}


def path(coords):
    return "--".join("(" + ",".join(f"{v:.5f}" for v in p) + ")" for p in coords)


def outline(p):
    return p[ConvexHull(p).vertices]


def tikz_geometry(folder, summary):
    """Emit orthographic faces and true x-y projections for the six-panel TikZ source."""
    top = np.array([[14, 7, 0], [-3, 5.3, 12.0]])
    comparison = np.array([[17, 9, 0], [-3.5, 6.5, 11.0]])
    reference = np.array(summary["planes"]["reference"]["points"])
    (folder / "reference-foot.tex").write_text(
        r"\footprint{" + path(outline(reference[:, :2] / 0.50)) + "}\n"
    )
    for step in "abcef":
        is_top = step in "abc"
        transform = top if is_top else comparison
        view = np.cross(*transform)
        origin = np.array([0, 0, 0 if is_top else 0.745])
        scale = (
            np.array([0.17, 0.17, 0.17]) if is_top else np.array([0.50, 0.50, 0.065])
        )
        pts = (np.array(summary["planes"][step]["points"]) - origin) / scale
        hull = ConvexHull(pts)
        lines = []
        base = "sea" if step == "f" else "rust" if step == "e" else "ocean"
        for face, normal in zip(hull.simplices, hull.equations[:, :3]):
            if normal @ view <= 0:
                continue
            poly = pts[face]
            # The measured slab faces are emphasized separately below.
            if is_top and (
                (step in "bc" and normal[1] < -0.99999)
                or (step == "c" and normal[0] > 0.99999)
            ):
                continue
            shade = int(np.clip(68 - normal @ [-28, -17, 30], 25, 96))
            lines.append(r"\facet{%s}{%d}{%s}" % (base, shade, path(poly)))
        if is_top:
            for axis, sgn, col in [(1, -1, "cyanFace"), (0, 1, "goldFace")]:
                if step == "a" or step == "b" and axis == 0:
                    continue
                edge = pts[sgn * pts[:, axis] > max(sgn * pts[:, axis]) - 1e-5]
                idx = ConvexHull(np.delete(edge, axis, axis=1)).vertices
                lines.append(r"\cutface{%s}{%s}" % (col, path(edge[idx])))
        silhouette = outline(pts @ transform.T)
        lines.append(
            r"\draw[%s!85!ink,line width=.48pt] %s--cycle;"
            % (base, path_points_mm(silhouette))
        )
        (folder / (step + "-body.tex")).write_text("\n".join(lines) + "\n")
        # Dashed reference and the actual plan view share a fixed scale.
        (folder / (step + "-foot.tex")).write_text(
            r"\footprint{" + path(outline(pts[:, :2])) + "}\n"
        )
        if step in ("a", "c"):
            (folder / (step + "-outline.tex")).write_text(
                r"\draw[ghost] " + path_points_mm(silhouette) + "--cycle;\n"
            )


def path_points_mm(points):
    return "--".join(f"({x:.5f}mm,{y:.5f}mm)" for x, y in points)
