# API Reference — Nature Figure Making

Conventions, constants, and reusable code blocks. Implement in your script or adapt as needed.

---

## Constants

### PALETTE (Editorial Journal Print House Spec v2 — default)

Restrained, desaturated editorial palette calibrated on published *Nature*, *Science*, *Nature Communications*, *Nature Machine Intelligence*, *Science Advances*, and *Science Robotics* figures. Use these colors **strictly on geometric data marks** (lines, markers, fills, shaded regions), never on prose text. All Tier-2 area fills maintain `WCAG CR >= 6.5:1` against `#000000` so **100% of numeric annotations inside bars, stacked bars, timelines, and heatmaps remain pure black** (zero white text on standard charts):

```python
JOURNAL_STROKE = {
    "blue":        "#2C5E8A",  # hero / primary series / active control (steel blue)
    "sage":        "#4D7C6F",  # secondary / alternative / mitigation (muted sage-slate)
    "terracotta":  "#B84A3E",  # alert / degradation / high-risk baseline
    "ochre":       "#C4882E",  # warm editorial ochre / warning / observation mark
    "ochre_dark":  "#8C611E",  # darkened ochre stroke for thin lines/markers
    "rust":        "#CC7043",  # auxiliary warm baseline
    "charcoal":    "#4E555B",  # neutral / status-quo / reference baseline
    "steel":       "#6B8CAE",  # auxiliary cool series
    "mauve":       "#8B6D88",  # muted dusty mauve (only when >5 data series)
    "gray_mid":    "#7D858C",
    "gray_light":  "#CFD5DA",
    "gray_pale":   "#F3F5F6",
}

DEFAULT_COLORS_JOURNAL = [
    JOURNAL_STROKE["blue"],
    JOURNAL_STROKE["terracotta"],
    JOURNAL_STROKE["sage"],
    JOURNAL_STROKE["ochre"],
    JOURNAL_STROKE["rust"],
    JOURNAL_STROKE["charcoal"],
]

# Tier-2 medium-light area fills (bars, stacked bars, timelines, heatmaps, surfaces).
# Every fill guarantees CR >= 6.5:1 against pure black (#000000) -> ZERO white text.
JOURNAL_FILL = {
    "blue":         "#6C94BC",  # CR_black = 6.6:1
    "blue_soft":    "#9BB9D6",  # CR_black = 10.3:1
    "blue_light":   "#BFD5E8",  # CR_black = 13.9:1
    "blue_tint":    "#EAF0F6",  # whisper steel-blue highlight / rule box
    "sage":         "#96B5A3",  # CR_black = 9.4:1 (desaturated; zero vivid green)
    "sage_tint":    "#E7F0EB",  # ultra-soft wash (prefer blue_tint / sand_tint)
    "rose":         "#D88D84",  # CR_black = 8.1:1
    "rose_soft":    "#E7B7B0",  # CR_black = 11.8:1
    "rose_tint":    "#F4E4E1",  # restrained blush blind-zone fill
    "sand":         "#E5C687",  # CR_black = 12.8:1
    "sand_tint":    "#F4ECE0",  # whisper warm-sand highlight / control band
    "slate":        "#B0B8BF",  # CR_black = 10.5:1
    "slate_light":  "#E2E6EA",  # CR_black = 16.7:1
    "slate_pale":   "#F3F5F6",  # CR_black = 19.2:1
    "bar_edge":     "#3A4045",
}

# Lightness-capped sequential/diverging heatmap ramps (100% pure-black cell text):
JOURNAL_SEQ_BLUE_STOPS = ["#F7F9FB", "#DDE7F1", "#B8CFE3", "#8FB2D3", "#6C94BC"]
JOURNAL_SEQ_ROSE_STOPS = ["#F7F4F4", "#ECDADA", "#E3BCB8", "#D88D84"]
JOURNAL_DIV_STOPS      = ["#6C94BC", "#BFD5E8", "#FFFFFF", "#E7B7B0", "#D88D84"]
```

### PALETTE (Legacy NMI / figures4papers)

```python
PALETTE = {
    "blue_main":      "#0F4D92",
    "blue_secondary": "#3775BA",
    "green_1": "#DDF3DE",
    "green_2": "#AADCA9",
    "green_3": "#8BCF8B",
    "red_1":   "#F6CFCB",
    "red_2":   "#E9A6A1",
    "red_strong": "#B64342",
    "neutral_light": "#CFCECE",
    "neutral_mid":   "#767676",
    "neutral_dark":  "#4D4D4D",
    "neutral_black": "#272727",
    "gold":   "#FFD700",
    "teal":   "#42949E",
    "violet": "#9A4D8E",
    "magenta":"#EA84DD",
}

DEFAULT_COLORS = [
    PALETTE["blue_main"],
    PALETTE["green_3"],
    PALETTE["red_strong"],
    PALETTE["teal"],
    PALETTE["violet"],
    PALETTE["neutral_light"],
]

PALETTE_NMI_PASTEL = {
    "baseline_dark": "#484878",
    "baseline_mid":  "#7884B4",
    "baseline_soft": "#B4C0E4",
    "ours_tiny":  "#E4E4F0",
    "ours_base":  "#E4CCD8",
    "ours_large": "#F0C0CC",
    "bg_lilac": "#E0E0F0",
    "bg_aqua":  "#E0F0F0",
    "bg_peach": "#F0E0D0",
    "neutral_light": "#D8D8D8",
    "neutral_mid":   "#A8A8A8",
    "neutral_dark":  "#606060",
    "delta_up":   "#2E9E44",
    "delta_down": "#E53935",
}

DEFAULT_COLORS_NMI_PASTEL = [
    PALETTE_NMI_PASTEL["baseline_dark"],
    PALETTE_NMI_PASTEL["baseline_mid"],
    PALETTE_NMI_PASTEL["baseline_soft"],
    PALETTE_NMI_PASTEL["ours_tiny"],
    PALETTE_NMI_PASTEL["ours_base"],
    PALETTE_NMI_PASTEL["ours_large"],
]

PALETTE_NATURE_IMAGING = {
    "bg": "#000000",
    "context": "#B8B8B8",
    "cyan": "#22D7E6",
    "magenta": "#FF2AD4",
    "white": "#FFFFFF",
}

PALETTE_NATURE_MATERIAL = {
    "aqua": "#77D7D1",
    "teal": "#33B5A5",
    "lilac": "#B9A7E8",
    "violet": "#7C6CCF",
    "callout_red": "#E53935",
    "neutral": "#D9D9D9",
}

PALETTE_NATURE_CLINICAL = {
    "baseline": "#272727",
    "week6": "#E28E2C",
    "week13": "#D24B40",
    "week26": "#5B8FD6",
    "year1": "#7BAA5B",
    "year2": "#C45AD6",
    "group_band": "#F2E6D9",
}

PALETTE_NATURE_GENOMICS = {
    "neutral_light": "#D8D8D8",
    "neutral_mid": "#8F8F8F",
    "wave1": "#D9544D",
    "wave2": "#5B7FCA",
    "wave3": "#B89BD9",
    "outline": "#4D4D4D",
}
```

Use `DEFAULT_COLORS` when color itself carries explicit semantic meaning (`hero`, `baseline`, `positive variant`).
Use `DEFAULT_COLORS_NMI_PASTEL` when several compared methods belong to one or two related families and the page
should feel visually unified.

---

## MANDATORY font + SVG rules (always first, no exceptions)

These three lines are **non-negotiable** and must appear at the top of every script,
before any figure is created. They guarantee editable text in SVG output:

```python
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans', 'Liberation Sans']
plt.rcParams['svg.fonttype'] = 'none'   # keeps text as <text> nodes, not paths
```

**Why `svg.fonttype = 'none'`**: matplotlib's default (`'path'`) converts every
glyph to a bezier path, making text unselectable, unsearchable, and impossible to
re-align in Illustrator / Inkscape. With `'none'`, text stays as SVG `<text>` elements
and font substitution happens at render time.

**Output format**: always save as `.svg` (primary). PNG/PDF are optional secondary
exports. Never use `.png` alone when the figure contains text that may need adjustment.

---

## apply_publication_style()

```python
def apply_publication_style(font_size=6.8, axes_linewidth=0.50, use_tex=False):
    """Apply 1:1 physical print-width Nature / Nat. Commun. rcParams."""
    # ── MANDATORY: editable SVG/PDF text + Arial matching math ────────────────
    plt.rcParams['font.family'] = 'sans-serif'
    plt.rcParams['font.sans-serif'] = ['Arial', 'Helvetica', 'DejaVu Sans']
    plt.rcParams['mathtext.fontset'] = 'custom'
    plt.rcParams['mathtext.rm'] = 'Arial'
    plt.rcParams['mathtext.it'] = 'Arial:italic'
    plt.rcParams['mathtext.bf'] = 'Arial:bold'
    plt.rcParams['mathtext.sf'] = 'Arial'
    plt.rcParams['mathtext.tt'] = 'Courier New'
    plt.rcParams['mathtext.cal'] = 'DejaVu Sans:italic'
    plt.rcParams['mathtext.fallback'] = 'stixsans'
    plt.rcParams['svg.fonttype'] = 'none'
    plt.rcParams['pdf.fonttype'] = 42
    # ── Layout & monochrome-text discipline ───────────────────────────────────
    plt.rcParams['font.size'] = font_size
    plt.rcParams['axes.titlesize'] = 7.0
    plt.rcParams['axes.titleweight'] = 'normal'
    plt.rcParams['axes.labelsize'] = 7.0
    plt.rcParams['axes.labelweight'] = 'normal'
    plt.rcParams['xtick.labelsize'] = 6.5
    plt.rcParams['ytick.labelsize'] = 6.5
    plt.rcParams['legend.fontsize'] = 6.3
    plt.rcParams['text.color'] = '#000000'
    plt.rcParams['axes.labelcolor'] = '#000000'
    plt.rcParams['axes.edgecolor'] = '#000000'
    plt.rcParams['xtick.color'] = '#000000'
    plt.rcParams['ytick.color'] = '#000000'
    plt.rcParams['axes.spines.right'] = False
    plt.rcParams['axes.spines.top'] = False
    plt.rcParams['axes.linewidth'] = axes_linewidth
    plt.rcParams['xtick.major.width'] = axes_linewidth
    plt.rcParams['ytick.major.width'] = axes_linewidth
    plt.rcParams['lines.linewidth'] = 1.25
    plt.rcParams['lines.markersize'] = 3.4
    plt.rcParams['lines.markeredgewidth'] = 0.0   # NEVER mec='white' on line plots
    plt.rcParams['legend.frameon'] = False
    if use_tex:
        plt.rcParams['text.usetex'] = True
```

**Presets (1:1 journal physical width — `89 mm` single, `140 mm` 1.5-col, `183 mm` double):**
- Standard dense multi-panel figure: `apply_publication_style(font_size=6.8, axes_linewidth=0.50)`
- Compact single-column plot (`89 mm` wide): `apply_publication_style(font_size=6.5, axes_linewidth=0.45)`
- LaTeX labels: `apply_publication_style(use_tex=True)`

---

## is_dark(hex_color) & WCAG contrast_text_color(hex_fill)

```python
def relative_luminance(hex_color: str) -> float:
    h = hex_color.lstrip('#')
    rgb = [int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]

def contrast_text_color(hex_fill: str, min_white_ratio: float = 4.5) -> str:
    """Use white text ONLY if WCAG contrast >= 4.5:1; otherwise pure black.
    Prevents low-contrast white text on medium-brightness greens/teals."""
    lum = relative_luminance(hex_fill)
    cr_white = 1.05 / (lum + 0.05)
    return '#ffffff' if cr_white >= min_white_ratio else '#000000'
```

## Clean plate & coupled-panel helpers (zero pill badges, monochrome text)

- `style_image_plate(ax, edgecolor='#000000', lw=0.50)`: crisp `0.50 pt` black hairline frame around 3D / simulation / photo plates; zero ticks.
- `style_closed_box(ax, lw=0.50, tick_dir='out')`: enable all four `#000000` hairline spines for tightly coupled scatter and stacked shared-axis time-series panels.
- `add_plate_header(ax, text, pad=3.0, fontsize=6.8)`: left-aligned plain `#000000` `normal`-weight header placed on the white canvas **above** an image plate (`bbox=None`).
- `add_corner_tag(ax, text, loc='top_left', fontsize=6.6, color='#000000', pad_xy=(0.03, 0.08))`: minimal plain `#000000` `normal`-weight identifier inside an open plot corner (`bbox=None`).
- `add_delta_bracket(ax, x1, x2, y, text, color='#000000', weight='normal', fontsize=6.2)`: clean horizontal hairline bracket + regular black delta callout above paired bars.

Do **not** draw rounded UI pill badges (`boxstyle='round,...'`), red/colored callout backgrounds with white text, or dark translucent overlays on top of 3D simulation renders or plots.

---

## add_panel_label(ax, label, ...)

```python
def add_panel_label(ax, label, x=-0.06, y=1.02, fontsize=14,
                    color='black', fontweight='bold'):
    """Place a Nature-style panel label near the top-left edge."""
    ax.text(
        x, y, label,
        transform=ax.transAxes,
        fontsize=fontsize,
        fontweight=fontweight,
        color=color,
        ha='left',
        va='bottom',
    )
```

For dark image plates, move the label inside the panel and switch to white:
`add_panel_label(ax, 'a', x=0.01, y=0.98, color='white')`

---

## style_dark_image_ax(ax, ...)

```python
def style_dark_image_ax(ax, facecolor='black'):
    """Prepare an axes for microscopy / rendering plates."""
    ax.set_facecolor(facecolor)
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    return ax
```

---

## make_grouped_bar(ax, categories, series, labels, ...)

```python
def make_grouped_bar(ax, categories, series, labels,
                     ylabel='Value', colors=None,
                     annotate=False, bar_width=0.8,
                     error_kw=None):
    """
    Grouped bar chart.

    Parameters
    ----------
    ax         : matplotlib Axes
    categories : list[str]  — x-axis category names (length K)
    series     : list[array] — one array per group (each length K)
    labels     : list[str]  — legend label per group
    ylabel     : str
    colors     : list[str] | None  — defaults to DEFAULT_COLORS; override with
                                     DEFAULT_COLORS_NMI_PASTEL for unified-family figures
    annotate   : bool  — print value above each bar
    bar_width  : float — total width for all bars in one category
    error_kw   : dict  — passed to ax.bar as error_kw

    Returns
    -------
    list[BarContainer]
    """
    import numpy as np
    if colors is None:
        colors = DEFAULT_COLORS
    if error_kw is None:
        error_kw = {'elinewidth': 2, 'capthick': 2, 'capsize': 10}
    n_groups = len(series)
    n_cats = len(categories)
    w = bar_width / n_groups
    x = np.arange(n_cats)
    containers = []
    for i, (vals, label, color) in enumerate(zip(series, labels, colors)):
        offset = (i - (n_groups - 1) / 2) * w
        bars = ax.bar(x + offset, vals, width=w, label=label,
                      color=color, edgecolor='black', linewidth=1.5,
                      error_kw=error_kw)
        containers.append(bars)
        if annotate:
            for bar, val in zip(bars, vals):
                ax.text(bar.get_x() + bar.get_width() / 2,
                        bar.get_height() + 0.01,
                        f'{val:.2f}', ha='center', va='bottom', fontsize=10)
    ax.set_xticks(x)
    ax.set_xticklabels(categories)
    ax.set_ylabel(ylabel)
    ax.legend()
    return containers
```

---

## make_trend(ax, x, y_series, labels, ...)

```python
def make_trend(ax, x, y_series, labels,
               colors=None, ylabel=None, xlabel=None,
               show_shadow=False, shadow_alpha=0.15,
               lw=2.5, marker='o', markersize=8):
    """
    Multi-line trend plot.

    Parameters
    ----------
    x        : array-like   — shared x values
    y_series : list[array]  — one 1D array per line
    labels   : list[str]
    show_shadow : bool  — fill_between ± std if y_series contains 2D arrays (rows=runs)
    """
    import numpy as np
    if colors is None:
        colors = DEFAULT_COLORS
    for y, label, color in zip(y_series, labels, colors):
        y = np.asarray(y)
        if y.ndim == 2:
            mean, std = y.mean(0), y.std(0)
        else:
            mean, std = y, None
        ax.plot(x, mean, color=color, lw=lw, marker=marker,
                markersize=markersize, label=label)
        if show_shadow and std is not None:
            ax.fill_between(x, mean - std, mean + std,
                            color=color, alpha=shadow_alpha)
    if ylabel:
        ax.set_ylabel(ylabel)
    if xlabel:
        ax.set_xlabel(xlabel)
    ax.legend()
```

---

## make_forest_plot(ax, labels, estimates, ci_low, ci_high, ...)

```python
def make_forest_plot(ax, labels, estimates, ci_low, ci_high,
                     colors=None, ref=0.0, xlabel=None, xlim=None,
                     marker='o', markersize=5, lw=1.5):
    """
    Minimal forest plot helper for Nature-style clinical/statistical panels.
    """
    import numpy as np
    y = np.arange(len(labels))[::-1]
    if colors is None:
        colors = ['#B64342'] * len(labels)
    for yi, est, lo, hi, color in zip(y, estimates, ci_low, ci_high, colors):
        ax.plot([lo, hi], [yi, yi], color=color, lw=lw)
        ax.plot(est, yi, marker=marker, ms=markersize, color=color)
    ax.axvline(ref, color='#767676', linestyle='--', linewidth=1.2, alpha=0.8)
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    if xlabel:
        ax.set_xlabel(xlabel)
    if xlim is not None:
        ax.set_xlim(xlim)
    ax.spines['right'].set_visible(False)
    ax.spines['top'].set_visible(False)
```

Use pale `ax.axhspan(...)` bands behind contiguous label groups when you need the
clinical-triptych look from `Nature`.

---

## make_heatmap(ax, matrix, ...)

```python
def make_heatmap(ax, matrix, x_labels=None, y_labels=None,
                 cmap='magma', cbar_label=None, annotate=False,
                 fmt='{:.2f}', fontsize=12):
    """
    2D heatmap with optional colorbar and cell annotations.
    """
    import numpy as np
    import matplotlib as mpl
    im = ax.imshow(matrix, cmap=cmap, aspect='auto')
    if cbar_label:
        cbar = ax.figure.colorbar(im, ax=ax)
        cbar.set_label(cbar_label)
    if x_labels:
        ax.set_xticks(range(len(x_labels)))
        ax.set_xticklabels(x_labels, rotation=30, ha='right')
    if y_labels:
        ax.set_yticks(range(len(y_labels)))
        ax.set_yticklabels(y_labels)
    if annotate:
        norm = mpl.colors.Normalize(vmin=matrix.min(), vmax=matrix.max())
        cm_obj = plt.get_cmap(cmap)
        for (i, j), val in np.ndenumerate(matrix):
            r, g, b, _ = cm_obj(norm(val))
            lum = 0.299*r + 0.587*g + 0.114*b
            color = 'white' if lum < 0.5 else 'black'
            ax.text(j, i, fmt.format(val), ha='center', va='center',
                    fontsize=fontsize, color=color)
    ax.set_frame_on(False)
```

---

## finalize_figure(fig, out_path, ...)

```python
def finalize_figure(fig, out_path, formats=None, dpi=300,
                    pad=2, bbox_inches=None, close=True):
    """
    Apply tight_layout and save figure.

    Parameters
    ----------
    out_path : str   — path without extension, or with extension
    formats  : list  — e.g. ['png', 'pdf']. If None, uses extension of out_path.
    dpi      : int   — 300 standard, 600 for dense bar panels
    pad      : float — tight_layout pad (2 default, 1 for compact multi-panel)
    """
    import os
    from pathlib import Path
    fig.tight_layout(pad=pad)
    base = Path(out_path)
    os.makedirs(base.parent, exist_ok=True)
    if formats is None:
        formats = [base.suffix.lstrip('.') or 'png']
        base = base.with_suffix('')
    saved = []
    for fmt in formats:
        p = str(base) + f'.{fmt}'
        kw = {}
        if bbox_inches is not None:
            kw['bbox_inches'] = bbox_inches
        fig.savefig(p, dpi=dpi, **kw)
        saved.append(p)
    if close:
        plt.close(fig)
    return saved
```

---

## Validation Rules

- `make_grouped_bar`: `len(categories)` must equal length of each array in `series`.
- `make_trend`: each array in `y_series` must have same length as `x`.
- `make_heatmap`: `matrix` must be 2D; `x_labels` length = `matrix.shape[1]`; `y_labels` length = `matrix.shape[0]`.
- `finalize_figure`: supported formats — `png`, `pdf`, `svg`, `eps`, `jpg`, `tif`.

---

## Conventions

- Save outputs under `./figures/` (or path given by user); `finalize_figure` creates parent dirs.
- In headless / batch runs, set non-interactive backend before importing pyplot:
  ```python
  import matplotlib
  matplotlib.use('Agg')
  import matplotlib.pyplot as plt
  ```
- Always `plt.close(fig)` after saving to free memory.
- For multi-panel figures, prefer one baseline family plus one hero family; reserve green/red for delta cues.
- When color roles, resolution, or layout are underspecified and would change the figure, confirm with user before finalizing.
