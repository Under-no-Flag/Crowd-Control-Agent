"""Reproducibly compile Chapter 5 mechanism figures and Appendix Fig. A2-1:
  - fig5_12_load_transfer_features.{png,pdf}
  - fig5_13_rkhs_six_step_evolution.{png,pdf}
  - fig5_14_online_rule_evolution.{png,pdf}
  - figA2_1_rkhs_local_recovery.{png,pdf}

Enforces the Nature / Nature Communications print specification:
  - pure #000000 ink (#555555 only for subtle secondary annotations/ticks)
  - zero bold banners or colored prose text (bold reserved strictly for panel letters a-f)
  - zero purple accents and zero internal method codes (e.g., A5o)
  - 600 DPI PNG + vector PDF outputs.
"""

from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import tempfile

import pymupdf

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
METRICS_V5 = ROOT / "Writing/figures/2026-12-20_ch5_sec55/sec55_v5_standardized_metrics.json"
TIKZ_SRC = ROOT / "doc/record/assets/2026-12-21_论文B主方法三维图_TikZ/figures"
EVOL_SRC = ROOT / "doc/record/assets/2026-12-21_分层RKHS六步几何演化/figures/data"
PDFLATEX = "/Library/TeX/texbin/pdflatex"
XELATEX = "/Library/TeX/texbin/xelatex"

COMMON_NATURE_TEX = r"""\usepackage{fix-cm}
% Shared Nature-compliant styles. Coordinates in mm from upper-left page corner.
\usepackage[paperwidth=183mm,paperheight=\pageht mm,margin=0pt]{geometry}
\usepackage[T1]{fontenc}
\usepackage[scaled=0.95]{helvet}
\renewcommand{\familydefault}{\sfdefault}
\usepackage{amsmath,sansmath,tikz}
\usetikzlibrary{arrows.meta,shapes.geometric,plotmarks,calc}
\pagestyle{empty}
\definecolor{ink}{HTML}{000000}
\definecolor{blueA}{HTML}{2C5E8A}
\definecolor{blueFill}{HTML}{6C94BC}
\definecolor{ruleFill}{HTML}{EAF0F6}
\definecolor{tealA}{HTML}{4D7C6F}
\definecolor{sageFill}{HTML}{96B5A3}
\definecolor{amber}{HTML}{C4882E}
\definecolor{sandFill}{HTML}{F4ECE0}
\definecolor{rust}{HTML}{B84A3E}
\definecolor{roseFill}{HTML}{D88D84}
\definecolor{grayA}{HTML}{4E555B}
\definecolor{pale}{HTML}{D5DCE1}
\definecolor{pane}{HTML}{F7F9FA}
\definecolor{arm1}{HTML}{2C5E8A}
\definecolor{arm2}{HTML}{4D7C6F}
\definecolor{arm3}{HTML}{CC7043}
\definecolor{arm4}{HTML}{C4882E}
\definecolor{arm5}{HTML}{6B8CAE}
\newcommand\fs[1]{\fontsize{#1}{\fpeval{1.2*#1}}\selectfont}
\tikzset{
  axisline/.style={draw=ink,line width=.50pt},
  gridline/.style={draw=pale,line width=.32pt},
  lab/.style={font=\fs{6.8},text=ink},
  tick/.style={font=\fs{6.3},text=ink},
  note/.style={font=\fs{6.2},text=ink},
  subhead/.style={font=\fs{6.8},text=ink},
  body/.style={font=\fs{6.7},text=ink},
  point/.style={circle,inner sep=0pt,minimum size=1.35mm},
  query/.style={star,star points=5,star point ratio=2.25,minimum size=3.4mm,inner sep=0pt,fill=amber,draw=ink,line width=.32pt},
  space/.style={x={(21mm,-4.4mm)},y={(11mm,7.8mm)},z={(0mm,17mm)}},
  smallspace/.style={x={(15.7mm,-3.1mm)},y={(7.3mm,5.4mm)},z={(0mm,10.5mm)}}
}
\newcommand\panel[4]{%
  \node[anchor=base west,font=\fs{8.5}\bfseries,text=ink] at (#1,#2){#3};
  \node[anchor=base west,font=\fs{7.0},text=ink] at ({#1+4.2},#2){#4};}
\newenvironment{plate}{\sansmath\noindent\begin{tikzpicture}[remember picture,overlay,shift={(current page.north west)},x=1mm,y=-1mm,
  every node/.style={inner sep=0pt,outer sep=0pt,text=ink,font=\fs{6.8}},line join=round,line cap=round]}{\end{tikzpicture}}
% Normalized orthographic axes span [-1,1]^3.
\newcommand{\boxaxes}[3]{%
 \filldraw[fill=pane,gridline] (-1,-1,-1)--(1,-1,-1)--(1,1,-1)--(-1,1,-1)--cycle;
 \filldraw[fill=pane,gridline] (-1,-1,-1)--(-1,-1,1)--(-1,1,1)--(-1,1,-1)--cycle;
 \filldraw[fill=pane,gridline] (-1,1,-1)--(-1,1,1)--(1,1,1)--(1,1,-1)--cycle;
 \foreach \v/\lbl in {#1}{
  \draw[gridline] (\v,-1,-1)--(\v,1,-1)--(\v,1,1);
  \node[tick,anchor=north,yshift=-1.1mm,xshift=-.65mm] at (\v,-1,-1){\(\lbl\)};}
 \foreach \v/\lbl in {#2}{
  \draw[gridline] (1,\v,-1)--(-1,\v,-1)--(-1,\v,1);
  \node[tick,anchor=north west,xshift=1.1mm,yshift=-1.45mm] at (1,\v,-1){\(\lbl\)};}
 \foreach \v/\lbl in {#3}{
  \draw[gridline] (-1,-1,\v)--(-1,1,\v)--(1,1,\v);
  \node[tick,anchor=west,xshift=1.2mm] at (1,1,\v){\(\lbl\)};}
 \draw[axisline] (-1,-1,-1)--(1,-1,-1)--(1,1,-1)--(1,1,1);}
\newcommand{\names}[3]{%
 \node[rotate=-11.8,yshift=-6.7mm] at (0,-1,-1){#1};
 \node[rotate=35.3,yshift=-7.5mm] at (1,0,-1){#2};
 \node[rotate=90,yshift=-10.4mm] at (1,1,0){#3};}
\newcommand\cloud[4]{\path[color=#1,opacity=#2] plot[only marks,mark=*,mark size=#3] coordinates {#4};}
\newcommand\losscloud[1]{\path[color=rust,opacity=.84] plot[only marks,mark=triangle*,mark size=1.46pt] coordinates {#1};}
"""


def _norm_stock(x: float) -> float:
    return 2.0 * (x - 43.0) / (134.0 - 43.0) - 1.0


def _norm_inflow(y: float) -> float:
    return 2.0 * (y - 91.0) / (135.0 - 91.0) - 1.0


def _write_scores_tex(v14: dict, step_n: int, out_path: Path) -> None:
    step = next(s for s in v14["steps"] if s["n"] == step_n)
    next_w = step["next_selected"][0]
    norm_scores = step["scenario_scores_normalized"]
    lines = []
    order = [sc for sc in v14["scenarios"] if sc["world"] != next_w] + [
        sc for sc in v14["scenarios"] if sc["world"] == next_w
    ]
    for sc in order:
        w = sc["world"]
        xn = _norm_stock(sc["square_blind_stock_people"])
        yn = _norm_inflow(sc["crossing_people_min"])
        val = norm_scores[w]
        is_sel = 1 if w == next_w else 0
        lines.append(f"\\score{{{xn:.7f}}}{{{yn:.7f}}}{{{val:.7f}}}{{{is_sel}}} % w{w}")
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _tested_worlds(v14: dict, step_n: int, action: str) -> set[int]:
    return {
        int(s["query"][0])
        for s in v14["steps"]
        if s["n"] <= step_n and s["query"][1] == action
    }


def _write_rule_tex(
    v14: dict,
    step_n: int,
    out_path: Path,
    *,
    is_checkpoint: bool = False,
) -> None:
    lines = []
    if not is_checkpoint:
        step = next(s for s in v14["steps"] if s["n"] == step_n)
        lr = step["leading_rule"]
        action = lr["action"]
        cov = set(lr["covered_worlds"])
        wit = set(lr["witnesses"])
        tested = _tested_worlds(v14, step_n, action)
        b = lr["box_bounds"]
        if "square_blind_stock_people" in b and "crossing_people_min" in b:
            x0, x1 = b["square_blind_stock_people"]
            y0, y1 = b["crossing_people_min"]
            lines.append(f"\\activation{{{x0:.6f}}}{{{y0:.6f}}}{{{x1:.6f}}}{{{y1:.6f}}}")
        elif "crossing_people_min" in b:
            y0, y1 = b["crossing_people_min"]
            lines.append(f"\\band{{{y0:.6f}}}{{{y1:.6f}}}")
        else:
            x0, x1 = b["square_blind_stock_people"]
            lines.append(f"\\activation{{{x0:.6f}}}{{91.000000}}{{{x1:.6f}}}{{135.000000}}")
    else:
        att1, att2 = v14["checkpoint"]["attempts"]
        b1 = att1["box_bounds"]
        b2 = att2["box_bounds"]
        action = att2["action"]
        lines.append(
            f"\\activation{{{b2['square_blind_stock_people'][0]:.6f}}}"
            f"{{{b2['crossing_people_min'][0]:.6f}}}"
            f"{{{b2['square_blind_stock_people'][1]:.6f}}}"
            f"{{{b2['crossing_people_min'][1]:.6f}}}"
        )
        lines.append(
            f"\\draw[grayA,dashed,line width=.75pt] "
            f"({b1['square_blind_stock_people'][0]:.6f},{b1['crossing_people_min'][0]:.6f}) "
            f"rectangle ({b1['square_blind_stock_people'][1]:.6f},{b1['crossing_people_min'][1]:.6f});"
        )
        cov = set(att2["covered_worlds"])
        wit = set(att1["witnesses"]) | set(att2["witnesses"])
        tested = _tested_worlds(v14, 24, action)

    for sc in v14["scenarios"]:
        w = sc["world"]
        x = sc["square_blind_stock_people"]
        y = sc["crossing_people_min"]
        in_box = 1 if w in cov else 0
        is_paid = 1 if w in tested else 0
        is_wit = 1 if w in wit else 0
        lines.append(f"\\reading{{{x:.6f}}}{{{y:.6f}}}{{{in_box}}}{{{is_paid}}}{{{is_wit}}} % w{w}")

    if is_checkpoint:
        ht = v14["held_truth"]
        hx = ht["square_blind_stock_people"]
        hy = ht["crossing_people_min"]
        lines.append(
            f"\\node[star,star points=5,star point ratio=2.2,fill=amber,draw=ink,"
            f"line width=.35pt,minimum size=2.6mm,inner sep=0pt] at ({hx:.6f},{hy:.6f}) {{}};"
        )
        lines.append(
            f"\\node[tick,anchor=east,text=ink] at ({hx - 3.0:.4f},{hy:.4f}) {{Held-out}};"
        )

    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_coverage_tex(v14: dict, out_path: Path) -> None:
    color_map = {"u4": "blueA", "u1": "amber", "u2": "tealA"}
    lines = []
    for s in v14["steps"]:
        if s["n"] == 1:
            continue
        if s["score_source"] != "online" and s["n"] != 24:
            continue
        lr = s["leading_rule"]
        if lr is None:
            lines.append(f"\\cover{{grayA}}{{{s['n']}}}{{0}}")
        else:
            col = color_map.get(lr["action"], "tealA")
            lines.append(f"\\cover{{{col}}}{{{s['n']}}}{{{lr['support']}}}")
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _build_fig5_12(work: Path) -> None:
    data_dir = work / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    for name in ("fzm-phi.tex", "itw-phi.tex", "fzm-matrix.tex", "itw-matrix.tex"):
        shutil.copy2(TIKZ_SRC / "data" / name, data_dir / name)

    tex = r"""\documentclass{article}
\def\pageht{154}
\input{common.tex}
\definecolor{neg}{HTML}{D88D84}
\definecolor{mid}{HTML}{FAFBFC}
\definecolor{pos}{HTML}{6C94BC}
\newcommand{\matrixcolor}[1]{%
  \pgfmathsetmacro{\pct}{100*abs(#1)}
  \ifdim #1pt<0pt \colorlet{cellcolor}{neg!\pct!mid}\else\colorlet{cellcolor}{pos!\pct!mid}\fi}
\newcommand{\entry}[3]{\matrixcolor{#3}
 \filldraw[fill=cellcolor,draw=white,line width=.40pt] (#1,#2) rectangle ++(1,1);
 \node[tick,text=ink] at (#1+.5,#2+.5){\(#3\)};}
\newcommand{\armname}[2]{%
 \node[anchor=east,xshift=-1.5mm,text=ink] at (0,#1+.5){\(u_{\mathrm{#2}}\)};
 \node[anchor=north,yshift=-1.5mm,text=ink] at (#1+.5,5){\(u_{\mathrm{#2}}\)};}
\begin{document}
\begin{plate}
\panel{3}{6}{a}{Fuzimiao (n = 768)}
\panel{94}{6}{b}{Itaewon (n = 704)}
\foreach \sc/\xx/\arms in {fzm/42/{1,2,3,4,5},itw/133/{1a,1b,2,3,4}}{
 \foreach \u [count=\k] in \arms{
   \fill[arm\k] ({\xx+(\k-3)*12-3},11.1) rectangle ++(1.9,1.9);
   \node[anchor=west,text=ink] at ({\xx+(\k-3)*12},12){\(u_{\mathrm{\u}}\)};}
 \begin{scope}[shift={(\xx,45.8)},space]
  \boxaxes{-0.8333/-0.5,0/0,0.8333/0.5}{-0.8333/-0.5,0/0,0.8333/0.5}{-0.8333/-0.5,0/0,0.8333/0.5}
  \names{Relief \(\phi_1\)}{Spillover \(\phi_2\)}{Net change \(\phi_3\)}
  \input{data/\sc-phi.tex}
 \end{scope}}
\panel{3}{85}{c}{Inner product (Fuzimiao)}
\panel{94}{85}{d}{Inner product (Itaewon)}
\foreach \sc/\xx in {fzm/23,itw/114}{
 \begin{scope}[shift={(\xx,90)},x=9.25mm,y=-9.25mm]
   \input{data/\sc-matrix.tex}
 \end{scope}}
\shade[left color=neg,right color=mid] (42,144) rectangle (91.5,146.7);
\shade[left color=mid,right color=pos] (91.5,144) rectangle (141,146.7);
\draw[axisline] (42,144) rectangle (141,146.7);
\foreach \v in {-1,-0.5,0,0.5,1}{\draw[axisline] ({91.5+49.5*\v},146.7)--++(0,.8)node[tick,below=1mm,text=ink]{\(\v\)};}
\end{plate}
\end{document}
"""
    (work / "fig5_12.tex").write_text(tex, encoding="utf-8")


def _build_fig5_13(work: Path) -> None:
    data_dir = work / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    for name in (
        "a-body.tex",
        "b-body.tex",
        "c-body.tex",
        "e-body.tex",
        "f-body.tex",
        "a-foot.tex",
        "b-foot.tex",
        "c-foot.tex",
        "e-foot.tex",
        "f-foot.tex",
        "a-outline.tex",
        "c-outline.tex",
        "reference-foot.tex",
    ):
        shutil.copy2(EVOL_SRC / name, data_dir / name)

    tex = r"""\documentclass{article}
\usepackage[paperwidth=183mm,paperheight=168mm,margin=0mm]{geometry}
\usepackage{fix-cm,amsmath,amssymb,tikz,fontspec}
\usetikzlibrary{arrows.meta,calc}
\IfFontExistsTF{Arial}{\setmainfont{Arial}}{\setmainfont{Helvetica Neue}}
\pagestyle{empty}
\definecolor{ink}{HTML}{000000}
\definecolor{gray}{HTML}{4E555B}
\definecolor{grayFill}{HTML}{B0B8BF}
\definecolor{pale}{HTML}{D5DCE1}
\definecolor{ocean}{HTML}{4C78A4}
\definecolor{oceanFill}{HTML}{6C94BC}
\definecolor{sea}{HTML}{4D7C6F}
\definecolor{sageFill}{HTML}{96B5A3}
\definecolor{rust}{HTML}{B84A3E}
\definecolor{roseFill}{HTML}{D88D84}
\definecolor{cyanFace}{HTML}{7DA89A}
\definecolor{goldFace}{HTML}{DFBA72}
\newcommand\size[1]{\fontsize{#1}{\fpeval{1.20*#1}}\selectfont}
\tikzset{
  lab/.style={font=\size{6.6},text=ink},
  tinylabel/.style={font=\size{6.1},text=ink},
  axislabel/.style={font=\size{6.2},text=ink},
  ghost/.style={draw=gray!75,dash pattern=on 1.5pt off 1.35pt,line width=.42pt},
  axes/.style={draw=ink,line width=.48pt},
  grid/.style={draw=pale,line width=.35pt},
  upper/.style={x={(14mm,-3mm)},y={(7mm,5.3mm)},z={(0mm,12mm)}},
  lower/.style={x={(17mm,-3.5mm)},y={(9mm,6.5mm)},z={(0mm,11mm)}}
}
\newcommand{\facet}[3]{\filldraw[fill=#1!#2!white,draw=#1!#2!white,line width=.21pt] #3--cycle;}
\newcommand{\cutface}[2]{\filldraw[fill=#1!85,draw=#1!70!ink,line width=.52pt] #2--cycle;}
\newcommand{\footprint}[1]{\path[foot] #1--cycle;}
\newcommand{\panel}[4]{%
  \node[anchor=base west,font=\size{8.5}\bfseries,text=ink] at (#1,#2){#3};
  \node[anchor=base west,font=\size{7.0},text=ink] at ({#1+4.2},#2){#4};}
\newcommand{\floorgrid}{%
  \fill[pale!28] (-1,-1,-1)--(1,-1,-1)--(1,1,-1)--(-1,1,-1)--cycle;
  \foreach \i in {-1,-.5,0,.5,1}{
    \draw[grid] (\i,-1,-1)--(\i,1,-1);
    \draw[grid] (-1,\i,-1)--(1,\i,-1);}
  \draw[axes,-{Latex[length=1.25mm]}] (-1,-1,-1)--(1.05,-1,-1)node[anchor=west,xshift=.5mm,tinylabel]{\(x\)};
  \draw[axes,-{Latex[length=1.25mm]}] (1,-1,-1)--(1,1.05,-1)node[anchor=west,xshift=.4mm,tinylabel]{\(y\)};
  \draw[axes,-{Latex[length=1.25mm]}] (-1,-1,-1)--(-1,-1,1.03)node[above=.7mm,tinylabel]{\(z\)};}
\newcommand{\planaxes}{%
  \filldraw[fill=pale!22,draw=pale,line width=.35pt] (-1,-1) rectangle (1,1);
  \draw[grid] (-1,0)--(1,0) (0,-1)--(0,1);
  \node[tinylabel,right=.6mm] at (1,0){\(x\)};
  \node[tinylabel,above=.4mm] at (0,1){\(y\)};}
\newcommand{\volume}[3]{%
  \node[tinylabel,anchor=west] at ({#1-16},81.5){Volume};
  \fill[pale!70] ({#1-4},80.7) rectangle ++(10,1.6);
  \fill[oceanFill] ({#1-4},80.7) rectangle ++({10*#2},1.6);
  \node[anchor=west,lab] at ({#1+7.3},81.5){#3};}
\begin{document}
\noindent\begin{tikzpicture}[remember picture,overlay,shift={(current page.north west)},x=1mm,y=-1mm,
  every node/.style={inner sep=0pt,outer sep=0pt,text=ink,font=\size{6.6}},line join=round,line cap=round]
\panel{3}{6.5}{a}{Initial ball}
\panel{48}{6.5}{b}{After query 3}
\panel{93}{6.5}{c}{After query 6}
\panel{138}{6.5}{d}{After query 7}
\foreach \xpos/\part in {24/a,69/b,114/c,159/d}{
  \begin{scope}[shift={(\xpos,33.5)},yscale=.89,upper]
   \floorgrid
   \ifnum\strcmp{\part}{d}=0
     \input{data/c-outline.tex}
     \node[anchor=center,text=ink,font=\size{13}] at (0,0,0){\(\varnothing\)};
     \filldraw[fill=rust!18,draw=rust,line width=.5pt]
       (-.83,-.75,1.86)--(.83,-.75,1.86)--(.83,.75,1.86)--(-.83,.75,1.86)--cycle;
     \node[lab] at (0,0,1.86){\(z\ge 0.689\)};
     \draw[draw=rust,line width=.6pt,densely dashed] (0,0,1.76)--(0,0,1.0);
     \node[rotate=65,fill=white,text=ink,inner sep=.3mm] at (0,0,1.35){\(\parallel\)};
   \else
     \input{data/\part-body.tex}
     \ifnum\strcmp{\part}{a}=0\else\input{data/a-outline.tex}\fi
   \fi
  \end{scope}}
\node[lab] at (24,12.8){\(R_0=0.1592\)};
\node[lab] at (69,12.8){\(\lvert y\rvert\le 0.107\)};
\node[lab] at (114,12.8){\(\lvert x\rvert\le 0.080\)};
\foreach \x in {46.5,91.5,136.5}{
  \draw[gray!75,line width=.65pt,-{Stealth[length=1.8mm]}] ({\x-3.1},15.2)--({\x+3.1},15.2);}
\foreach \xpos/\part in {24/a,69/b,114/c}{
  \begin{scope}[shift={(\xpos,66.2)},x=10.6mm,y=10.6mm]
    \planaxes
    \tikzset{foot/.style={fill=ocean!20,draw=ocean,line width=.55pt}}
    \input{data/\part-foot.tex}
    \ifnum\strcmp{\part}{a}=0\else
      \tikzset{foot/.style={ghost}}\input{data/a-foot.tex}
      \foreach \y in {-.630101,.630101}{\draw[sea,line width=.85pt] (-1,\y)--(1,\y);}
    \fi
    \ifnum\strcmp{\part}{c}=0
      \foreach \x in {-.471082,.471082}{\draw[rust,line width=.85pt] (\x,-1)--(\x,1);}
    \fi
  \end{scope}}
\volume{24}{1}{100\%}\volume{69}{.8667}{86.7\%}\volume{114}{.6159}{61.6\%}
\node[lab] at (159,57.5){No overlap (broken axis)};
\begin{scope}[shift={(147,66.5)},x=35mm,y=-1mm]
  \draw[axes] (-.18,0)--(.866,0);
  \draw[gray,line width=2.4pt] (-.158,0)--(.158,0);
  \draw[rust,line width=2.4pt] (.689,0)--(.844,0);
  \draw[ink,line width=.45pt,{Stealth[length=1mm]}-{Stealth[length=1mm]}](.158,-2.2)--(.689,-2.2)node[midway,above=.5mm,axislabel]{0.531};
  \node[tinylabel,below=1.5mm] at (.158,0){0.158};
  \node[tinylabel,below=1.5mm] at (.689,0){0.689};
\end{scope}
\node[lab] at (159,81.5){Empty set};
\panel{3}{93}{e}{Global relaxation}
\panel{94}{93}{f}{Hierarchical relaxation (PhysRes-Active)}
\node[anchor=west,lab] at (7.5,98.6){\(R:\ 0.1592\rightarrow 0.9560\)};
\node[anchor=west,lab] at (98.5,98.6){\(u_5:\ 0.7974\);\quad \(u_0\)--\(u_4:\ 0.1592\)};
\foreach \xpos/\part/\col in {31/e/rust,122/f/sea}{
  \begin{scope}[shift={(\xpos,119.5)},lower]
    \floorgrid
    \input{data/\part-body.tex}
  \end{scope}
  \begin{scope}[shift={({\xpos+42},120.5)},x=13.6mm,y=13.6mm]
    \planaxes
    \tikzset{foot/.style={fill=\col!25,draw=\col,line width=.65pt}}
    \input{data/\part-foot.tex}
    \tikzset{foot/.style={draw=ink,dash pattern=on 1.5pt off 1.2pt,line width=.62pt}}
    \input{data/reference-foot.tex}
    \foreach \v/\lbl in {-1/-0.5,0/0,1/0.5}{
      \node[tinylabel,below=.8mm] at (\v,-1){\(\lbl\)};}
  \end{scope}}
\node[lab] at (47,144.2){Widths\quad \(x:\ 0.711\qquad y:\ 0.720\qquad z:\ 0.093\)};
\node[lab] at (138,144.2){Widths\quad \(x:\ 0.308\qquad y:\ 0.313\qquad z:\ 0.103\)};
\node[anchor=west,lab] at (3,154.5){Untested pairs (\(u_1\)--\(u_4,\ n=124\))};
\node[anchor=west,tinylabel] at (3,160.2){Mean interval width};
\foreach \yy/\val/\col/\lbl in {151.6/0.303/grayFill/Before query 7,156.9/0.618/roseFill/Global,162.2/0.303/oceanFill/Hierarchical}{
  \node[anchor=east,lab] at (88,\yy){\lbl};
  \fill[\col] (91,{\yy-1.2}) rectangle ++({75*\val},2.4);
  \node[anchor=west,lab] at ({93+75*\val},\yy){\val};}
\node[font=\size{9.5},text=ink] at (165,155.5){\(-50.9\%\)};
\node[tinylabel] at (165,161.2){vs.\ global};
\end{tikzpicture}
\end{document}
"""
    (work / "fig5_13.tex").write_text(tex, encoding="utf-8")


def _build_fig5_14(v14: dict, work: Path) -> None:
    data_dir = work / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    for n in (8, 14, 16):
        _write_scores_tex(v14, n, data_dir / f"scores{n}.tex")
    _write_rule_tex(v14, 8, data_dir / "rule8.tex")
    _write_rule_tex(v14, 14, data_dir / "rule14.tex")
    _write_rule_tex(v14, 24, data_dir / "rule24.tex", is_checkpoint=True)
    _write_coverage_tex(v14, data_dir / "coverage.tex")

    tex = r"""\documentclass{article}
\def\pageht{164}
\input{common.tex}
\usetikzlibrary{shapes.geometric}
\tikzset{
  idle/.style={point,draw=grayA,fill=white,line width=.52pt},
  rankdot/.style={point,draw=blueA,fill=blueA,line width=.0pt},
  inbox/.style={rectangle,fill=blueA,draw=none,minimum size=1.55mm},
  paid/.style={point,draw=ink,fill=none,minimum size=2.65mm,line width=.68pt},
  test/.style={diamond,minimum size=2.25mm,draw=ink,fill=amber,line width=.30pt}
}
\newcommand{\score}[4]{%
 \ifdim #3pt=0pt
    \node[idle] at (#1,#2,-1){};
 \else\ifnum #4=1
    \draw[amber,line width=1.1pt] (#1,#2,-1)--(#1,#2,1)node[query]{};
 \else
    \draw[blueA!70,line width=.6pt] (#1,#2,-1)--(#1,#2,{2*#3-1})node[rankdot]{};
 \fi\fi}
\newcommand{\activation}[4]{\filldraw[fill=ruleFill,draw=blueA,line width=.70pt] (#1,#2) rectangle (#3,#4);}
\newcommand{\band}[2]{\fill[ruleFill] (43,#1) rectangle (134,#2);
 \foreach \h in {#1,#2}{\draw[blueA,line width=.70pt] (43,\h)--(134,\h);}}
\newcommand{\reading}[5]{%
 \ifnum #3=1 \node[inbox] at (#1,#2){};\else\node[idle] at (#1,#2){};\fi
 \ifnum #4=1 \node[paid] at (#1,#2){};\fi
 \ifnum #5=1 \node[test] at (#1,#2){};\fi}
\newcommand{\cover}[3]{%
 \ifnum #3=0 \node[idle,minimum size=1.15mm] at (#2,0){};
 \else \draw[#1,line width=1.05pt](#2,0)--(#2,#3)node[point,fill=#1,minimum size=1.65mm]{};\fi}
\begin{document}
\begin{plate}
\panel{3}{6}{a}{Acquisition score}
\node[anchor=east,note] at (180,5.5){Fuzimiao v14};
\node[idle] at (42,11.6){};
\node[tick,anchor=west] at (44,11.6){No candidate};
\node[rankdot] at (68,11.6){};
\node[tick,anchor=west] at (70,11.6){Best score (scaled)};
\node[query] at (104,11.6){};
\node[tick,anchor=west] at (107,11.6){Next query};
\foreach \n/\xpos/\pairs/\w/\u/\gain in {8/30/149/3/1/10.74,14/90/40/2/1/2.43,16/150/40/5/1/0.90}{
 \node[subhead] at (\xpos,18.2){\n\ sims,\ \pairs\ pairs};
 \begin{scope}[shift={(\xpos,41.3)},smallspace]
  \boxaxes{-.84615/50,.03297/90,.91209/130}{-.81818/95,-.13636/110,.77273/130}{-1/0,0/0.5,1/1}
  \node[rotate=-11,yshift=-6mm,text=ink] at (0,-1,-1){Stock};
  \node[rotate=36.5,yshift=-7.2mm,text=ink] at (1,0,-1){Inflow};
  \input{data/scores\n.tex}
 \end{scope}
 \node[subhead,text=ink] at (\xpos,66.5){Next \(w_{\w},u_{\u}\) (score \gain)};}
\panel{3}{73.5}{b}{Leading rule evolution}
\node[idle] at (14,79.5){};
\node[tick,anchor=west] at (16,79.5){Outside};
\node[inbox] at (34,79.5){};
\node[tick,anchor=west] at (36,79.5){Covered};
\node[paid] at (55,79.5){};
\node[tick,anchor=west] at (57.5,79.5){Tested};
\node[test] at (75,79.5){};
\node[tick,anchor=west] at (77.5,79.5){Witness};
\draw[grayA,dashed,line width=.72pt] (98,79.5)--(104,79.5);
\node[tick,anchor=west] at (105.5,79.5){Pre-assim.\ (12/32)};
\node[star,star points=5,star point ratio=2.2,fill=amber,draw=ink,line width=.35pt,minimum size=2.3mm,inner sep=0pt] at (141,79.5){};
\node[tick,anchor=west] at (143.5,79.5){Held-out};
\foreach \n/\xx/\hdr in {8/13/{\(u_{4}\), \(C_{2}\), 9/32 (8 sims)},14/72/{\(u_{4}\), \(C_{2}\), 17/32 (14 sims)},24/131/{\(u_{2}\), \(C_{1}\), 12$\rightarrow$19/32 (ckpt.\ 24)}}{
 \node[subhead,text=ink] at ({\xx+23.66},86.5){\hdr};
 \begin{scope}[shift={({\xx-22.36},172.42)},x=.52mm,y=.62mm]
  \draw[axisline] (43,135)--(43,91)--(134,91);
  \foreach \k in {50,70,90,110,130}{\draw[axisline] (\k,91)--++(0,-.85mm)node[tick,below=.65mm]{\k};}
  \foreach \k in {95,105,115,125,135}{\draw[axisline] (43,\k)--++(-.85mm,0)node[tick,left=.7mm]{\k};}
  \input{data/rule\n.tex}
 \end{scope}
 \node[text=ink] at ({\xx+23.66},124){Blind-area stock (people)};}
\node[rotate=90,text=ink] at (3,102.4){Inflow (people/min)};
\panel{3}{132}{c}{Coverage \& checkpoint-24 assimilation}
\begin{scope}[shift={(9,151)},x=3.85mm,y=.55mm]
 \draw[axisline] (1,27)--(1,-2)--(26,-2);
 \draw[grayA,dashed,line width=.65pt] (24,-2)--(24,25);
 \foreach \k in {2,8,14,16,21,24}{\draw[axisline] (\k,-2)--++(0,-.9mm)node[tick,below=.6mm]{\k};}
 \foreach \h in {0,10,20}{\draw[axisline] (1,\h)--++(-.9mm,0)node[tick,left=.7mm]{\h};}
 \input{data/coverage.tex}
 \node[subhead,text=ink] at (10.5,24.5){\(u_{4}\)};
 \node[subhead,text=ink] at (15.0,24.5){\(u_{1}\)};
 \node[subhead,text=ink] at (19.5,24.5){\(u_{2}\)};
\end{scope}
\node[rotate=90,text=ink] at (3,144.5){Scenarios};
\node[text=ink] at (58.0,160.5){Search simulations used};
\node[anchor=west,subhead,text=ink] at (113,138.5){Checkpoint 24};
\node[anchor=west,body,text=ink] at (113,144.8){Pass \(w_{19},w_{29}\) $\rightarrow$ 12 to 19/32 (\(C_1\))};
\node[anchor=west,note] at (113,151.1){Held-out \((116.0,\,131.9)\) outside $\rightarrow$ \(u_0\)};
\end{plate}
\end{document}
"""
    (work / "fig5_14.tex").write_text(tex, encoding="utf-8")


def _build_figA2_1(v09: dict, work: Path) -> None:
    data_dir = work / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    for name in ("joint.tex", "local.tex", "ranges.tex"):
        shutil.copy2(TIKZ_SRC / "data" / name, data_dir / name)

    pts = []
    for s in v09["steps"]:
        if s["n"] >= 2:
            pts.append(f"({float(s['n']):.6f},{float(s['hard_radii']['u5']):.6f})")
    r0 = float(v09["radius"])
    radii_tex = (
        "\\draw[tealA,line width=1.4pt] " + " -| ".join(pts) + ";\n"
        f"\\draw[blueA,dashed,line width=.9pt] (2,{r0:.8f})--(24,{r0:.8f});\n"
    )
    (data_dir / "radii.tex").write_text(radii_tex, encoding="utf-8")

    tex = r"""\documentclass{article}
\def\pageht{154}
\input{common.tex}
\definecolor{hullBlue}{HTML}{4C78A4}
\definecolor{hullTeal}{HTML}{4D7C6F}
\tikzset{wire/.style={draw=blueA,line width=.31pt,opacity=.46},wireB/.style={draw=blueA,line width=.39pt,opacity=.52}}
\newcommand\interval[4]{\draw[#1,line width=1.82pt] (#3,#2)--(#4,#2);
 \foreach \val in {#3,#4}{\draw[#1,line width=.65pt] (\val,#2)++(0,-.7mm)--++(0,1.4mm);}}
\begin{document}
\begin{plate}
\panel{3}{6}{a}{Joint set (query 6)}
\panel{94}{6}{b}{Local recovery (query 7)}
\node[note,anchor=west] at (7.5,11.6){Scenario 17, three actions};
\node[note,anchor=west] at (98.5,11.6){Action \(u_5\), three scenarios};
\begin{scope}[shift={(42,43.5)},space]
 \boxaxes{-.88235/-0.15,0/0,.88235/0.15}{-.88235/-0.15,0/0,.88235/0.15}{-.88235/-0.15,0/0,.88235/0.15}
 \names{\(f(17,u_2)\)}{\(f(17,u_4)\)}{\(f(17,u_5)\)}
 \input{data/joint.tex}
\end{scope}
\begin{scope}[shift={(133,43.5)},space]
 \boxaxes{-.94118/-0.8,0/0,.94118/0.8}{-.94118/-0.8,0/0,.94118/0.8}{-.94118/-0.8,0/0,.94118/0.8}
 \names{\(f(0,u_5)\)}{\(f(4,u_5)\)}{\(f(17,u_5)\)}
 \input{data/local.tex}
\end{scope}
\node[subhead,anchor=west,text=ink] at (7.5,79.5){Solid: six sample constraints};
\node[note,anchor=west] at (7.5,84.0){Mesh: initial RKHS ball};
\node[subhead,anchor=west,text=ink] at (98.5,79.5){Green cap: feasible above lower bound};
\node[note,anchor=west] at (98.5,84.0){Blue: original ball; mesh: expanded ball};
\panel{3}{93}{c}{Residual intervals (scenario 17)}
\panel{97}{93}{d}{Action radii (queries 2--24)}
\foreach \n/\c/\x in {6/blueA/15,7/tealA/42}{
 \draw[\c,line width=1.8pt] (\x,99)--++(6.6,0)node[anchor=west,xshift=1.4mm,tick,text=ink]{\n\ queries};}
\begin{scope}[shift={(25.5,133.3)},x=68.8mm,y=5.28mm]
 \fill[sandFill] (.689257,-.5) rectangle (.844077,5.6);
 \draw[rust,dashed,line width=.65pt] (.689257,-.5)--(.689257,5.6);
 \node[tick,text=ink] at (.767,6.1){New sample};
 \draw[axisline] (-.21,5.6)--(-.21,-.5)--(.9,-.5);
 \draw[axisline] (0,-.5)--(0,5.6);
 \foreach \k in {0,1,...,5}{\draw[axisline] (-.21,\k)--++(-.9mm,0)node[tick,left=.7mm]{\(u_{\k}\)};}
 \foreach \k in {-0.2,0,0.2,0.4,0.6,0.8}{\draw[axisline] (\k,-.5)--++(0,-.9mm)node[tick,below=.7mm]{\(\k\)};}
 \input{data/ranges.tex}
 \draw[ink,{Stealth[length=1.4mm]}-{Stealth[length=1.4mm]},line width=.55pt] (.158045,5)--(.689257,5)node[midway,below=1.7mm,tick,text=ink]{Gap 0.531};
\end{scope}
\node[text=ink] at (49.2,144.5){Admissible residual};
\begin{scope}[shift={(104.6,136)},x=3.09mm,y=33.8mm]
 \draw[axisline] (2,.95)--(2,0)--(24.4,0);
 \draw[grayA,dashed,line width=.65pt] (7,0)--(7,.95);
 \foreach \n in {2,7,11,15,19,24}{\draw[axisline] (\n,0)--++(0,-.9mm)node[tick,below=.7mm]{\n};}
 \foreach \r in {0,0.2,0.4,0.6,0.8}{\draw[axisline] (2,\r)--++(-.9mm,0)node[tick,left=.7mm]{\(\r\)};}
 \input{data/radii.tex}
 \fill[tealA] (7,.797389) circle (1.8pt);
 \node[subhead,anchor=west,text=ink] at (7.8,.678){\(u_5\): 0.7974 at query 7};
 \node[subhead,anchor=west,text=ink] at (8.5,.24){\(u_0\)--\(u_4\): 0.1592};
\end{scope}
\node[rotate=90,text=ink] at (100.5,120){RKHS radius};
\node[text=ink] at (144,144.5){Search simulations used};
\node[note,anchor=west] at (3,150.5){Fuzimiao v09 (transformed hard-constraint residuals)};
\node[note,anchor=east] at (180,150.5){PhysRes-Active};
\end{plate}
\end{document}
"""
    (work / "figA2_1.tex").write_text(tex, encoding="utf-8")


def _compile_and_export(work: Path, stem: str, out_base: Path, *, compiler: str = PDFLATEX) -> None:
    for _ in range(2):
        proc = subprocess.run(
            [compiler, "-halt-on-error", "-interaction=nonstopmode", f"{stem}.tex"],
            cwd=work,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"{compiler} failed on {stem}:\n{proc.stdout[-2500:]}")
    pdf_path = work / f"{stem}.pdf"
    shutil.copy2(pdf_path, out_base.with_suffix(".pdf"))
    doc = pymupdf.open(pdf_path)
    pix = doc[0].get_pixmap(dpi=600, alpha=False)
    pix.save(out_base.with_suffix(".png"))
    doc.close()


def main() -> None:
    data = json.loads(METRICS_V5.read_text(encoding="utf-8"))
    v14 = data["online_trajectories"]["fzm1-v14"]
    v09 = data["online_trajectories"]["fzm1-v09"]

    with tempfile.TemporaryDirectory(prefix="v5_tikz_") as tmp:
        tmp_path = Path(tmp)

        w12 = tmp_path / "f12"
        w12.mkdir()
        (w12 / "common.tex").write_text(COMMON_NATURE_TEX, encoding="utf-8")
        _build_fig5_12(w12)
        _compile_and_export(w12, "fig5_12", HERE / "fig5_12_load_transfer_features", compiler=PDFLATEX)

        w13 = tmp_path / "f13"
        w13.mkdir()
        _build_fig5_13(w13)
        _compile_and_export(w13, "fig5_13", HERE / "fig5_13_rkhs_six_step_evolution", compiler=XELATEX)

        w14 = tmp_path / "f14"
        w14.mkdir()
        (w14 / "common.tex").write_text(COMMON_NATURE_TEX, encoding="utf-8")
        _build_fig5_14(v14, w14)
        _compile_and_export(w14, "fig5_14", HERE / "fig5_14_online_rule_evolution", compiler=PDFLATEX)

        wa2 = tmp_path / "a2"
        wa2.mkdir()
        (wa2 / "common.tex").write_text(COMMON_NATURE_TEX, encoding="utf-8")
        _build_figA2_1(v09, wa2)
        _compile_and_export(wa2, "figA2_1", HERE / "figA2_1_rkhs_local_recovery", compiler=PDFLATEX)

    print("Compiled Figs. 5-12, 5-13, 5-14, and A2-1 in:", HERE)


if __name__ == "__main__":
    main()
