"""Render section 5.3 from the audited tables only, with the shared journal style."""

import csv
import hashlib
import io
import json
import runpy
from zipfile import ZipFile

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

BLUE = "#16547A"
TEAL = "#168278"
OCHRE = "#A56014"
GREY = "#536678"
BUDGETS = [12, 16, 24, 32, 48, 64, 96]


def matrix(history, style):
    names = {
        "u0": "Status quo",
        "B1": "Smoothed-Feedback",
        "B3": "MAP-CRN",
        "Ours-v3-hier": "Single-index RKHS",
        "Ours-v2.2": "Single-index SK",
        "B3-Mitig": "Graded MAP",
        "B4-Mitig": "Graded group sampling",
        "Fixed-always": "Fixed, always on",
        "Fixed-sample": "Fixed, 5 pairs",
        "Fixed-pairs": "Fixed, 16 pairs",
        "A4a": "Fixed radius",
        "A5o": "Calibrated radius",
    }
    data = {k: {} for k in names}
    for r in history:
        if r["track"] == "n15" and r["budget"] == "32" and r["method"] in names:
            data[r["method"]][r["history"]] = r
    columns = sorted(h for h, r in data["u0"].items() if int(r["possible"]))
    if len(columns) != 13 or any(len(x) != 46 for x in data.values()):
        raise ValueError("Unexpected opportunity matrix")
    fig = plt.figure(figsize=style["figure_size"]("full", 101))
    ax = fig.add_axes([0.004, 0.005, 0.992, 0.99])
    ax.set(xlim=(-5.7, 18.1), ylim=(-2.6, 13.25))
    ax.invert_yaxis()
    ax.set_axis_off()
    ink = style["INK"]

    def label(x, y, txt, align="center", **kw):
        ax.text(x, y, txt, ha=align, va="center", **kw)

    for left, right, s in [
        (-0.42, 9.42, "Fuzimiao"),
        (9.58, 12.42, "Itaewon"),
        (12.8, 18, "All histories"),
    ]:
        label((left + right) / 2, -2.08, s, weight="bold")
        ax.plot([left, right], [-1.66] * 2, color=ink["axis"], lw=0.7)
    label(-5.48, -1, "Method", "left", weight="bold")
    for i, h in enumerate(columns):
        label(i, -1, h[-2:])
    for x, name in zip(
        [13.5, 15.27, 17.12], ["Hit / 13", "False / 33", "Harm / 46"], strict=True
    ):
        label(x, -1, name)
    for y in [-0.5, 2.5, 6.5, 9.5, 11.5]:
        ax.plot([-5.5, 18], [y, y], color=ink["rule"], lw=0.6)
    for j, (method, caption) in enumerate(names.items()):
        label(-5.48, j, caption, "left")
        for i, h in enumerate(columns):
            r = data[method][h]
            if not int(r["acted"]):
                label(i, j, "–", color=ink["muted"])
                continue
            text = {"C1": "1", "C2": "2", "-": "F"}.get(r["grade"], "F")
            color = {"1": BLUE, "2": TEAL, "F": OCHRE}[text]
            if r["triggered"] == "True":
                ax.scatter(i, j, s=113, facecolors="white", edgecolors=color, lw=1)
                label(i, j, text, color=color, weight="bold", fontsize=7)
            else:
                ax.add_patch(
                    Rectangle((i - 0.245, j - 0.325), 0.49, 0.65, color=color, lw=0)
                )
                label(i, j, text, color="white", weight="bold", fontsize=7)
        for x, k in zip(
            [13.5, 15.27, 17.12], ["EIR", "false_act", "HAIR"], strict=True
        ):
            label(x, j, str(sum(int(r[k]) for r in data[method].values())))
    label(
        -5.48,
        12.45,
        "1  Fully compliant        2  Qualified mitigation        F  Failed intervention        –  No action",
        "left",
        fontsize=7,
    )
    label(
        17.95,
        12.45,
        "Filled square   Direct        Open circle   Conditional",
        "right",
        fontsize=7,
    )
    return fig


def budget(summary, rotations, style):
    fig, axes = plt.subplots(2, 2, figsize=style["figure_size"]("full", 146))
    fig.subplots_adjust(
        left=0.084, right=0.984, top=0.883, bottom=0.126, hspace=0.61, wspace=0.23
    )
    methods = [
        ("A5o", "Calibrated radius", BLUE, "o", "-"),
        ("B4-Mitig", "Graded group sampling", OCHRE, "^", "--"),
        ("Fixed-sample", "Fixed, shared sample", TEAL, "s", ":"),
        ("Fixed-reviewed", "Fixed, reviewed", GREY, "D", "-."),
    ]
    legend = [
        Line2D([], [], lw=1.1, color=c, marker=m, ms=4, ls=line, label=name)
        for _, name, c, m, line in methods
    ]
    fig.legend(
        handles=legend,
        ncol=4,
        loc="upper center",
        bbox_to_anchor=(0.53, 0.994),
        frameon=False,
    )
    for ax in axes.flat:
        ax.set_xticks(range(7), BUDGETS)
        ax.set_xlim(-0.48, 6.48)
        ax.grid(axis="y", lw=style["LINE"]["grid"], color=style["INK"]["grid"])
        ax.set_xlabel("Query cap per decision")

    def series(rows, field):
        table = {int(r["budget"]): float(r[field]) for r in rows}
        return [table[b] for b in BUDGETS]

    for j, tag in enumerate(("n15", "n00")):
        ax = axes[0, j]
        ax.set_ylim(-0.55, 14.65)
        ax.set_yticks([0, 3, 6, 9, 12, 13], ["0", "3", "6", "9", "", "13"])
        ax.set_ylabel("Qualified interventions (of 13)")
        for i, (key, _, color, m, ls) in enumerate(methods[:3]):
            items = [
                r
                for r in summary
                if r["scene"] == "both" and r["track"] == tag and r["method"] == key
            ]
            y = series(items, "EIR")
            xx = [x + (i - 1) * 0.19 for x in range(7)]
            if key == "A5o":
                hi = series(items, "success_upper")
                for x, lo, h in zip(xx, y, hi, strict=True):
                    ax.plot([x, x], [lo, h], color=color, lw=1.2)
                    ax.plot(x, h, marker="_", ms=5, color=color)
                for x, n in enumerate(series(items, "n")):
                    ax.text(
                        x,
                        13.75,
                        str(int(n)),
                        ha="center",
                        va="center",
                        color=color,
                        fontsize=7,
                    )
            ax.plot(xx, y, marker=m, color=color, ms=3.7, ls="none")
        ax.set_title(
            ("(a) Both sites, noise 0.15", "(b) Both sites, no noise")[j],
            loc="left",
            pad=6,
        )
    for j, field in enumerate(("hit", "unsafe")):
        ax = axes[1, j]
        ax.set_ylabel(
            ("Qualified interventions (of 187)", "Harmful interventions (of 192)")[j]
        )
        ax.set_title(
            (
                "(c) Fuzimiao, 32 states per rotation",
                "(d) Fuzimiao, 32 states per rotation",
            )[j],
            loc="left",
            pad=6,
        )
        ax.set_ylim((-3, 191) if j == 0 else (-0.18, 5.3))
        ax.set_yticks([0, 40, 80, 120, 160, 187] if j == 0 else range(6))
        for key, _, color, m, ls in methods:
            items = [
                r
                for r in rotations
                if r["method"] == key and r["scene"] == "fzm" and r["n"] == "32"
            ]
            if len(items) != 7 or any(
                r["possible"] != "187" or r["states"] != "192" for r in items
            ):
                raise ValueError("Unexpected rotation counts")
            ax.plot(
                range(7),
                series(items, field),
                lw=style["LINE"]["data"],
                ls=ls,
                marker=m,
                color=color,
                ms=3.7,
                markerfacecolor="white",
                markeredgewidth=0.9,
            )
    fig.text(
        0.535,
        0.517,
        "Numbers show completions for the calibrated radius out of 46. Bars span known to maximum possible hits.",
        ha="center",
        fontsize=7,
    )
    fig.text(
        0.535,
        0.022,
        "Bottom row: two histories, three rotations each. The reviewed fixed rule uses separate confirmation queries.",
        ha="center",
        fontsize=7,
    )
    return fig


def command(args, p):
    if args.config is not None:
        from .decision_geometry import command as geometry_report

        return geometry_report(args, p)
    if p["simulation"] is not False or any(
        getattr(args, k, None) is not None
        for k in (
            "config",
            "assessment",
            "initializer",
            "policy",
            "workers",
            "frozen_workspace",
        )
    ):
        raise ValueError("Figure export only")
    root = args.workspace
    style = runpy.run_path(str(root / "Writing/figures/experiment_style.py"))
    style["apply_style"]()
    location = args.out / "results/results.zip" if args.out else root / p["archive"]
    with ZipFile(location) as z:
        manifest = json.loads(z.read("manifest.json"))
        if manifest["native_runs"] != 0 or manifest["protocol"] != p:
            raise ValueError("Unexpected protocol")

        def rows(filename):
            b = z.read(filename)
            if hashlib.sha256(b).hexdigest() != manifest["hashes"][filename]:
                raise ValueError("Changed input")
            return list(csv.DictReader(io.StringIO(b.decode("utf-8-sig"))))

        figures = [
            ("5-4", matrix(rows("history.csv"), style)),
            ("5-13", budget(rows("summary.csv"), rows("rotation_summary.csv"), style)),
        ]
    files = []
    for name, fig in figures:
        for ext in ("png", "pdf"):
            path = root / (p["figures"] + "_" + name + "." + ext)
            path.parent.mkdir(parents=True, exist_ok=True)
            fig.savefig(
                path,
                dpi=600,
                metadata={"CreationDate": None, "ModDate": None}
                if ext == "pdf"
                else {},
            )
            files.append(str(path))
        plt.close(fig)
    return dict(files=files, native_runs=0)
