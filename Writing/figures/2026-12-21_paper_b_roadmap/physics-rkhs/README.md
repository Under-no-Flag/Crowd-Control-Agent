# Paper B · Active paired simulation for pedestrian crowd control

[Print PDF](roadmap.pdf) · [Editable source](roadmap.tex) · [Screen preview](preview.png)

Run `xelatex -no-shell-escape -halt-on-error roadmap.tex` in this directory. Use XeLaTeX with TikZ, Arial and newtxmath. For machines without Arial, replace the font name in `styles.tex` and check the text widths after compilation. The print version uses a 181 × 113.25 mm page. The file `preview.tex` is the separate image-to-tikz audit entry point, which also loads xeCJK.

## Editing

- Edit the named components in `figure.tex`. The six bridge panels are `control-0` through `control-5`. The plot coordinates, heatmap cells, labels, equations and arrow paths are native TikZ or LaTeX. Edit the common type, line weights, sizes and gaps in `styles.tex`.
- The three small views under MassMotion and the other scene images are separate PNGs in `assets/`. The six control panels share `twin-empty.png`. Each bridge arrow runs between the projected abutments. Keep the crop and aspect ratio when replacing that image, or project the endpoints again.
- To rebuild with the image-to-tikz skill, edit `scene.json` and run its `workflow.py build` command in a copy of the task directory. This regenerates figure.tex, styles.tex and preview.tex, overwriting direct edits. Compile roadmap.tex again to update the print PDF.
- Use the PDF directly in a manuscript with `\includegraphics[width=\textwidth]{roadmap.pdf}`.

## Suggested caption

Local pedestrian observations constrain the set of compatible scenarios. The method combines macroscopic predictions with a hierarchical residual model and selects paired microsimulations under a shared search and verification budget. The scatterplots, matrices, curves and pedestrian views illustrate the procedure. Map geometry © OpenStreetMap contributors (ODbL).

## Reading the figure

Wende Bridge is on the left and Wenyuan Bridge is on the right. N and S denote northbound and southbound travel. Both denotes two-way travel. The sixth control combines southbound bridge traffic with metered access at the western approach. The black budget arrow crosses the blue update path without a junction.

The views use the Fuzimiao walkable v3 Blender scene. Pedestrian positions are staged for illustration. The three lower views show the Wende entrance, Wende deck and Wenyuan entrance. They are distinct viewpoints of the static model. The plotted points and colors approximate the supplied schematic and are independent of experimental measurements.

## Alt text

The first two columns show local observations, six bridge controls, compatible scenarios and the decision timeline. The right two columns show how a physical prior and residual constraints interact with query scoring, remaining budget and paired simulations. Simulation results feed back into the residual model.
