"""Mass-preserving diffusion on the pedestrian network, with a vector map boundary."""

import numpy as np
from scipy import sparse
from scipy.ndimage import binary_dilation
from scipy.spatial import cKDTree
from shapely import contains_xy, prepare


class WalkableField:
    def __init__(self, land, cell, divisions, bandwidth):
        if divisions < 1 or cell <= 0 or bandwidth <= 0:
            raise ValueError("Positive resolution and bandwidth required")
        self.step = h = cell / divisions
        self.cell = cell
        xmin, ymin, xmax, ymax = land.bounds
        self.x0, self.y0 = np.floor([xmin / cell, ymin / cell]).astype(int) - 1
        self.nx = int(np.ceil(xmax / cell)) - self.x0 + 1
        self.ny = int(np.ceil(ymax / cell)) - self.y0 + 1
        xs = self.x0 * cell + (np.arange(self.nx * divisions) + 0.5) * h
        ys = self.y0 * cell + (np.arange(self.ny * divisions) + 0.5) * h
        prepare(land)
        inside = contains_xy(land, xs[None, :], ys[:, None])
        iy, ix = np.nonzero(inside)
        self.parent = (iy // divisions) * self.nx + ix // divisions
        self.area = np.bincount(self.parent, minlength=self.nx * self.ny) * h**2
        self.xy = np.column_stack((xs[ix], ys[iy]))
        self.index = np.full(inside.shape, -1, dtype=np.int32)
        self.index[inside] = np.arange(len(ix))
        # Only 4-neighbours exchange mass. Reflected flux on all missing edges.
        rows, cols = [], []
        for dy, dx in [(1, 0), (0, 1)]:
            a = self.index[dy:, dx:]
            b = self.index[: inside.shape[0] - dy, : inside.shape[1] - dx]
            valid = (a >= 0) & (b >= 0)
            rows.append(a[valid])
            cols.append(b[valid])
        i, j = np.concatenate(rows), np.concatenate(cols)
        n = len(ix)
        adj = sparse.csr_matrix((np.ones(len(i)), (i, j)), shape=(n, n))
        adj = adj + adj.T
        time = 0.5 * (bandwidth / h) ** 2
        self.steps = int(np.ceil(time / 0.23))
        self.kernel = sparse.eye(n, format="csr") + (time / self.steps) * (
            adj - sparse.diags(np.asarray(adj.sum(axis=1)).ravel())
        )
        self.extent = (xs[0] - 0.5 * h, xs[-1] + 0.5 * h, ys[0] - 0.5 * h, ys[-1] + 0.5 * h)
        # Extend just the edge samples for bilinear interpolation under the exact vector clip.
        border = binary_dilation(inside, iterations=2) & ~inside
        by, bx = np.nonzero(border)
        self.index[border] = cKDTree(self.xy).query(np.column_stack([xs[bx], ys[by]]))[1]

    def smooth(self, values):
        ix = np.floor(values[:, 0] / self.cell).astype(int) - self.x0
        iy = np.floor(values[:, 1] / self.cell).astype(int) - self.y0
        if np.any((ix < 0) | (ix >= self.nx) | (iy < 0) | (iy >= self.ny)):
            raise ValueError("Grid exceeds the registered site")
        ids = iy * self.nx + ix
        mass = np.bincount(ids, weights=values[:, 2] * self.cell**2, minlength=self.nx * self.ny)
        unassigned = np.flatnonzero((self.area == 0) & (mass > 0))
        result = mass[self.parent] / self.area[self.parent]
        if len(unassigned):
            # A small sliver of pavement can miss every subcell centre.
            q = (
                np.column_stack((unassigned % self.nx + self.x0 + 0.5, unassigned // self.nx + self.y0 + 0.5))
                * self.cell
            )
            distance, nearest = cKDTree(self.xy).query(q)
            if np.any(distance > self.cell / np.sqrt(2) + self.step):
                raise ValueError("Occupied cell is not on this pedestrian network")
            np.add.at(result, nearest, mass[unassigned] / self.step**2)
        for _ in range(self.steps):
            result = self.kernel @ result
        after = result.sum() * self.step**2
        if not np.isclose(mass.sum(), after, atol=1e-9, rtol=1e-10):
            raise ValueError("Smoothing changed the pedestrian count")
        return result, dict(
            mean_people=float(mass.sum()),
            integrated_mean_people=float(after),
            edge_cells=len(unassigned),
            edge_people=float(mass[unassigned].sum()),
            maximum=float(result.max()),
            peak_xy=self.xy[result.argmax()].tolist(),
        )

    def raster(self, result):
        return np.append(result.astype(np.float32), np.float32(0))[self.index]


class DistrictMap:
    """All panels share an orientation, map boundaries and absolute density scale."""

    def __init__(self, geo, land, cell, spec, style):
        from shapely.affinity import rotate
        from shapely.geometry import Polygon
        from matplotlib.colors import LinearSegmentedColormap, Normalize

        self.settings = spec["smooth"]
        self.field = WalkableField(land, cell, self.settings["subdivisions"], self.settings["bandwidth_m"])
        self.style = style
        self.angle = self.settings["rotation_deg"]
        self.land = rotate(land.buffer(0.01).buffer(-0.01), self.angle, origin=(0, 0))
        self.context = {
            k: [rotate(Polygon(p["polygon"]), self.angle, origin=(0, 0)) for p in geo[k]]
            for k in ["buildings", "water"]
        }
        self.palette = LinearSegmentedColormap.from_list(
            "occupancy",
            [
                (0, "#1d2e88"),
                (0.075, "#2052d3"),
                (0.17, "#148bef"),
                (0.26, "#05c7e6"),
                (0.35, "#12d4a0"),
                (0.43, "#7add59"),
                (0.52, "#f0e43b"),
                (0.60, "#ff9926"),
                (0.70, "#f33b1c"),
                (0.81, "#db0b19"),
                (1, "#8e0017"),
            ],
            N=1024,
        )
        self.norm = Normalize(0, spec["density_max"])
        self.data = {}
        self.audit = {}

    def add(self, key, end, values):
        v, meta = self.field.smooth(values)
        if meta["maximum"] > self.norm.vmax:
            raise ValueError("Increase the common density scale")
        self.data[key, end] = v
        self.audit[f"{key}_{end}"] = meta

    def draw(self, ax, key, end, limits):
        from scipy.ndimage import affine_transform
        from shapely.plotting import patch_from_polygon

        x0, x1, y0, y1 = limits
        h = self.field.step
        t = np.deg2rad(self.angle)
        c, s = np.cos(t), np.sin(t)
        # Inverse rotation of output pixel centres, in row/column (y,x) order.
        rotation = np.array([[c, -s], [s, c]])
        first = rotation @ np.array([y0 + h / 2, x0 + h / 2])
        offset = (first - np.array([self.field.extent[2], self.field.extent[0]])) / h - 0.5
        img = affine_transform(
            self.field.raster(self.data[key, end]),
            rotation,
            offset,
            output_shape=(round((y1 - y0) / h), round((x1 - x0) / h)),
            order=1,
        )
        ax.set(xlim=(x0, x1), ylim=(y0, y1), aspect="equal")
        ax.set_axis_off()
        from matplotlib.patches import Rectangle

        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="#f7f6f1", ec="none", zorder=0))
        paint = self.style["paint_polygons"]
        paint(ax, self.context["water"], "#d3e6ef", "#83a9bc", linewidth=0.44, zorder=1)
        paint(ax, self.context["buildings"], "#dedcd6", "#aca99e", linewidth=0.33, zorder=2)
        mask = patch_from_polygon(self.land, facecolor="none", edgecolor="#293563", linewidth=0.23, zorder=5)
        ax.add_patch(mask)
        art = ax.imshow(
            img,
            extent=limits,
            origin="lower",
            interpolation="bilinear",
            interpolation_stage="data",
            norm=self.norm,
            cmap=self.palette,
            zorder=4,
        )
        art.set_clip_path(mask)
        ax.set_xlim(x0, x1)
        ax.set_ylim(y0, y1)

    def scale(self, ax, metres):
        ink = "#23374c"
        x0, x1 = ax.get_xlim()
        y0, y1 = ax.get_ylim()
        x, y = x0 + 0.04 * (x1 - x0), y0 + 0.045 * (y1 - y0)
        ax.plot([x, x + metres], [y, y], color=ink, lw=1.2, zorder=10)
        self.style["framed_text"](
            ax, x + metres / 2, y + 0.014 * (y1 - y0), f"{metres} m", fontsize=7, va="bottom", zorder=11
        )
        t = np.deg2rad(self.angle)
        end = np.array([x1 - 0.043 * (x1 - x0), y1 - (0.10 if metres == 50 else 0.26) * (y1 - y0)])
        delta = 0.119 * (y1 - y0) * np.array([-np.sin(t), np.cos(t)])
        ax.annotate(
            "",
            end,
            end - delta,
            arrowprops=dict(arrowstyle="-|>", color=ink, lw=1, shrinkA=0, shrinkB=0),
            zorder=10,
        )
        self.style["framed_text"](ax, *end, "N", fontsize=7, weight="bold", va="bottom", zorder=11)

    def overview(self, spec, plan, actions, seconds, folder):
        import matplotlib as mpl
        import matplotlib.pyplot as plt
        from ..provenance import write

        fig = plt.figure(figsize=self.style["figure_size"]("full", 184))
        for x, label in zip((0.25, 0.75), ["Status quo", "Wende Bridge southbound only"]):
            fig.text(x, 0.977, label, size=9, weight="bold", ha="center")
        for row, panel in enumerate(spec["panels"]):
            wi, end = panel["world"], panel["end_s"]
            dwell = plan["cells"][f"w{wi}_u0"]["state"]["square_residual_dwell_s"]
            y = 0.676 - row * 0.299
            fig.text(0.012, y + 0.266, "abc"[row], fontsize=10, weight="bold")
            fig.text(0.038, y + 0.266, f"Remaining dwell time  {dwell:.2f} s", fontsize=8, weight="bold")
            fig.text(0.987, y + 0.266, f"Simulation time  {end - seconds}–{end} s", fontsize=8, ha="right")
            for col, act in enumerate(actions):
                key = f"w{wi}_{act}"
                ax = fig.add_axes([0.01 + col * 0.497, y, 0.483, 0.26])
                self.draw(ax, key, end, self.settings["overview_m"])
                if row == 0:
                    self.scale(ax, 50)
                    for x, ytext, label in [
                        (-131, -33, "Wende Bridge"),
                        (33, -33, "Wenyuan Bridge"),
                        (-133, 60, "Dacheng Plaza"),
                        (-21, 40, "Gongyuan St"),
                        (-46, -112, "Dashiba St"),
                    ]:
                        self.style["framed_text"](ax, x, ytext, label, fontsize=7, zorder=9)
        fig.text(0.012, 0.033, "Mean density (people/m²)", size=8)
        fig.colorbar(
            mpl.cm.ScalarMappable(self.norm, self.palette),
            cax=fig.add_axes([0.32, 0.035, 0.662, 0.017]),
            orientation="horizontal",
            ticks=np.linspace(0, self.norm.vmax, 6),
        )
        self.style["save_figure_bundle"](fig, folder / "district_density")
        # Unlabelled panels share the same colour scale, extent and orientation.
        extent = self.settings["overview_m"]
        width = 190
        height = width * (extent[3] - extent[2]) / (extent[1] - extent[0])
        for key, end in self.data:
            single = plt.figure(figsize=self.style["figure_size"](width, height))
            self.draw(single.add_axes([0, 0, 1, 1]), key, end, extent)
            single.savefig(
                folder / f"{key}_{end}.png", dpi=600, facecolor="white", bbox_inches=None, pad_inches=0
            )
            plt.close(single)
        write(folder / "smoothing.json", dict(settings=self.settings, checks=self.audit))
        np.savez_compressed(
            folder / "walkable_density.npz",
            xy_m=self.field.xy.astype("float32"),
            step_m=self.field.step,
            **{f"{k}_{t}": v.astype("float32") for (k, t), v in self.data.items()},
        )
