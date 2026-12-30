# Method & Conceptual Schematic Standard

Use this reference whenever designing or revising **Type M1** (closed-loop system/algorithm architecture diagrams) or **Type M2** (purely symbolic mathematical/physical mechanism diagrams) for Problem Formulation and Methodology chapters. It complements the quantitative data-figure specification in `SKILL.md`.

## Two Schematic Archetypes

| Type | Purpose | Structure |
|------|---------|-----------|
| **M1 — Closed-Loop Architecture** | Show module inputs, operators, branching conditions, feedback loops, and outputs | Clean hairline rectangles (`0.50 pt`), named symbolic arrows, explicit loop return paths, zero UI dashboard chrome (no colored top headers, no left-edge accent stripes, no `✓/✗` icons) |
| **M2 — Symbolic Mechanism Triptych** | Turn core equations into immediate geometric intuition (transforms, bounds, invariances, relaxations) | `a → b → c` causal progression where each panel isolates one operator or geometric property solved directly from the exact equations |

## Six Mandatory Laws for Method & Concept Schematics

1. **Pure Symbolism & Exact-Equation Geometry**:
   - Zero experimental numbers, zero concrete dataset/site names, and zero hyperparameter values in methodology schematics.
   - Keep only mathematical anchors (`0`, `1`) plus symbolic ticks (`v_sat`, `b_H`, `-b`, `+b`, `l_1`, `r_1`, `R_0`, `R_{u'}`).
   - Compute every curve, envelope, dual SOCP bound, ellipsoid cross-section, and sweep-line cut numerically from the paper's exact equations and assert geometric invariants (e.g., `socp_upper <= ridge_upper`).
2. **Causal Progression & Zero `(Eq. x)` Clutter**:
   - Order panels left-to-right along the mathematical causal chain (`a → b → c`).
   - Do **not** print `(Eq. 4.1)` or `(Eqs. 4.4–4.7)` inside subplot titles, annotations, or legends. Use short (`<= 4`-word) mechanism titles and move all equation numbers to the figure caption.
3. **Monochrome Text & Strict Two-Weight Hierarchy**:
   - Build at 1:1 physical journal width (`89 / 140 / 183 mm`) using `Arial` (`['Arial', 'Helvetica', 'DejaVu Sans']`) and matching custom Arial mathtext.
   - Reserve `fontweight='bold'` **exclusively** for lowercase panel letters (`a`, `b`, `c` at `8.5 pt`).
   - Keep every title (`6.9–7.0 pt`), axis label (`6.8–7.0 pt`), symbolic tick (`6.0–6.4 pt`), legend (`5.6–6.0 pt`), and callout (`5.6–6.2 pt`) in `normal` weight and **100% pure `#000000`** (no grey/faded text). Express visual hierarchy strictly via geometry (solid vs. dashed strokes, line width, whisper-pale region shading), never by fading text into grey. Never tint words blue, green, orange, or grey to match or deemphasize curves.
4. **Direct Curve-End Labeling, Geometric Domain Partitions & Zero Pill Badges**:
   - When 2–3 curves separate naturally at their right end or boundary, label symbols directly beside the curve ends instead of adding an internal legend box.
   - **Domain-label discipline**: delete words that merely restate self-evident geometry (e.g., `Capped` under a plateau marked `b_H`, or a floating `Exceedance side` corner label on a residual plot already anchored at `0`). When two physical regimes genuinely need labeling across a threshold (e.g., `Safe` vs. `Exceedance` at `v = 0`), give both sides balanced horizontal span, separate them with a crisp dashed threshold line plus whisper-pale single-side shading (`#F2F5F8`), and center pure `#000000` regular labels inside each domain.
   - For multi-element panels where direct labeling would clutter geometry (envelopes + two sample types + one-sided ray), place a compact frameless legend (`frameon=False`) cleanly outside the axes (above or below).
   - Strictly forbid rounded white/colored text backgrounds (`bbox=None`). Route thin `0.50–0.55 pt` `#000000` hairline pointer arrows into clean whitespace.
5. **Low-Saturation Zero-Red / Zero-Purple `CONCEPT_PALETTE`**:
   - Color encodes geometry only (lines, markers, soft area fills), never prose text.
   - Never use red/crimson or purple/violet in methodology or concept schematics:

| Role | Stroke / Marker Hex | Soft Fill Hex | Typical Use |
|------|---------------------|---------------|-------------|
| Primary / tight bound | `#2C5E8A` (steel blue) | `#C7D9EA` / `#EDF3F8` | Tight SOCP envelope, capped hard transform, isolated hierarchical set |
| Invertible / feasible support | `#4D7C6F` (muted sage-slate) | `#D7E5DE` | Invertible soft transform, two-sided consistent observations (zero vivid mint) |
| One-sided / relaxation contrast | `#BD7438` (terracotta-ochre) | `#F4E8D8` | One-sided exceedance ray, global inflation cap, conflict cut lines |
| Secondary mark accent | `#C4882E` (warm ochre) | — | Auxiliary marker highlights |
| Baseline / outer bound / guides | `#4E555B` / `#707880` | `#E9EDF0` | Identity slope, fast outer band, initial ball `R_0`, reference lines `#8E969E` |

6. **1:1 Visual Density & Vector Export QA**:
   - Keep panels compact and balanced with zero empty dead space, open L-axes or clean origin hairlines (`0.50 pt` `#000000`), and zero background gridlines.
   - Export editable SVG (`svg.fonttype='none'`), TrueType PDF (`pdf.fonttype=42`), and 600 DPI PNG, then visually inspect the rendered PNG at high resolution before delivery.

## Matplotlib Implementation Checklist

```python
from experiment_style import CONCEPT_PALETTE, apply_style, figure_size, add_panel_label, save_figure_bundle

apply_style()
fig = plt.figure(figsize=figure_size("full", height_mm=78))
# Direct curve-end label (no internal legend, no color text, no bbox)
ax.text(x_end, y_end, r"$\psi_H(v)$", fontsize=6.0, color="#000000", va="center", ha="left")
# External frameless legend only for multi-element panels
ax.legend(loc="upper center", ncol=2, frameon=False, fontsize=5.6, bbox_to_anchor=(0.50, -0.22))
```
