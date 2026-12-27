# Paper B · Generating compatible scenarios in three dimensions

[Full roadmap](roadmap.pdf) · [Scenario generation](panel.pdf) · [Active simulation selection](selection.pdf) · [Physics-guided surrogate modeling](surrogate.pdf) · [Active query score](score.pdf) · [Interactive demonstration](demo.html)

Open layout and data files locally. The demonstration runs offline. Press Replay to follow the candidates, drag to rotate, and use the sample selector to compare the initial and final coordinates. Samples #03 and #25 reach the same boundary point. The example adds #25 only in the interactive view to make deduplication visible.

## Fuzimiao satellite view

The [north-up satellite image](assets/fuzimiao-satellite.jpg) locates Wende Bridge and Wenyuan Bridge on the Inner Qinhuai River in Nanjing. The imagery is a geographic reference. Local counts and flows are separate observation inputs. The historical timeline and subsequent control diagrams retain their original roles.

Satellite imagery © Maxar © Mapbox © OpenStreetMap. The source JPEG from the project archive is unchanged. The map and bridge labels are placed in TikZ in `figure.tex`. The visible area covers source pixels 0–1512 horizontally and 205–970 vertically. The two bridge markers were projected from the bridge deck centerlines, using the image bounds recorded in `scene.json`. The acquisition date is unknown.

## Reading the geometry

The figure illustrates the construction in Paper B, Section 5.1.2. It shows a three-dimensional slice of the five-dimensional Fuzimiao state. The southbound share is fixed at 55% and the secondary inflow multiplier at 1.05.

| Axis | Variable | Illustrative domain |
| --- | --- | --- |
| \(x_1\) | Blind-zone count | 16–128 people |
| \(x_2\) | Remaining dwell time | 60–260 s |
| \(x_3\) | Bridge inflow in both directions | 24–200 people/min |

The ranges come from the Fuzimiao Track A protocol. The ellipsoid and observations are synthetic. The shape illustrates a Mahalanobis acceptance region under a linear observation model. Its geometry is independent of the experimental estimates.

The static view uses six face centers and 18 Latin hypercube samples. Normalize each axis to \([-1,1]\) to obtain \(z\). With the illustrative matrix \(A\) in `points.json`, compute \(d=\lVert A^{-1}z\rVert_2\) and \(z'=z/\max(1,d)\). Five samples remain in place and 19 move onto the boundary. The 24 distinct blue points correspond to the 24 columns of the schematic control matrix.

## Suggested panel caption

Boundary sampling and Latin hypercube sampling generate candidate scenarios. The blue ellipsoid represents the region that passes the Mahalanobis test on observed counts and flows. Candidates outside this region are projected onto its boundary. After duplicates are removed, each remaining point defines one column of the control matrix.

## Active simulation selection

The schematic matrix illustrates one search step. The 36 gray cells mark completed simulations. Blue encodes the query score for the 108 remaining combinations. The highest score in this example is at \((12,u_3)\). The dashed orange line links this candidate to the existing baseline \((12,u_0)\). Reusing the baseline requires only one additional run, so \(q_c=1\). The coordinates follow the convention \(c=(i,u)\) in Section 4 of Paper B.

## Physics-guided surrogate modeling

### Suggested caption

Control \(u_1\) relieves the original bottleneck while a queue forms at the entrance to Wenyuan Bridge. The signed features summarize the change in load relative to the status quo. Microsimulation samples correct the macroscopic prior. When the residual constraints are incompatible with the joint RKHS norm bound, the model fits controls separately and expands the radius only for controls whose residuals remain incompatible.

### Reading the schematic

- **Load redistribution** follows Eq. (4.3). North is up. Under \(u_1\), Wende Bridge carries southbound traffic and Wenyuan Bridge carries northbound traffic. Both drawings include 24 pedestrians. The eight people waiting at the south entrance to Wenyuan Bridge are included in the controlled total. The bars represent relief at the original bottleneck, the largest increase at another monitored location and the change in the worst network deviation. Positive values extend right from zero. These 24 pedestrian markers are independent of the 24 scenario columns.
- **Residual learning** illustrates Eqs. (4.1) and (4.7) for one component along a slice of the state space. Zero is the threshold. The dashed line gives the prior \(p_{\nu,c}=\psi_\nu(m^{\mathrm{mac}}_{\nu,c})\). The vertical segments show observed residuals. The corrected curve adds the estimated residual \(\widehat f_\nu(c)=\boldsymbol{\mu}^{\mathsf T}\mathbf w_c\) to the prior. The shaded bounds show \(\widehat m_{\nu,c}\pm b_{\nu,c}\). The hard and soft components use their respective transforms.
- **Hierarchical RKHS relaxation** illustrates Eqs. (4.4)–(4.6). The inner product of the load features contributes to the shared kernel. The block matrix depicts independent fits after splitting by control. In the two-dimensional section, the blue disk has radius \(R_0\). The gray strip represents an observed residual constraint. Its teal intersection with the expanded disk of radius \(R_u\) shows restored compatibility. The facility thresholds stay fixed.

The pedestrian dots, bars, prediction curves and kernel diagrams illustrate the method. Their sizes and colors do not encode measured results.

## Active query score

The four panels illustrate Eqs. (4.13)–(4.16) of Paper B. All plotted values and the widths of the budget segments are schematic.

- **Boundary weighting** shows one sensitivity function for a half-width above its numerical floor. The actual weight \(\omega_c=(\omega_0+(1-\omega_0)P_c^{\rm s})A_c+\omega_1\) combines the five boundary sensitivities in \(A_c\) with the feasibility factor \(P_c^{\rm s}\).
- **Variance reduction** shows one component for control \(u_3\). The example uses the 22 remaining scenarios after omitting the completed simulations in columns 20 and 23. The arrow marks \(c=(12,u_3)\). Darker orange means higher variance on the same scale before and after the hypothetical query. The second row shows the predicted update. For the illustration, the initial variances are scaled to [0, 1], correlations decay as \(\exp[-((j-12)/3.35)^2/2]\) with display position \(j\), and the noise variance is 0.04. The actual method uses the conditional covariance in Eq. (4.15).
- **Query efficiency** compares the cost of reusing a baseline with the cost of running both simulations. Gray indicates a reusable result and burnt orange indicates a new run. The figure abbreviates the weighted gain as \(G(c)\).

\[
\mathcal S(c)=\frac{G(c)}{q_c},\quad
G(c)=\sum_{\nu\in\{H,S,\Delta\}}\sum_{c'\in\mathcal C_u}\omega_{c'}\Delta V^\nu(c'\mid c),\quad
\Delta V^\nu(c'\mid c)=\frac{(V^\nu_{cc'})^2}{\max\{V^\nu_{cc}+\varepsilon_{\nu,c}^2,\epsilon_V\}} .
\]

- **Budget allocation** protects independent verification runs before each query. With a candidate rule, \(b_{\rm res}=4r\) covers two scenarios, each with baseline and intervention runs over \(r\) independent replicates. Without a candidate, \(b_{\rm res}=4\). Free capacity is \(B-b_{\rm used}-q_c-b_{\rm res}\). A query is affordable only when this quantity is nonnegative.

## Print styling

The map and control examples use pale green, the scenario panels use blue, the surrogate uses teal and the query panels use burnt orange. The blue score matrix and orange variance strips have separate scales. An orange outline in the score matrix marks the selected pair.

The shared styling in `styles.tex` sets the main corner radius to 1.08 mm, the step radius to 0.65 mm and the thumbnail radius to 0.54 mm at publication size. The header bands and image clips use native TikZ. Compile the supplied TeX entry points to retain these details.

## Editing and compilation

Run these commands from this directory with XeLaTeX, TikZ, newtxmath and Arial installed.

```sh
xelatex -no-shell-escape -halt-on-error roadmap.tex
xelatex -no-shell-escape -halt-on-error panel.tex
xelatex -no-shell-escape -halt-on-error selection.tex
xelatex -no-shell-escape -halt-on-error surrogate.tex
xelatex -no-shell-escape -halt-on-error score.tex
```

Edit `scenario-panel.tex` for scenario generation and `selection-panel.tex` for active simulation selection. Edit `surrogate-panel.tex` for the three surrogate diagrams and `score-panel.tex` for active query scoring. Each source is shared by the full roadmap and the corresponding enlarged panel. The remaining roadmap is in `figure.tex` and the shared styling is in `styles.tex`. The print PDF is 181 × 113.25 mm. The files ending in `-600dpi.png` are print exports.

The input coordinates, projections and normalized distances are in `points.json`. The HTML embeds the data to permit offline use. The image-to-tikz scene snapshot is in `scene.json`. When changing coordinates, keep the TikZ points, HTML data and scene snapshot synchronized.

The six Blender images in `assets/` come from the project's Fuzimiao Blender scene. Four appear in this version. The two original bridge approach views remain available for reuse. The pedestrians are staged for illustration. Map geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) (ODbL).
