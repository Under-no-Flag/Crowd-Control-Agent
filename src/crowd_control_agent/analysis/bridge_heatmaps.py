"""Paired bridge density maps and independently reconstructed rolling crossing counts."""

import csv
import io
import json
import runpy
from zipfile import ZipFile

import numpy as np

from ..provenance import read, sha, write
from ..simulation.fuzimiao import BRIDGES
from ..simulation.urban_control_geometry import footprint
from ..simulation.urban_geometry import compile_scene


def flow(events, bridge, frames, width):
    # The validated replay rejects U-turns and incomplete crossings, assigning
    # each completed crossing to the first frame on the counting link.
    counts = np.zeros(frames, dtype=int)
    for event in events:
        if event["event"] == "transition" and event["to"] == "route_" + BRIDGES[bridge]:
            counts[int(event["frame"]) - 1] += 1
    total = counts.cumsum()
    total[width:] -= total[:-width].copy()
    total[: width - 1] = 0
    return total


def density(grid, end, seconds, cell, fps):
    rows = grid[(grid[:, 0] > end - seconds) & (grid[:, 0] <= end)]
    if not len(rows):
        return np.empty((0, 3))
    xy, idx = np.unique(rows[:, 1:3], axis=0, return_inverse=True)
    values = np.bincount(idx.ravel(), weights=rows[:, 3]) / (seconds * fps * cell**2)
    return np.column_stack([xy, values])


def report(args, preset):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap, Normalize
    from shapely import union_all

    if args.out is None or args.config is None:
        raise ValueError("Set --out and --config to the figure parameters")
    root = args.workspace
    spec = read(args.config)
    folder = args.out / preset["id"]
    bundle = folder / "heatmap.zip"
    cfg = read(root / "config/experiments/presets" / (preset["source_preset"] + ".json"))
    scene = read(root / cfg["scene_config"])
    geo_path = root / scene["geometry"]
    if sha(bundle) != spec["source_sha256"] or sha(geo_path) != spec["geometry_sha256"]:
        raise ValueError("Mismatched drawing inputs")
    cap = read(root / cfg["capacity_config"])
    cell, seconds = cap["density_cell_m"], cap["flow_window_s"]
    geo = read(geo_path)
    pieces = compile_scene(geo)[0]["pieces"]
    land = union_all([footprint(p["geometry"]) for p in pieces if p["role"] in ("floor", "route")])
    buildings = [p["polygon"] for p in geo["buildings"]]
    water = [p["polygon"] for p in geo["water"]]
    style = runpy.run_path(str(root / "Writing/figures/experiment_style.py"))
    style["apply_style"]()
    if preset["actions"] != ["u0", "u4"] or len(spec["panels"]) != 3:
        raise ValueError("The paired layout needs u0 and u4 in each of three panels")
    wide = "smooth" in spec
    fig = plt.figure(figsize=style["figure_size"]("full", 135 if wide else 175))
    map_y, map_height = ((0.699, 0.461), 0.209) if wide else ((0.674, 0.392), 0.253)
    trend_y, trend_height, bar_y = (0.116, 0.218, 0.404) if wide else (0.087, 0.181, 0.343)
    palette = LinearSegmentedColormap.from_list(
        "crowd", ["#f2f7f7", "#96d6d2", "#349fa6", "#176088", "#092a47"]
    )
    norm = Normalize(0, spec["density_max"])
    district = None
    if "smooth" in spec:
        from .walkable_density import DistrictMap

        folder = folder / "smooth"
        district = DistrictMap(geo, land, cell, spec, style)
        palette, norm = district.palette, district.norm
    colors = ["#184e71", "#a56112"]
    names = ["Status quo", "Wende southbound only"]
    lefts = [0.091, 0.399, 0.707]
    summary, exported, curves = [], [], []
    with ZipFile(bundle) as z:
        plan = json.loads(z.read("plan.json"))
        verification = json.loads(z.read("verification.json"))
        if plan["preset"] != preset:
            raise ValueError("Different replay preset")
        grids = {}
        for col, panel in enumerate(spec["panels"]):
            bridge, end, world = panel["bridge"], panel["end_s"], panel["world"]
            x0, y0, _ = geo["nodes"][bridge + "_top"]
            xmin, ymin = 2 * round(x0 / 2) - 26, 2 * round(y0 / 2) - 22
            limits = xmin, xmin + 52, ymin, ymin + 44
            left = lefts[col]
            fig.text(left, 0.973, "abc"[col], fontsize=10, weight="bold")
            fig.text(left + 0.022, 0.973, bridge.title() + " Bridge", fontsize=9, weight="bold")
            dwell = plan["cells"][f"w{world}_u0"]["state"]["square_residual_dwell_s"]
            fig.text(
                left,
                0.935 if wide else 0.945,
                f"Dwell {dwell:.2f} s   ·   {end - seconds}–{end} s",
                fontsize=7.5,
            )
            trend = fig.add_axes([left, trend_y, 0.275, trend_height])
            trend.axvspan(end - seconds, end, color="#dde6eb", zorder=0)
            cutoff = cap["rolling_people"][bridge]
            trend.axhline(cutoff, color="#687178", lw=0.8, ls=(0, (3, 2)))
            trend.set(
                xlim=spec["time_limits_s"],
                ylim=(0, 100),
                yticks=[0, 25, 50, 75, 100],
                xticks=np.arange(spec["time_limits_s"][0], spec["time_limits_s"][1] + 1, 150),
                xlabel="Simulation time (s)",
            )
            trend.text(spec["time_limits_s"][1] - 6, cutoff + 3, f"Limit {cutoff}", ha="right", fontsize=7)
            if col == 0:
                trend.set_ylabel("Crossings per 60 s")
            for row, action in enumerate(preset["actions"]):
                key = f"w{world}_{action}"
                ref = plan["cells"][key]
                rec = verification[key]
                if not (rec["score_match"] and rec["facilities_match"]):
                    raise ValueError("Unverified branch")
                fps, frames = rec["receipt"]["fps"], rec["receipt"]["frames"]
                raw = csv.DictReader(io.StringIO(z.read(key + "/events.csv").decode()))
                series = flow(raw, bridge, frames, seconds * fps)
                times = (np.arange(frames) + 1) / fps
                expected = next(
                    m for m in ref["facility"] if m["facility"] == bridge and m["metric"] == "rolling_flow"
                )
                if (series.max(), times[series.argmax()], cutoff) != (
                    expected["value"],
                    expected["peak_s"],
                    expected["threshold"],
                ):
                    raise ValueError(f"Flow disagreement for {key} {bridge}")
                trend.plot(times, series, lw=1.1, color=colors[row], label=names[row])
                trend.scatter(expected["peak_s"], expected["value"], s=11, color=colors[row], zorder=4)
                trend.annotate(
                    f"{series.max()}",
                    (expected["peak_s"], series.max()),
                    xytext=(0, 5),
                    textcoords="offset points",
                    ha="center",
                    size=7,
                    weight="bold",
                    color=colors[row],
                )
                curves.extend((key, bridge, t, int(v)) for t, v in zip(times, series))
                ax = fig.add_axes([left, map_y[row], 0.275, map_height])
                if key not in grids:
                    grids[key] = np.loadtxt(z.open(key + "/grid_1s.csv"), delimiter=",", skiprows=1)
                vals = density(grids[key], end, seconds, cell, fps)
                if district:
                    district.add(key, end, vals)
                    district.draw(ax, key, end, district.settings["overview_m"])
                    exported.extend((key, bridge, end - seconds, end, *v) for v in vals)
                else:
                    style["draw_model_basemap"](ax, buildings, land, limits, water=water)
                    matrix = np.zeros((44 // cell, 52 // cell))
                    for x, y, value in vals:
                        if xmin < x < xmin + 52 and ymin < y < ymin + 44:
                            matrix[int((y - ymin) // cell), int((x - xmin) // cell)] = value
                    for (iy, ix), value in np.ndenumerate(matrix):
                        exported.append(
                            (
                                key,
                                bridge,
                                end - seconds,
                                end,
                                xmin + (ix + 0.5) * cell,
                                ymin + (iy + 0.5) * cell,
                                value,
                            )
                        )
                    if matrix.max() > norm.vmax:
                        raise ValueError("Increase the global density scale")
                    ax.pcolormesh(
                        np.arange(xmin, xmin + 53, cell),
                        np.arange(ymin, ymin + 45, cell),
                        np.ma.masked_equal(matrix, 0),
                        cmap=palette,
                        norm=norm,
                        edgecolors="none",
                        antialiased=False,
                        zorder=3,
                    )
                if col == 0:
                    fig.text(
                        0.039,
                        map_y[row] + map_height / 2,
                        "Wende southbound\nonly" if wide and row else names[row],
                        rotation=90,
                        va="center",
                        ha="center",
                        color=colors[row],
                        weight="bold",
                        size=8,
                    )
                if district and col == 0 and row == 0:
                    district.scale(ax, 50)
                elif col == 0 and row == 0:
                    ax.plot([xmin + 2, xmin + 12], [ymin + 2] * 2, color="#26333f", lw=1.2, zorder=5)
                    style["framed_text"](ax, xmin + 7, ymin + 3.4, "10 m", ha="center", fontsize=7)
                n = int(series[fps * end - 1])
                if district:
                    style["framed_text"](
                        ax,
                        0.211 if bridge == "wende" else 0.78,
                        0.47,
                        f"{n} crossings",
                        ha="left" if bridge == "wende" else "right",
                        fontsize=7,
                        transform=ax.transAxes,
                        zorder=9,
                    )
                else:
                    style["framed_text"](
                        ax, xmin + 50.5, ymin + 40.4, f"{n} crossings", ha="right", fontsize=7
                    )
                summary.append(
                    dict(
                        branch=key,
                        bridge=bridge,
                        end_s=end,
                        crossings=n,
                        peak=int(series.max()),
                        peak_time_s=expected["peak_s"],
                        **(
                            {"max_raw_site_cell_mean": float(vals[:, 2].max())}
                            if district
                            else {"max_cell_mean": float(matrix.max())}
                        ),
                    )
                )
    if district:
        district.overview(spec, plan, preset["actions"], seconds, folder)
    fig.text(0.09, bar_y, "Mean density (people/m²)", size=8)
    fig.colorbar(
        matplotlib.cm.ScalarMappable(norm, palette),
        cax=fig.add_axes([0.335, bar_y, 0.403, 0.016]),
        orientation="horizontal",
        ticks=np.linspace(0, norm.vmax, 6 if district else 5),
    )
    fig.text(0.98, bar_y, "390 × 210 m" if district else "2 m × 2 m cells", ha="right", size=7.5)
    fig.legend(
        *trend.get_legend_handles_labels(),
        loc="lower center",
        bbox_to_anchor=(0.5, -0.006),
        ncol=2,
        frameon=False,
    )
    style["save_figure_bundle"](fig, folder / "bridge_density")
    write(folder / "summary.json", summary)
    for name, fields, data in [
        ("density", "branch bridge start_s end_s x_center_m y_center_m people_m2", exported),
        ("flow", "branch bridge end_s crossings_last_60s", curves),
    ]:
        with (folder / (name + ".csv")).open("w", newline="") as fh:
            writer = csv.writer(fh)
            writer.writerow(fields.split())
            writer.writerows(data)
    return {"directory": str(folder), "panels": summary}
