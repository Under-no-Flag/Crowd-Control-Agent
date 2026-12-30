# 2026 Nature Sample Observations

This note captures page-level figure patterns observed from a local 2026 sample of `Nature`
papers, plus one `Nature Biomedical Engineering` paper used as a clinical / ML-adjacent
cross-check.

Sampled figure sources:

- `s41586-026-10408-8` — wide schematic-led materials figure with supporting quant panels
- `s41586-026-10426-6` — dark whole-brain image plate with repeated views
- `s41586-026-10393-y` — clinical triptych: longitudinal lines, forest plots, summary bars
- `s41586-026-10257-5` — dense categorical stacked-area panels with direct labels
- `s41586-026-10439-1` — asymmetric genomics figure with one dominant circular panel
- `Expert-level detection of pathologies...` — compact medical / ML figure conventions

## Archetype 1: Schematic-led composite

Seen in the printable meta-assemblies paper.

Actionable rules:

- Let the schematic occupy roughly `45–60%` of figure height.
- Use the **same physical/material palette** in the supporting plots; do not switch to generic method colors below the schematic.
- Zoom callouts should use one repeated accent style across the figure, for example a single dashed red outline family.
- Reserve at least one supporting panel for a real-world photograph or experimental snapshot when the story needs scale validation.
- Supporting quantitative panels should be smaller, cleaner and less saturated than the schematic so the eye reads the page in the intended order.

## Archetype 2: Dark image plate

Seen in the astrocyte brain-network figure.

Actionable rules:

- Use a black facecolor only for the image plate region, not for the whole page.
- Pair grayscale context with one or two fluorescent channels; the sample repeatedly used cyan and magenta.
- Keep crops, scale bars and view boxes geometrically consistent across rows and columns.
- Use white gutters and white scale bars so the plate stays legible after print/export compression.
- Put row labels and channel labels directly on the image plate; avoid detached legends.

Recommended accent set for this modality:

```python
CYAN = "#22D7E6"
MAGENTA = "#FF2AD4"
GREY_CONTEXT = "#B8B8B8"
```

## Archetype 3: Clinical triptych

Seen in the OTOF gene-therapy paper.

Actionable rules:

- Top row: line plots or longitudinal summaries, usually sharing one legend strip above the row.
- Middle row: forest-plot style effects with a dashed vertical reference line and light category bands.
- Bottom row: compact summary bars, often binary or stacked-percentage bars.
- Keep columns semantically parallel. If the first column is `ABR`, the next columns should reuse the same row logic rather than introducing a new layout.
- Baseline / reference series can be black or dark grey; follow-up or intervention groups can use a restrained warm/cool sequence.

Recommended design signal:

- Legends belong outside the data region when there are many timepoints.
- Group bands in forest plots should be pale and subordinate, never more salient than the confidence intervals.

## Archetype 4: Dense categorical physical-science panel

Seen in the condensation-sequence figure.

Actionable rules:

- Direct-label regions when the plot has many semantically intrinsic categories.
- Use hatching or texture overlays when neighboring fills are close in luminance or may print poorly.
- Reuse the exact same axis limits and panel geometry across the full grid.
- Prefer embedded labels over a detached mega-legend when each panel repeats the same categorical structure.

## Archetype 5: Asymmetric mixed-modality figure

Seen in the rediploidization genomics figure.

Actionable rules:

- Do not force equal panel sizes. Let the biologically central panel dominate.
- Use small supporting plots around the hero panel to answer narrower questions.
- Keep a tight, reused color mapping across all modalities, for example `wave 1 / wave 2 / wave 3` or `baseline / highlight / neutral`.
- Use whitespace and alignment, not decorative frames, to signal grouping.

## Archetype 6: Multi-modal simulation & physical-system composite

Observed in high-impact simulation, robotics, and collective-dynamics articles:

Actionable rules:

- **Three-stage visual chain**: pair (1) 3D simulation or photo snapshots framed with crisp `0.50 pt` `#000000` hairlines and **plain `#000000` regular headers placed above each frame on the white margin** (zero pill badges, zero translucent corner overlays, zero red callout boxes), (2) a clean geometric mechanism visual (e.g., 3D surface or vector diagram) using the same muted palette, and (3) tightly coupled quantitative panels in closed `0.50 pt` hairline boxes with shared axes (inner tick labels suppressed), consistent condition hues across coupled panels, and one shared frameless legend.
- **Monochrome all-black text & two-weight discipline**: keep 100% of prose, ticks, tags, headers, and numeric callouts (including inside bars, timelines, and lightness-capped heatmaps) pure `#000000` `normal` weight; reserve `bold` strictly for lowercase panel letters (`a`, `b`, `c`, `d`).
- **Minimalist text budget**: use `<= 4`-word identifiers and concise callouts; offload narrative sentences and duplicated numbers to the caption.
- **Separate line/accent colors from area fills & ban white halos**: pair desaturated editorial strokes (`#2C5E8A` steel blue, `#4D7C6F` muted sage, `#B84A3E` terracotta, `#C4882E` warm ochre) with medium-light fills (`CR >= 6.5:1` against `#000000`, eliminating white text on data charts); never put `mec='white'` halos on line-plot markers or white casings on schematic/3D route arrows; never use vivid green shaded bands.
- **Zero stretched empty bands or matrices**: keep `3–8` bar horizontal charts compact beside companion panels (never spanning `183 mm` alone) and keep low-row or discrete status matrices compact/contiguous so every panel has balanced data-ink density.

## Cross-cutting Nature rules from the sample

- Panel labels are small bold lowercase letters near the top-left corner, not large badges.
- Figure pages are narrative, not dashboard-like. A dominant panel is normal.
- Legends are often omitted if direct labeling is possible.
- Background discipline matters more than ornament. White for charts, black only for image plates.
- Saturated colors are used sparingly and usually mean either a true experimental channel or a highlighted subgroup.
- When several modalities coexist, keep axis-heavy plots visually quieter than schematics or imaging panels.
- Gutters are slightly larger when dark panels touch light panels or when modalities change.

## Palette guidance by modality

- Materials / mechanism pages:
  `aqua`, `teal`, `lilac`, `soft violet`, with one red accent for callouts only.
- Imaging plates:
  `black` + `grey context` + `cyan` + `magenta`.
- Clinical quantitative figures:
  `black baseline`, then restrained warm/cool follow-up hues, with pale group shading.
- Genomics / systems figures:
  `neutral greys` plus one `red family` and one `blue family` for highlighted biological states.

## What not to copy blindly

- Do not import a bright multi-hue palette just because one sampled physical-science figure used many fills. That only works when the categories are intrinsic phases/materials and directly labeled.
- Do not place all Nature figures on black backgrounds; that was specific to the imaging plate archetype.
- Do not force a legend into every panel. Many sampled figures read better with direct labels or one shared legend strip.
