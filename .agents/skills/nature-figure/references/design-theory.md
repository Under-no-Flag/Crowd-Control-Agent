# Nature Figure Design Theory

Derived from scripts in the [figures4papers](https://github.com/ChenLiu-1996/figures4papers) repository
(published in *Nature Machine Intelligence* and top ML/bioinformatics venues).

---

## 1) Typography

### Font stack (priority order)
- **Nature / Nature Communications print standard**: `font.family = 'sans-serif'`, `font.sans-serif = ['Arial', 'Helvetica', 'DejaVu Sans']`, with matching custom Arial math (`mathtext.fontset = 'custom'`, `mathtext.rm = 'Arial'`, `mathtext.it = 'Arial:italic'`, `mathtext.bf = 'Arial:bold'`, `mathtext.sf = 'Arial'`, `mathtext.tt = 'Courier New'`, `mathtext.cal = 'DejaVu Sans:italic'`, `mathtext.fallback = 'stixsans'`). Avoid `Helvetica Neue` `.ttc` on macOS where Matplotlib can collapse regular/bold faces.
- **Strict two-weight print hierarchy**:
  - Panel labels (`a`, `b`, `c`, ...): `Arial` **bold** (`8.5 pt`), pure `#000000` — the **only** bold text in the figure.
  - Axis labels, tick labels, legends, plate headers, corner tags, callouts: `Arial` **regular (`normal`)** (`6.0–7.0 pt`), pure `#000000` (`#4D4D4D`–`#555555` allowed only for subtle secondary threshold tags).
  - Subscripts / superscripts / dense ticks: `5.5–6.5 pt`, `normal` weight.
- **Four non-negotiable text laws**: monochrome text (`#000000`; zero colored words matching data series and zero white-on-red callouts), zero pill badges or colored text backgrounds (`bbox=None`, `legend.frameon=False`), bold exclusively on `a/b/c/d`, and minimalist text budget (`<= 3`-word identifiers/callouts; no sentence titles; no duplicated numbers across panels).
- **Spines & lines**: pure `#000000` hairline axes (`0.50 pt`) paired with crisp data lines (`1.25 pt`). Use open L-axes for categorical bar charts and closed `0.50 pt` boxes for coupled physical/simulation scatter and stacked time-series panels. No background gridlines, pure white canvas.
- SVG/PDF editable text: always set `svg.fonttype = 'none'` and `pdf.fonttype = 42`.

### Font size hierarchy (1:1 physical journal width)
| Context | font.size (pt) | axes.linewidth (pt) |
|---------|----------------|---------------------|
| Full double-column figure (`183 mm` wide) | 6.8 | 0.50 |
| 1.5-column composite (`140 mm` wide) | 6.8 | 0.50 |
| Single-column figure (`89 mm` wide) | 6.5 | 0.45 |
| Panel letters (`a`, `b`, `c`, ...) — ONLY bold | 8.5 | — |
| Axis titles / plate headers / corner tags | 6.8–7.0 (regular) | — |
| Tick labels / legends / concise callouts | 5.8–6.5 (regular) | — |

Always design at the **final printed physical width** (`89 mm`, `140 mm`, or `183 mm`). Do not design at poster sizes (`figsize=(45, 12)` with `24–54 pt` text) and shrink down, which breaks line-weight and optical-spacing ratios.

---

## 2) Axes & Spines

- **Categorical / standalone bar & comparison plots**: open L-axes (`axes.spines.right = False`, `axes.spines.top = False`, `axes.linewidth = 0.50`).
- **Coupled physical / simulation scatter & stacked time-series panels**: closed `0.50 pt` `#000000` box (`style_closed_box(ax)`), suppressing redundant inner x-tick labels (`labelbottom=False`) and repeating only the outer shared axis labels.
- **Legends everywhere**: frameless (`legend.frameon = False`), pure `#000000` regular text, shared above or beside a panel group rather than repeated inside subplots.
- No grid lines on 2D plots; use sparse outward ticks (`major.size = 2.3`, `major.width = 0.50`).

---

## 3) Color Palette

Semantic: blue = proposed method, green = positive variants, red/pink = baselines, neutral = reference/background.
For dense multi-panel figures, however, **family consistency beats maximal hue separation**.

```python
PALETTE = {
    # Proposed / key method
    "blue_main":      "#0F4D92",   # deep blue — hero method
    "blue_secondary": "#3775BA",   # medium blue — second author method

    # Positive / improvement shades (light → dark)
    "green_1": "#DDF3DE",
    "green_2": "#AADCA9",
    "green_3": "#8BCF8B",

    # Baseline / contrast shades (light → dark)
    "red_1":      "#F6CFCB",
    "red_2":      "#E9A6A1",
    "red_strong": "#B64342",

    # Neutral support
    "neutral_light": "#CFCECE",
    "neutral_mid":   "#767676",
    "neutral_dark":  "#4D4D4D",
    "neutral_black": "#272727",

    # Accent / callout (use sparingly)
    "gold":   "#FFD700",
    "teal":   "#42949E",
    "violet": "#9A4D8E",
    "magenta":"#EA84DD",
}

DEFAULT_COLOR_ORDER = [
    "#0F4D92",   # blue_main
    "#8BCF8B",   # green_3
    "#B64342",   # red_strong
    "#42949E",   # teal
    "#9A4D8E",   # violet
    "#CFCECE",   # neutral_light
]
```

### Unified-family rule (recommended for NMI-style pages)

Publication figures should read like **one figure**, not six unrelated plots. Prefer one cool family for
baselines and one lilac/rose family for the proposed method line.

```python
PALETTE_NMI_PASTEL = {
    "baseline_dark": "#484878",
    "baseline_mid":  "#7884B4",
    "baseline_soft": "#B4C0E4",
    "ours_tiny":  "#E4E4F0",
    "ours_base":  "#E4CCD8",
    "ours_large": "#F0C0CC",
    "delta_up":   "#2E9E44",
    "delta_down": "#E53935",
}

DEFAULT_COLOR_ORDER_NMI_PASTEL = [
    "#484878",   # baseline_dark
    "#7884B4",   # baseline_mid
    "#B4C0E4",   # baseline_soft
    "#E4E4F0",   # ours_tiny
    "#E4CCD8",   # ours_base
    "#F0C0CC",   # ours_large
]
```

Rules:
1. Keep related baselines in one cool family.
2. Keep `Tiny / Base / Large` or sibling variants in one hero family.
3. Reserve green/red for arrows, gains, drops, thresholds, or signed biological direction.
4. Never remap the same method to a different hue family in another panel.
5. If in doubt, reduce saturation before adding more categories.

### Dual-tier palette separation & All-Black Data-Text Law (v2 Empirical Print Spec)

High-chroma hues that read crisply on 1.25 pt data curves become heavy and visually jarring when poured into 2D filled bars, timelines, or heatmaps — and dark fills force white text that breaks monochrome typography. Always separate **Tier-1 Stroke/Marker colors (`JOURNAL_STROKE`)** from **Tier-2 Area-Fill colors (`JOURNAL_FILL`)**:

- **Ban heavy dark-navy + vivid-emerald clashes** (`#093964` / `#38B082` / `#E82056`) and **ban vivid green/mint shaded regions**. Pair harmonious desaturated editorial strokes (steel blue `#2C5E8A`, muted sage-slate `#4D7C6F`, terracotta-brick `#B84A3E`, warm ochre `#C4882E`, neutral charcoal `#4E555B`) with medium-light fills (`#6C94BC`, `#BFD5E8`, `#96B5A3`, `#E5C687`, `#D88D84`, `#E2E6EA`) and whisper washes (`#EAF0F6` pale steel, `#F4ECE0` warm sand, `#F3F5F6` cool grey).
- **All-Black Text on Data Fills Law**: Cap every bar fill, stacked segment, timeline block, and annotated heatmap ramp at medium-light luminance (`WCAG CR(#000000, fill) >= 6.5:1`) so **100% of numeric labels stay pure black `#000000`** with zero white-text jumps. White text is restricted strictly to dark-background microscopy/photo plates.
- **Hatching for baseline vs. intervention**: pair neutral fill with light diagonal hatching (`///`) on baseline bars when adjacent to solid-fill intervention bars for print-safe grayscale legibility.

### Multi-modal evidence density (Framed Plate + Mechanism + Coupled Quant)

Top physical-science and simulation *Nature* / *Nature Communications* figures weave three modalities cleanly with minimal text:
1. **3D / Simulation / Photo Plate**: crisp `0.50 pt` `#000000` hairline border, **plain `#000000` regular header placed above the frame on the white margin** (zero pill badges, zero translucent overlays, zero red boxes), and minimal architectural geometry markers without text labels covering the render.
2. **Physical Mechanism Visual**: clean geometric schematic or 3D surface linking the plate directly to the data using identical low-saturation hues and `#000000` regular labels.
3. **Coupled Quantitative Block**: closed `0.50 pt` hairline frames with shared axes (suppress upper x-tick labels), consistent method/condition colors across coupled panels, one shared frameless legend, and plain `#000000` regular in-corner identifiers (`<= 3` tokens). Offload all narrative conclusions, explanations, and duplicated numbers to the figure caption.

### Modality-specific palette discipline from sampled 2026 Nature figures

- **Imaging plates**: grayscale context + 1–2 fluorescent accent channels on black.
- **Schematic/material pages**: derive the palette from the physical objects in the schematic,
  then reuse softened versions of those colors in the support plots.
- **Clinical composites**: dark baseline/reference series, restrained warm/cool follow-up hues,
  pale background bands in forest plots.
- **Genomics / systems pages**: neutral grey scaffolds plus a small number of biologically
  meaningful highlight families, often one red and one blue.

### Ablation alpha encoding
When ablating components of one method, use a **single color with varying alpha**:
```python
color = (0.215686, 0.458824, 0.729412)   # blue_secondary as RGB tuple
alphas = np.linspace(0.2, 1.0, n_variants)
colors = [(color[0], color[1], color[2], a) for a in alphas]
# alpha=1.0 → full method, alpha=0.2 → minimal/ablated variant
```

---

## 4) Layout and Composition

### Figure sizes (1:1 physical journal width)
| Figure type | Typical figsize (inches) |
|-------------|--------------------------|
| Single-column figure (`89 mm`) | (3.50, 2.4–3.4) |
| 1.5-column figure (`140 mm`) | (5.51, 3.0–4.6) |
| Double-column composite (`183 mm`) | (7.20, 4.2–6.5) |
| Stacked shared-axis series | (3.50–7.20, 2.8–4.8) |
| Compact single heatmap | (3.50–5.51, 2.5–3.8) |

**Rule**: Keep width and height at exact final manuscript dimensions so `6.5–7.0 pt` `Arial` and `0.50 pt` spines reproduce accurately without rescaling.

### Dedicated legend panel
For multi-axis figures, the **last subplot is legend-only**:
```python
ax_legend = fig.add_subplot(1, n+1, n+1)
ax_legend.legend(handles, labels, fontsize=..., loc='center', frameon=False)
ax_legend.set_axis_off()
```

### Dynamic y-axis scaling
Never use fixed 0–100 when values sit in a narrow band.
Tighten limits to data range: e.g., `ax.set_ylim([data.min() - margin, data.max() + margin])`.

### Nature page archetypes from sampled 2026 papers

`Nature` figures were not uniformly dashboard-like. They repeatedly used a few strong page
archetypes:

| Archetype | Layout signal | Practical rule |
|-----------|---------------|----------------|
| Schematic-led composite | One wide story panel with smaller quant panels below | Give the schematic the visual hierarchy; supporting plots should validate, not compete |
| Dark image plate | Repeated black tiles with fluorescent channels | Use black only inside the image plate region; keep scale bars, gutters, and channel labels high-contrast |
| Clinical triptych | Top longitudinal row, middle forest row, bottom summary row | Reuse the same column logic across outcomes and put the shared legend above the row |
| Asymmetric hero layout | One dominant circular/schematic panel plus small support plots | Let one panel span multiple grid cells; equal panel sizes are not required |

### Panel labels and gutters

- Use small bold lowercase panel letters near the top-left edge.
- Keep gutters tight but real; increase spacing when dark and light modalities touch.
- Leave extra bottom clearance when a dense caption will sit immediately below the figure.
- Avoid decorative panel boxes. Alignment and whitespace should carry the structure.

### Legend economy and direct labelling

- Use direct labels when regions, channels, or line identities are spatially stable.
- Prefer one shared legend strip above a row rather than repeating legends inside several axes.
- Dense categorical area plots often read better with embedded text than with a detached legend.
- If a legend exists, it should usually be frameless and visually quieter than the data.

### X-tick suppression
When bars represent methods and the legend already names them:
```python
ax.set_xticks([])   # hide x-tick labels; use legend + panel title instead
```

---

## 5) Bar Chart Rules

### Vertical bars (comparison)
```python
bars = ax.bar(
    x_positions,
    values,
    yerr=std_values,
    capsize=2.2,
    color=colors,
    label=method_names,
    edgecolor='#2B3130',  # crisp hairline separation
    linewidth=0.45,
)
```

### Horizontal bars (ablation)
```python
ax.barh(
    y_positions,
    values,
    xerr=std_values,
    color=[(r, g, b, alpha) for alpha in alphas],
    ecolor='#000000',
    capsize=2.2,
)
```

### In-bar value annotation
Print exact numbers inside or above bars at `5.8–6.3 pt` `normal` weight without a grid, enforcing WCAG contrast (`CR >= 4.5:1` for white, otherwise `#000000`):
```python
for bar, value, bar_color in zip(bars, values, colors):
    textcolor = contrast_text_color(bar_color)
    ax.text(bar.get_x() + bar.get_width()/2,
            bar.get_height() + offset,
            f'{value:.2f}',
            ha='center', va='bottom',
            fontsize=6.0, color=textcolor, fontweight='normal')
```

### Hatch encoding for print-safe grayscale
```python
hatches = ['/', '\\', '.', 'x', 'o']
for bar, hatch in zip(bars, hatches):
    bar.set_hatch(hatch)
```

### Error bar styling
```python
error_kw = {
    'elinewidth': 0.7,
    'capthick': 0.7,
    'capsize': 2.2,
}
```

---

## 6) Line / Trend Plots & Vector Overlays

- Line width: `1.1–1.35 pt` (default `1.25 pt`) with controlled alpha.
- **Zero white marker halos (mandatory)**: NEVER set `mec='white'` on connected line-and-marker plots — white rims cut visible blank gaps between lines and dots. Use `mfc=col, mec=col, mew=0.0` for filled markers and `mfc='white', mec=col, mew=0.85` for open/hollow markers so the connecting curve meets the marker seamlessly.
- Dense smooth/analytical sensitivity curves (e.g., parameter sweeps) should omit redundant periodic markers and use clean continuous strokes (color + linestyle) while marking only meaningful critical/crossover points.
- **Clean schematic & map vectors**: NEVER draw thick white casings behind route lines or `ec='white'` borders around arrowheads on 3D site renders, plans, or schematic graphs (`ec='none'` on filled arrowheads).
- Put one shared frameless legend above the stacked or parallel group rather than repeating it per axis.
- Keep the exact same color for each physical condition or method across every coupled panel.
- Suppress redundant x-tick labels on upper stacked axes sharing a common time axis.
- `fill_between` for uncertainty bands uses the series stroke color at `alpha=0.14–0.18` with `edgecolor='none'` (never bright/vivid green shading).
- Reference thresholds as subtle dashed horizontal lines: `ax.axhline(y=..., linestyle='--', color='#5C646B', linewidth=0.55)`.
- No grid; sparse outward ticks guide the eye.

### Anti-Sparsity & Proportional Density Rule
- Match panel footprint to data cardinality: never stretch a `3–8` bar horizontal chart or stacked strip across the full `183 mm` width alone; place it alongside companion plots in a balanced multi-column row (`width ~ 48–68 mm`, bar pitch `3.5–5.0 mm`).
- Keep discrete status/stability matrices tight and contiguous (`gap <= 0.08`, fine `0.35 pt` white dividers) instead of sprawling isolated tiles.
- Target compact composite heights (`105–155 mm` for standard 4–6 panel quantitative figures) and share axes across paired side-by-side panels.

---

## 7) Heatmap Rules

```python
import matplotlib as mpl

# Diverging (positive/negative): use Red + Blue colormaps per column direction
cmap_pos = plt.cm.Reds
cmap_neg = plt.cm.Blues_r

# Masked NaN cells show as white
cmap.set_bad(color='white')

# Normalize per column
norm = mpl.colors.Normalize(vmin=col_min, vmax=col_max)

# Remove frame
ax.set_frame_on(False)

# Remove tick marks, keep labels
ax.tick_params(axis='x', which='both', bottom=False, top=False, length=0)
```

Cell text contrast:
```python
r, g, b, _ = cmap(norm(value))
luminance = 0.299*r + 0.587*g + 0.114*b
text_color = 'white' if luminance < 0.5 else 'black'
```

---

## 8) Radar / Polar Charts

- Project: `fig.add_subplot(projection='polar')`.
- Remove default grid and spines; draw custom spokes and contour polygons.
- Normalize per-spoke to display range (e.g., 45–90) using per-benchmark tick lists.
- Use `ax.set_theta_zero_location('N')` to start at top.
- Legend: `bbox_to_anchor=(1.40, 0.05)` outside right edge.

---

## 9) Export Policy

### SVG is the required primary format

SVG preserves editable text (when `svg.fonttype = 'none'`), supports lossless scaling,
and is required for any figure where text labels may need post-hoc alignment in
Illustrator or Inkscape. Always save SVG first.

```python
import os
os.makedirs('./figures/', exist_ok=True)
fig.tight_layout(pad=2)   # default; use pad=1 for compact multi-panel

# ── PRIMARY ── editable vector, text as <text> nodes ─────────────────────────
fig.savefig('./figures/name.svg', bbox_inches='tight')

# ── SECONDARY ── raster for quick preview / submission portals ────────────────
fig.savefig('./figures/name.png', dpi=300, bbox_inches='tight')

plt.close(fig)   # always close to free memory
```

**DPI guide (PNG only)**:
- `dpi=300` — standard for all figure types.
- `dpi=600` — dense bar panels with many methods.

**Never** use `svg.fonttype = 'path'` (matplotlib default): it converts glyphs to bezier
curves, breaking text editability. The mandatory three rcParams lines (see api.md) must
be set before any `savefig` call.

---

## 11) Multi-Panel Information Architecture

### Rule: Every panel must answer a unique scientific question

In a multi-panel figure, each panel should be independently informative. Covering one panel must leave a gap that cannot be recovered from the others.

**Recommended three-level progression**:

| Level | Question answered | Typical encoding |
|-------|------------------|-----------------|
| Overview | "What is the landscape?" | Stacked bar, composition |
| Deviation | "What is distinctive per group?" | Z-score heatmap (diverging cmap) |
| Relationship | "How do variables co-vary?" | Scatter / bubble plot |

### Anti-redundancy checklist

Before finalising:

- [ ] Panel b does **not** re-display the same data as panel a in a different visual form
- [ ] Panel c adds a dimension absent from a and b (e.g., correlation, biological relationship)
- [ ] Each panel has its own axis-label vocabulary (different x/y quantities)

### Common redundancy traps

| Trap | Example | Fix |
|------|---------|-----|
| Absolute + absolute | Stacked bar (%) + heatmap of same % | Replace heatmap with z-score deviation |
| Subset of parent | Tumor-only ranked bar is just one column of the stacked bar | Swap for scatter: tumor % vs. immune % |
| Two rankings | Two ranked bars on related metrics | Replace one with scatter / bubble |
| Different chart, same data slice | Pie + stacked bar | Merge or replace one with a relationship plot |

### Z-score deviation heatmap (complement to a composition bar)

When panel a shows absolute composition, panel b should show **what is atypical** per group:

```python
# heat: DataFrame (cohorts × cell-type categories), values in %
z = (heat - heat.mean(axis=0)) / heat.std(axis=0)
im = ax.imshow(z.values, cmap="RdBu_r", aspect="auto", vmin=-2.5, vmax=2.5)
# colorbar label:
cbar.set_label("Z-score vs pan-cohort mean")
```

Use `RdBu_r` (red = enriched above average, blue = depleted). This diverging view is orthogonal to the absolute-percentage view in panel a.

### Bubble scatter (complement to both)

When a = composition, b = deviation, panel c should reveal **biological co-variation**:

```python
# x: dominant compartment (e.g., tumor %)
# y: functional readout (e.g., immune-cell %)
# size: third variable (e.g., stroma %)
ax.scatter(x, y, s=stroma * scale, c=colors,
           edgecolors="white", linewidth=0.8, alpha=0.9)
# Quadrant reference lines at median x and median y
ax.axvline(np.median(x), lw=1.2, ls="--", color="#767676", alpha=0.6)
ax.axhline(np.median(y), lw=1.2, ls="--", color="#767676", alpha=0.6)
```

Label quadrants ("Immune-hot / low tumor", "Immune-desert / high tumor", …) with small grey text.

---

## 10) Reproduction Checklist

To match Nature / Nature Communications print standards:

- [ ] **MANDATORY first lines**: `font.family='sans-serif'`, `font.sans-serif=['Arial','Helvetica','DejaVu Sans']`, custom Arial `mathtext`, `svg.fonttype='none'`, `pdf.fonttype=42`
- [ ] **Save SVG + TrueType PDF + 600 DPI PNG** at exact physical print width (`89 / 140 / 183 mm`)
- [ ] **All-black data text (zero white text on charts)**: `#000000` everywhere including inside bars, stacked bars, timelines, and lightness-capped heatmaps (`CR >= 6.5:1`); zero colored prose text; zero white-on-red callouts
- [ ] **Harmonious editorial palette & whisper shading**: steel blue `#2C5E8A` / muted sage `#4D7C6F` / terracotta `#B84A3E` / warm ochre `#C4882E`; zero heavy black-navy + bright emerald clashes; zero vivid green shaded regions
- [ ] **Seamless line–marker continuity**: zero `mec='white'` gaps between lines and dots (`mew=0.0` filled or `mfc='white', mec=col` open)
- [ ] **Clean schematic/map vectors**: zero white borders or casings around route lines and arrowheads on 3D/plan/schematic overlays
- [ ] **Compact data-ink density**: no sparse full-width `3–8` bar strips or sprawling tiled matrices; paired panels share axes with inner ticks suppressed
- [ ] **Zero pill badges / text backgrounds**: no rounded UI pills, no dark translucent overlays on 3D/photo plates, all legends `frameon=False`
- [ ] **Strict two-weight typography**: `bold` ONLY on lowercase panel letters `a`, `b`, `c`, `d` (`8.5 pt`); all other text `normal` (`6.0–7.0 pt`)
- [ ] **Minimalist text budget**: no sentence-length subplot titles; no duplicated numbers across panels; inner ticks suppressed on stacked shared-axis subplots
- [ ] **Consistent palette across coupled panels**: same condition/method keeps identical hue and line style; restrained print tones on geometric marks only
- [ ] Open L-axes for categorical bar charts; closed `0.50 pt` `#000000` boxes for coupled physical/simulation plots
- [ ] Black background used only for microscopy imaging plates, never for ordinary plots
- [ ] `plt.close(fig)` after save
