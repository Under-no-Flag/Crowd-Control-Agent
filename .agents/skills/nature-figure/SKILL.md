---
name: nature-figure
description: >-
  Submission-grade Nature/high-impact journal figure workflow for Python or R. Use whenever the user asks to create, revise, audit, or polish manuscript figures, multi-panel scientific plots, or journal-ready SVG/PDF/TIFF outputs, especially for Nature-family or other high-impact journals. Before plotting, define the figure's conclusion, evidence logic, export needs, and review risks. If the user has not chosen Python or R, ask "Python or R?" and stop. Use only the selected backend for figure generation, previewing, exporting, and QA. Supports matplotlib/seaborn and ggplot2/patchwork/ComplexHeatmap. Not for dashboards or Illustrator/Figma-first infographics.
---

# Nature Figure Making Skill

A guide for producing publication-quality scientific figures as a visual argument, not
as isolated pretty plots. Every figure starts from a claim, an evidence hierarchy, and a
review-risk check before code or aesthetics.

The older Python/matplotlib rules in this skill remain valid. The skill now also supports
R, especially `ggplot2 + patchwork + ComplexHeatmap + ggrepel + svglite/cairo_pdf + ragg`.
If the user provides a private plotting template collection, use it only as an internal
adaptation source and do not reveal its path, filenames, or provenance in user-facing output.

Color and typography policy: follow the **authentic *Nature* / *Science* editorial print-figure spec (v2)** (`Arial` at 1:1 physical journal width — `89 mm` single column, `140 mm` 1.5 column, `183 mm` double column — with matching custom `Arial` mathtext, pure `#000000` hairline axes at `0.50 pt`, frameless legends, and white canvas):

### Seven Mandatory Publication Visual Laws
1. **Monochrome All-Black Text Law (Zero White Text on Data Charts)**: All axis labels, tick labels, panel headers, legends, state stamps, callouts, AND **all numeric labels inside bars, stacked bars, timeline blocks, and annotated heatmaps** MUST be **100% pure black `#000000`**. Achieve this by capping Tier-2 area fills and sequential/diverging heatmap ramps to medium-light editorial luminance (`WCAG CR(#000000, fill) >= 6.5:1`), eliminating jarring black/white text flips and murky white-on-blue cells. White text is permitted **exclusively** on dark-background microscopy / volume-rendering plates — never on standard data plots, stacked bars, or numeric heatmaps.
2. **Zero Text-Background / Zero Pill-Badge Law**: Strictly forbid rounded UI pill badges (`boxstyle='round,...'`), colored/red text boxes, and dark translucent corner pills on both data plots and 3D/photo plates. Label 3D simulation or photo plates with plain `#000000` regular headers outside and above the `0.50 pt` black hairline image frame on the white margin, and keep all legends `frameon=False`.
3. **Strict Two-Weight Typography Law**: Use `Arial` first (`['Arial', 'Helvetica', 'DejaVu Sans']`) with matching custom Arial mathtext (`mathtext.fontset='custom'`, `rm='Arial'`, `it='Arial:italic'`, `bf='Arial:bold'`, `sf='Arial'`, `tt='Courier New'`, `cal='DejaVu Sans:italic'`, `fallback='stixsans'`). Reserve `fontweight='bold'` **exclusively** for lowercase panel letters (`a`, `b`, `c`, `d` at `8.5 pt`); all other text (`6.0–7.0 pt`) MUST use `normal` weight.
4. **Harmonious Editorial Palette & Low-Chroma Shading Law**: Ban heavy near-black navy + vivid emerald/mint + neon crimson/yellow clashes (`#093964`, `#38B082`, `#E82056`, `#FEC84E`). Use refined desaturated print strokes (`JOURNAL_STROKE`: steel blue `#2C5E8A`, muted sage-slate `#4D7C6F`, terracotta-brick `#B84A3E`, warm ochre `#C4882E`, charcoal `#4E555B`) paired with medium-light area fills (`JOURNAL_FILL`: `#6C94BC`, `#BFD5E8`, `#96B5A3`, `#E5C687`, `#D88D84`, `#E2E6EA`). **Strictly forbid vivid green/mint shaded regions or highlight boxes**; use whisper-pale washes (`#EAF0F6` pale steel, `#F4ECE0` warm sand, `#F3F5F6` cool grey) or series-colored `fill_between` at `alpha=0.14–0.18` with `edgecolor='none'`.
5. **Seamless Line–Marker Continuity Law**: **Strictly forbid white marker outlines (`mec='white'`) on connected line plots**, which punch visible blank gaps between lines and dots. Filled markers MUST use `mfc=col, mec=col, mew=0.0` (seamless junction with the line); hollow/open markers MUST use `mfc='white', mec=col, mew=0.85` (colored line enters the colored rim directly). Dense smooth/sensitivity curves should avoid gratuitous marker dots and mark only meaningful critical/crossover points.
6. **Clean Vector Overlay & Schematic Hygiene Law**: **Strictly forbid white casings or white outlines around lines, leaders, and arrowheads** on 3D site renders, plans, and schematic graphs (always set filled arrowheads `ec='none'`, and never double-draw a thick white backing line behind arrows). On shaded grey 3D renders (`L ≈ 0.10–0.40`), lift overlay strokes to mid-high lightness in the same hue family (`JOURNAL_3D_OVERLAY`: `#4A9AE8`, `#6EC0A3`, `#E6B84D`) so routes read cleanly without dark muddiness or white borders.
7. **Data-Ink Density & Proportional Layout Law**: Match every panel's physical dimensions to its actual data cardinality. Never stretch a `3–8` bar chart or stacked bar across the full `183 mm` double-column width alone; place it alongside companion panels in a compact multi-column grid (tight bar pitch `3.5–5.0 mm`, `height_ratio = 0.70–0.78`). Keep discrete tile matrices tight and contiguous (fine `0.35 pt` dividers, zero sprawling white gaps). Share axes across paired panels and suppress redundant inner tick labels. Ban sentence-length subplot titles (`<= 4`-word identifiers; offload narrative to the caption) and keep double-column composite height compact (`~105–155 mm` for standard quantitative figures).

Palette policy (color belongs strictly to geometric marks — lines, symbols, surfaces, shaded regions — never to prose text):
- **Tier 1 (`JOURNAL_STROKE` — lines, markers, critical marks at `1.25 pt`)**: `#2C5E8A` steel blue, `#4D7C6F` muted sage-slate, `#B84A3E` terracotta-brick, `#C4882E` warm ochre (`#8C611E` darkened), `#CC7043` muted rust, `#6B8CAE` soft steel, `#4E555B` charcoal.
- **Tier 2 (`JOURNAL_FILL` — 2D area fills: bars, stacked bars, timelines, heatmaps, surfaces)**: `#6C94BC` steel blue (`CR=6.6:1` vs black), `#9BB9D6` mid steel (`10.3:1`), `#BFD5E8` light steel (`13.9:1`), `#96B5A3` muted sage (`9.4:1`), `#E5C687` warm sand (`12.8:1`), `#D88D84` muted terracotta-rose (`8.1:1`), `#E7B7B0` soft rose (`11.8:1`), `#E2E6EA` cool mist (`16.7:1`), plus whisper tints `#EAF0F6` / `#F4ECE0` / `#F4E4E1` / `#F3F5F6`.
- **Heatmap Lightness Cap**: Truncate sequential and diverging heatmap colormaps so the darkest annotated cell still gives `CR >= 6.5:1` against `#000000` (e.g., `#F7F9FB → #DDE7F1 → #B8CFE3 → #8FB2D3 → #6C94BC`), keeping 100% of numeric cell labels pure black.
- **Multi-Modal Composite Priority**: when explaining physical, spatial, or simulation systems, combine **cleanly framed 3D/photo plates** (`0.50 pt` `#000000` border, plain-black header above the frame, zero overlaid pill badges, zero white-bordered arrows) + **compact mechanism geometry** + **tightly coupled shared-axis quantitative panels** sharing one restrained editorial palette. Prefer **unified method families across all panels** over maximal hue separation. For dense Nature Machine Intelligence-style pastel pages, the alternative `NMI pastel` family is documented in `references/api.md`.

## First move: figure contract before plotting

Before generating or editing code, establish the contract below.

**Backend selection is a blocking gate.** If the user has not explicitly chosen Python
or R in the current request or provided a clearly language-specific input file/workflow,
ask one concise question: **Python or R?** Then stop and wait for the user's answer.
Do not generate mock data, write scripts, create figures, or choose Python/R by default.
This overrides general autonomy/default-execution behavior for figure tasks.

**The selected backend is exclusive for all figure generation.** Once Python or R is
selected, every plotting script, preview image, SVG/PDF/TIFF/PNG export, QA render,
and visual workaround must be produced by that same backend. Do not use Python to
draw a preview for an R figure, and do not use R to draw a preview for a Python figure,
even if the selected runtime or packages are missing locally. The non-selected language
may only be used for non-visual file inspection or data conversion when it does not
open a graphics device, import plotting libraries, create image/vector files, or
change the final visual appearance.

**Missing runtime/package rule.** After the backend is selected, check the selected
runtime early (`Rscript`/R for R; Python and required plotting packages for Python).
If the selected runtime or required packages are unavailable, stop before rendering
and report the exact blocker. You may provide a selected-backend script and installation
commands, or ask permission to install dependencies, but you must not fall back to the
other language to make a substitute figure.

Only recommend a backend when the user explicitly asks you to choose or recommend one.
In that case, use `references/backend-selection.md`, state the reason, and then proceed
with the recommended backend.

1. Core conclusion: write the one-sentence claim the figure must defend.
2. Evidence chain: map each planned panel to the claim, and drop panels that do not carry
   a unique piece of evidence.
3. Archetype: classify the figure as `quantitative grid`, `schematic-led composite`,
   `image plate + quant`, or `asymmetric mixed-modality figure`.
4. Backend: use the selected Python or R track exclusively for all figure drawing,
   previewing, exporting, and visual QA. Do not cross-render with the other language.
5. Journal/export contract: set final dimensions, editable text, source data, statistics,
   image-integrity notes, and export formats before styling.

The highest-priority rule is: **the chart serves the scientific logic**. Aesthetic polish,
template matching, and complex layout are subordinate to making the core conclusion clear,
defensible, and reviewable.

## User-facing privacy rule

Do not disclose private local paths, private filenames, chat-attachment names, internal
reference filenames, template identifiers, or the provenance of private working materials
in user-facing replies, generated code comments, figure legends, reports, or manuscript
text. Use generic descriptions such as "the provided R template collection", "a private
working draft", or "the internal figure contract". Only reveal an exact path or source
file when the user explicitly asks for that audit trail.

## Python quick-start

**Python-only execution rule.** When the user has selected Python, do all figure
drawing, previewing, exporting, and visual QA in Python. Do not call R/ggplot2,
ComplexHeatmap, patchwork, or any R graphics device to create a temporary preview,
fallback export, or layout approximation. If Python or required Python plotting
packages are missing, stop before rendering and report the missing dependency. You
may still write the Python script, provide `pip`/environment install commands, or
ask permission to install dependencies, but do not cross-render the figure in R.

```python
import matplotlib as mpl
import matplotlib.pyplot as plt

mpl.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "mathtext.fontset": "custom",
    "mathtext.rm": "Arial",
    "mathtext.it": "Arial:italic",
    "mathtext.bf": "Arial:bold",
    "mathtext.sf": "Arial",
    "mathtext.tt": "Courier New",
    "mathtext.cal": "DejaVu Sans:italic",
    "mathtext.fallback": "stixsans",
    "svg.fonttype": "none",          # editable text in SVG
    "pdf.fonttype": 42,              # editable TrueType text in PDF
    "font.size": 6.8,                # 1:1 physical journal width (89 / 140 / 183 mm)
    "axes.titlesize": 7.0,
    "axes.titleweight": "normal",    # bold reserved strictly for panel letters a, b, c, d
    "axes.labelsize": 7.0,
    "axes.labelweight": "normal",
    "xtick.labelsize": 6.5,
    "ytick.labelsize": 6.5,
    "legend.fontsize": 6.3,
    "text.color": "#000000",
    "axes.labelcolor": "#000000",
    "axes.edgecolor": "#000000",
    "xtick.color": "#000000",
    "ytick.color": "#000000",
    "axes.spines.right": False,
    "axes.spines.top": False,
    "axes.linewidth": 0.50,          # crisp pure-black hairline axes
    "xtick.major.width": 0.50,
    "ytick.major.width": 0.50,
    "xtick.major.size": 2.3,
    "ytick.major.size": 2.3,
    "axes.grid": False,
    "lines.linewidth": 1.25,
    "lines.markersize": 3.4,
    "lines.markeredgewidth": 0.0,    # seamless line-marker continuity (NEVER mec='white')
    "patch.edgecolor": "none",
    "legend.frameon": False,
    "savefig.dpi": 600,
})

def save_pub_py(fig, filename, dpi=600):
    fig.savefig(f"{filename}.svg", bbox_inches="tight")
    fig.savefig(f"{filename}.pdf", bbox_inches="tight")
    fig.savefig(f"{filename}.png", dpi=dpi, bbox_inches="tight")
```

Use `text.usetex = True` only when LaTeX is installed and math-rich labels are required.

## R quick-start

```r
library(ggplot2)
library(patchwork)

theme_set(
  theme_classic(base_size = 6.5, base_family = "Arial") +
    theme(
      axis.line = element_line(linewidth = 0.35, colour = "black"),
      axis.ticks = element_line(linewidth = 0.35, colour = "black"),
      legend.title = element_text(size = 6.2),
      legend.text = element_text(size = 5.8),
      strip.text = element_text(size = 6.2, face = "bold"),
      plot.title = element_text(size = 7, face = "bold"),
      panel.grid = element_blank()
    )
)

save_pub_r <- function(plot, filename, width_mm = 183, height_mm = 120, dpi = 600) {
  w <- width_mm / 25.4
  h <- height_mm / 25.4
  svglite::svglite(paste0(filename, ".svg"), width = w, height = h)
  print(plot)
  dev.off()
  grDevices::cairo_pdf(paste0(filename, ".pdf"), width = w, height = h, family = "Arial")
  print(plot)
  dev.off()
  ragg::agg_tiff(paste0(filename, ".tiff"), width = w, height = h, units = "in", res = dpi)
  print(plot)
  dev.off()
}
```

## Default operating stance

- Start by classifying the requested figure into one of four archetypes:
  `quantitative grid`, `schematic-led composite`, `image plate + quant`, or `asymmetric mixed-modality figure`.
- Prefer one **hero panel** plus subordinate evidence panels over filling the canvas with equal-sized subplots.
- **Matrix & barcode aspect-ratio hygiene**: never stretch low-row matrices (e.g., `5×32`) into tall empty vertical columns; keep cells compact/near-square and use the freed vertical space for aligned time-series, marginal summaries, or simulation snapshots.
- **Direct delta & phase cues**: annotate paired comparisons with clean black hairline brackets/deltas (regular `#000000` text, e.g., `−8.1 s`) and tie coupled time-series to physical snapshot windows via subtle vertical shading and plain `#000000` external plate headers — zero pill badges and zero colored text.
- If the user asks for a single chart, still identify its role in the manuscript claim:
  discovery, mechanism, validation, comparison, robustness, or clinical/biological relevance.
- Keep the background white for plots and diagrams; switch to black only for microscopy / volume-rendering image plates.
- Prefer direct labels over legends when categories are spatially fixed or the legend would force unnecessary eye travel.
- For **purely symbolic method and conceptual schematics** (architecture diagrams and exact-equation mechanism triptychs), follow [references/method-concept-schematics.md](references/method-concept-schematics.md): zero site/experimental numbers, zero `(Eq. x)` clutter in titles, direct curve-end labeling, 100% pure `#000000` regular text (`bold` only on `a/b/c`; zero grey regime text — either delete redundant commentary or anchor true threshold partitions with balanced span + dashed boundary + whisper `#F2F5F8` shading), zero pill boxes, and zero-red/zero-purple `CONCEPT_PALETTE` marks.
- Keep one restrained palette per figure: usually one neutral family, one signal family, and one accent family.
- Treat statistics, `n`, error-bar definitions, source-data traceability, and image-integrity notes as part of the figure,
  not as optional caption cleanup.
- When the user asks for broad `Nature` style rather than ML/NMI-specific style, read `references/nature-2026-observations.md` before choosing layout.

## When to load this skill

- Python or R figures for **papers, slides, or reports** targeting Nature, Science, Cell, NeurIPS, ICLR, or similar venues.
- Requests involving **grouped bars, trend lines, heatmaps, radar plots, multi-panel grids**, or **PDF/SVG/high-DPI** output.
- Any mention of "Nature style", "publication figure", "paper figure", "SCI figure", "R plotting template", or "high-quality scientific plot".
- Requests to improve a figure's logic, aesthetics, panel layout, figure legend, export quality, or journal-readiness.

## When NOT to load

- Plotly, Altair, Bokeh, or other interactive/web-first plotting.
- EDA-only plots without a publication target.
- Primary workflow is 3D, GIS, or non-scientific illustration tooling.
- Illustrator / Figma–first layout.

## Related files

| File | Open when |
|------|-----------|
| [references/figure-contract.md](references/figure-contract.md) | Need to convert a user request into core conclusion, evidence hierarchy, panel map, and review-risk checks |
| [references/backend-selection.md](references/backend-selection.md) | User has not chosen Python/R, asks for a recommendation, or a mixed Python/R workflow is possible |
| [references/r-workflow.md](references/r-workflow.md) | User chooses R or provides R scripts/templates/data |
| [references/r-template-index.md](references/r-template-index.md) | Need to adapt a user-provided or private R template collection without exposing source paths |
| [references/qa-contract.md](references/qa-contract.md) | Before final delivery, revision package, microscopy/blot figure, or journal-specific audit |
| [references/design-theory.md](references/design-theory.md) | Typography, color theory, layout rationale, export policy |
| [references/method-concept-schematics.md](references/method-concept-schematics.md) | Purely symbolic method architecture (M1) and exact-equation mechanism triptychs (M2) with zero-red/zero-purple `CONCEPT_PALETTE` |
| [references/api.md](references/api.md) | Python PALETTE, helper function signatures, validation rules |
| [references/common-patterns.md](references/common-patterns.md) | Python layout patterns: hero panels, legend-only axes, dark image plates, asymmetric layouts |
| [references/nature-2026-observations.md](references/nature-2026-observations.md) | Real `Nature` page archetypes: schematic-led composites, dark image plates, clinical triptychs, asymmetric hero layouts |
| [references/tutorials.md](references/tutorials.md) | End-to-end walkthroughs: bars, trends, heatmaps |
| [references/chart-types.md](references/chart-types.md) | Radar, 3D sphere, fill_between, scatter patterns |
