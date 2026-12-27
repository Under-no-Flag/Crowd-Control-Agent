"""Generate pure symbolic mathematical schematics for Chapter 4 (PhysRes-Active).

Methodology-chapter standard:
- ZERO experimental hyperparameters, ZERO dataset numbers, ZERO concrete site names.
- Underlying curves are solved by the exact Chapter 4 equations (4.1), (4.4), (4.6)–(4.7),
  (4.8)–(4.10), (4.11)–(4.12), and (4.14) so every geometric relation (slope 1, saturation,
  exact SOCP nesting, sweep-line open intervals, asymmetric threshold peak) is mathematically
  true, while all ticks and labels stay strictly symbolic.
- Zero red and zero purple (navy, teal, ochre, slate only).
"""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, Patch, Rectangle
import numpy as np
from scipy.optimize import minimize

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from experiment_style import (  # noqa: E402
    CONCEPT_PALETTE,
    add_panel_label,
    apply_style,
    figure_size,
    save_figure_bundle,
)

# Internal numerical settings used solely for exact mathematical geometry
# (intentionally NOT printed on the methodology figures).
_KAPPA = 0.22
_B_H = 0.34
_LAMBDA_0 = 1e-5
_OMEGA_0 = 0.05
_OMEGA_1 = 0.04  # slightly visible floor on symbolic [0, 1] axis


def psi(v: np.ndarray, kappa: float = _KAPPA) -> np.ndarray:
    v = np.asarray(v, dtype=float)
    return np.where(v <= 0.0, v, kappa * np.log1p(np.maximum(v, 0.0) / kappa))


def psi_h(v: np.ndarray, kappa: float = _KAPPA, b_h: float = _B_H) -> np.ndarray:
    return np.minimum(psi(v, kappa), b_h)


def matern32(r: np.ndarray, lengthscale: float) -> np.ndarray:
    s = np.sqrt(3.0) * np.abs(r) / lengthscale
    return (1.0 + s) * np.exp(-s)


def solve_socp_support(
    v_c: np.ndarray,
    A: np.ndarray,
    b: np.ndarray,
    radius: float,
) -> float:
    q_a = A.shape[0]
    if q_a == 0:
        return float(radius * np.linalg.norm(v_c))
    eps_smooth = 1e-14

    def obj_and_grad(lam: np.ndarray) -> tuple[float, np.ndarray]:
        diff = v_c - A.T @ lam
        norm_val = np.sqrt(float(diff @ diff) + eps_smooth)
        val = float(b @ lam) + radius * norm_val
        grad = b - radius * (A @ diff) / norm_val
        return val, grad

    res = minimize(
        obj_and_grad,
        np.zeros(q_a, dtype=float),
        method="L-BFGS-B",
        jac=True,
        bounds=[(0.0, None)] * q_a,
        options={"ftol": 1e-13, "gtol": 1e-11, "maxiter": 600},
    )
    return float(res.fun)


# ---------------------------------------------------------------------------
# Chapter 4 Fig 4-1 (fig4_1_closed_loop_architecture):
# Pure symbolic V5 closed-loop architecture schematic (Nature M1 standard)
#   a: Prior construction & anchor initialization
#   b: Online surrogate, rule extraction, active query & checkpoint assimilation
#   c: Tri-state operational decision delivery
# ---------------------------------------------------------------------------
def _draw_academic_node(
    ax,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    body: str,
    *,
    edge_c: str,
    header_fc: str,
    body_fc: str = "#ffffff",
    header_h: float = 0.21,
    title_fs: float = 6.15,
    body_fs: float = 5.45,
    linespacing: float = 1.32,
) -> None:
    ax.add_patch(
        Rectangle(
            (x, y),
            w,
            h,
            facecolor=body_fc,
            edgecolor=edge_c,
            linewidth=0.60,
            zorder=2,
        )
    )
    ax.add_patch(
        Rectangle(
            (x, y + h - header_h),
            w,
            header_h,
            facecolor=header_fc,
            edgecolor=edge_c,
            linewidth=0.50,
            zorder=3,
        )
    )
    ax.text(
        x + w / 2.0,
        y + h - header_h / 2.0,
        title,
        ha="center",
        va="center",
        fontsize=title_fs,
        fontweight="normal",
        color="#000000",
        zorder=4,
    )
    ax.text(
        x + w / 2.0,
        y + (h - header_h) / 2.0,
        body,
        ha="center",
        va="center",
        fontsize=body_fs,
        fontweight="normal",
        color="#000000",
        linespacing=linespacing,
        zorder=4,
    )


def _draw_flow_arrow(
    ax,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    *,
    color: str,
    ls: str = "-",
    lw: float = 0.80,
) -> None:
    ax.add_patch(
        FancyArrowPatch(
            (x0, y0),
            (x1, y1),
            arrowstyle="-|>,head_length=3.6,head_width=2.1",
            color=color,
            linewidth=lw,
            linestyle=ls,
            shrinkA=0,
            shrinkB=0,
            zorder=5,
        )
    )


def plot_fig4_1() -> None:
    apply_style()
    cp = CONCEPT_PALETTE
    fig = plt.figure(figsize=figure_size("full", height_mm=110))
    ax = fig.add_axes([0.008, 0.008, 0.984, 0.984])
    ax.set_xlim(0.0, 10.0)
    ax.set_ylim(0.0, 6.00)
    ax.axis("off")

    # ---- Zone a: Prior construction & anchor initialization ----
    ax.add_patch(
        Rectangle(
            (0.08, 4.62), 9.84, 1.28,
            facecolor="#f8fafc", edgecolor=cp["navy_fill"], linewidth=0.55, zorder=0,
        )
    )
    ax.text(0.22, 5.73, "a", fontsize=8.5, fontweight="bold", color="#000000", ha="left", va="center", zorder=4)
    ax.text(0.42, 5.73, "Prior construction & anchor initialization", fontsize=6.8, fontweight="normal", color="#000000", ha="left", va="center", zorder=4)

    _draw_academic_node(
        ax, 0.22, 4.74, 2.66, 0.80,
        "Causal inputs",
        "Info set $\\mathcal{I}_h$, consistent set $\\mathcal{W}$\nActions $\\mathcal{U} = \\{u_0\\} \\cup \\mathcal{U}_+$, budget $B$",
        edge_c=cp["slate"], header_fc="#f2f4f5",
    )
    _draw_academic_node(
        ax, 3.52, 4.74, 2.98, 0.80,
        "Macroscopic conservation prior",
        "Queueing network $\\rightarrow m_{\\nu,c}^{\\rm mac}$\nTransforms $\\psi_H, \\psi_S$; transfer $\\phi_c$; kernel $K_{cc'}$",
        edge_c=cp["navy"], header_fc=cp["navy_pale"],
    )
    _draw_academic_node(
        ax, 7.14, 4.74, 2.64, 0.80,
        "Anchor status-quo queries",
        "Worst & farthest scenarios under $u_0$\nInitial paired set $\\mathcal{D}_0$ (2 queries)",
        edge_c=cp["navy"], header_fc=cp["navy_pale"],
    )
    _draw_flow_arrow(ax, 2.88, 5.14, 3.52, 5.14, color=cp["navy"])
    ax.text(3.20, 5.20, "$\\mathcal{I}_h, \\mathcal{W}, \\mathcal{U}$", fontsize=5.35, color="#000000", ha="center", va="bottom", zorder=6)
    _draw_flow_arrow(ax, 6.50, 5.14, 7.14, 5.14, color=cp["navy"])
    ax.text(6.82, 5.20, "$p_{\\nu,c}, K_{cc'}$", fontsize=5.35, color="#000000", ha="center", va="bottom", zorder=6)

    # ---- Zone b: Online closed loop ----
    ax.add_patch(
        Rectangle(
            (0.08, 1.48), 9.84, 2.86,
            facecolor="#f9fbfd", edgecolor="#b8c6d1", linewidth=0.55, zorder=0,
        )
    )
    ax.text(0.22, 4.17, "b", fontsize=8.5, fontweight="bold", color="#000000", ha="left", va="center", zorder=4)
    ax.text(
        0.42, 4.17,
        "Online surrogate, rule extraction, active query & checkpoint assimilation",
        fontsize=6.8, fontweight="normal", color="#000000", ha="left", va="center", zorder=4,
    )

    # Connector Zone a -> B1 (bus in white gap y=4.48, no crossings)
    ax.plot([5.01, 5.01], [4.74, 4.48], color=cp["navy"], lw=0.80, zorder=5)
    ax.plot([8.46, 8.46], [4.74, 4.48], color=cp["navy"], lw=0.80, zorder=5)
    ax.plot([1.15, 8.46], [4.48, 4.48], color=cp["navy"], lw=0.80, zorder=5)
    _draw_flow_arrow(ax, 1.15, 4.48, 1.15, 3.68, color=cp["navy"])
    ax.text(
        6.73, 4.50,
        "$\\mathcal{D}_0,\\ p_{\\nu,c},\\ K_{cc'}$",
        fontsize=5.35, color="#000000", ha="center", va="bottom", zorder=6,
    )

    # Upper row of Zone b: B1, B2, B3
    _draw_academic_node(
        ax, 0.22, 2.74, 2.94, 0.94,
        "Hierarchical RKHS residual surrogate",
        "Components $H, S, L, \\Delta$ & activation\n3-tier relaxation ($R_0 \\rightarrow \\mathcal{D}_u \\rightarrow R_u$)\nClosed-form $(\\widehat m_c, b_c)$ & mask $\\mathcal{X}_{\\rm forb}$",
        edge_c=cp["navy"], header_fc=cp["navy_pale"], header_h=0.22,
    )
    _draw_academic_node(
        ax, 3.68, 2.74, 2.76, 0.94,
        "Online verifiable rule extraction",
        "Nested sets $A_u^{(1)} \\subseteq A_u^{(2)}$ ($C_1, C_2$)\nExact 1D/2D sweep-line box $\\Omega$ in $z = \\zeta(x)$\nSupport guard $S(\\Omega) \\cap \\mathcal{B}_u \\neq \\varnothing$",
        edge_c=cp["teal"], header_fc="#edf7f3", header_h=0.22,
    )
    _draw_academic_node(
        ax, 7.02, 2.74, 2.76, 0.94,
        "Boundary-focused active query",
        "5-boundary weight $\\omega_c$; query cost $q_c \\in \\{1, 2\\}$\nSoft dead-arm discount $\\gamma_u \\in \\{\\gamma_{\\rm dead}, 1\\}$\nCRN paired microsim $(i, u)$ vs. $(i, u_0)$",
        edge_c=cp["navy"], header_fc=cp["navy_pale"], header_h=0.22,
    )
    _draw_flow_arrow(ax, 3.16, 3.21, 3.68, 3.21, color=cp["teal"])
    ax.text(3.42, 3.27, "$\\widehat H_c, \\widehat S_c, b_c$", fontsize=5.15, color="#000000", ha="center", va="bottom", zorder=6)
    _draw_flow_arrow(ax, 6.44, 3.21, 7.02, 3.21, color=cp["navy"])
    ax.text(6.73, 3.27, "$\\mathcal{C}_u, \\omega_c$", fontsize=5.15, color="#000000", ha="center", va="bottom", zorder=6)
    ax.text(6.73, 3.14, "search", fontsize=5.05, color="#000000", ha="center", va="top", zorder=6)

    # Search feedback return path B3 -> B1 above upper row
    ax.plot([8.40, 8.40], [3.68, 3.91], color=cp["navy"], lw=0.80, zorder=5)
    ax.plot([8.40, 2.15], [3.91, 3.91], color=cp["navy"], lw=0.80, zorder=5)
    _draw_flow_arrow(ax, 2.15, 3.91, 2.15, 3.68, color=cp["navy"])
    ax.text(
        5.28, 3.94,
        "Update $\\mathcal{D} \\leftarrow \\mathcal{D} \\cup \\{(c, c^0)\\}$",
        fontsize=5.30, color="#000000", ha="center", va="bottom", zorder=6,
    )

    # Lower row of Zone b: B5 (assimilation) & B4 (checkpoint verification)
    _draw_academic_node(
        ax, 0.90, 1.62, 4.20, 0.84,
        "Feasibility-preserving assimilation",
        "$\\mathcal{M}^+ = \\operatorname{Assimilate}(\\mathcal{M}, \\mathcal{D}_{\\rm chk})$\n$\\mathcal{C}_{\\rm feas}(\\mathcal{M}^+) \\supseteq \\mathcal{C}_{\\rm feas}(\\mathcal{M})$; fail $\\rightarrow \\mathcal{X}_{\\rm forb}$",
        edge_c=cp["ochre"], header_fc="#fbf5ee", header_h=0.22,
    )
    _draw_academic_node(
        ax, 6.62, 1.62, 3.16, 0.84,
        "Anytime checkpoint verification",
        "Critical pair $\\mathcal{T}$ & dual SOCP bound $U(u, \\Omega)$\nIndependent replications ($r$) on $\\mathcal{T}$\nPass: update certified $(u^\\star, \\Omega^\\star)$",
        edge_c=cp["ochre"], header_fc="#fbf5ee", header_h=0.22,
    )

    # B2 -> B4 orthogonal drop
    ax.plot([5.06, 5.06], [2.74, 2.59], color=cp["ochre"], lw=0.80, zorder=5)
    ax.plot([5.06, 8.20], [2.59, 2.59], color=cp["ochre"], lw=0.80, zorder=5)
    _draw_flow_arrow(ax, 8.20, 2.59, 8.20, 2.46, color=cp["ochre"])
    ax.text(
        6.63, 2.61,
        "checkpoint / search end",
        fontsize=5.20, color="#000000", ha="center", va="bottom", zorder=6,
    )

    # B4 -> B5 assimilation batch
    _draw_flow_arrow(ax, 6.62, 2.04, 5.10, 2.04, color=cp["ochre"])
    ax.text(5.86, 2.10, "new batch $\\mathcal{D}_{\\rm chk}$", fontsize=5.20, color="#000000", ha="center", va="bottom", zorder=6)

    # B5 -> B1 closed-loop posterior feedback
    _draw_flow_arrow(ax, 1.69, 2.46, 1.69, 2.74, color=cp["ochre"], ls="--")
    ax.text(
        1.78, 2.60,
        "posterior & $\\mathcal{X}_{\\rm forb}$; resume if budget remains",
        fontsize=5.10, color="#000000", ha="left", va="center", zorder=6,
    )

    # ---- Zone c: Tri-state operational decision delivery ----
    ax.add_patch(
        Rectangle(
            (0.08, 0.08), 9.84, 1.10,
            facecolor="#f7faf8", edgecolor="#c6e0d6", linewidth=0.55, zorder=0,
        )
    )
    ax.text(0.22, 1.02, "c", fontsize=8.5, fontweight="bold", color="#000000", ha="left", va="center", zorder=4)
    ax.text(0.42, 1.02, "Tri-state operational decision delivery", fontsize=6.8, fontweight="normal", color="#000000", ha="left", va="center", zorder=4)

    # Connector B4 -> Zone c distribution bus (clean of header text)
    ax.plot([8.20, 8.20], [1.62, 1.32], color=cp["teal"], lw=0.80, zorder=5)
    ax.plot([8.20, 5.00], [1.32, 1.32], color=cp["teal"], lw=0.80, zorder=5)
    ax.plot([5.00, 5.00], [1.32, 0.93], color=cp["teal"], lw=0.80, zorder=5)
    ax.plot([1.70, 8.30], [0.93, 0.93], color=cp["teal"], lw=0.80, zorder=5)
    _draw_flow_arrow(ax, 1.70, 0.93, 1.70, 0.80, color=cp["navy"])
    _draw_flow_arrow(ax, 5.00, 0.93, 5.00, 0.80, color=cp["teal"])
    _draw_flow_arrow(ax, 8.30, 0.93, 8.30, 0.80, color=cp["slate"])
    ax.text(
        4.95, 1.34,
        "universal $C_1$ early stop or budget $B$ reached: certified $(u^\\star, \\Omega^\\star)$",
        fontsize=5.25, color="#000000", ha="center", va="bottom", zorder=6,
    )

    _draw_academic_node(
        ax, 0.22, 0.20, 2.96, 0.60,
        "Direct activation",
        "$\\Omega^\\star = \\mathbb{R}^p$: execute $u^\\star$ immediately\nControl site, release rate & duration",
        edge_c=cp["navy"], header_fc=cp["navy_pale"], body_fc="#f7fafd", header_h=0.20, title_fs=6.05, body_fs=5.30, linespacing=1.26,
    )
    _draw_academic_node(
        ax, 3.52, 0.20, 2.96, 0.60,
        "Conditional activation rule",
        "Policy $\\pi_{u^\\star, \\Omega^\\star}(z)$: activate iff $z \\in \\Omega^\\star$\nReading variable & closed box $[l, r]$",
        edge_c=cp["teal"], header_fc="#edf7f3", body_fc="#f6fbf9", header_h=0.20, title_fs=6.05, body_fs=5.30, linespacing=1.26,
    )
    _draw_academic_node(
        ax, 6.82, 0.20, 2.96, 0.60,
        "Cautious hold",
        "$\\Omega^\\star = \\varnothing$ or $z \\notin \\Omega^\\star$: retain $u_0$\nZero unverified intervention",
        edge_c=cp["slate"], header_fc="#f2f4f5", body_fc="#fafbfb", header_h=0.20, title_fs=6.05, body_fs=5.30, linespacing=1.26,
    )

    save_figure_bundle(fig, HERE / "fig4_1_closed_loop_architecture")


# ---------------------------------------------------------------------------
# Chapter 4 Fig 4-2 (fig4_2_rkhs_transform_and_bounds):
# Pure symbolic 3-panel mechanism triptych (Nature M2 schematic standard)
#   a: Asymmetric residual transform
#   b: One-sided RKHS uncertainty set & nested SOCP upper bound
#   c: Hierarchical relaxation isolating a single-action spike
# ---------------------------------------------------------------------------
def plot_fig4_2() -> None:
    apply_style()
    cp = CONCEPT_PALETTE
    fig = plt.figure(figsize=figure_size("full", height_mm=78))
    gs = GridSpec(
        1, 3,
        width_ratios=[0.94, 1.32, 1.02],
        wspace=0.31,
        left=0.058,
        right=0.985,
        top=0.80,
        bottom=0.22,
    )

    # ---- Panel a: Asymmetric transform (direct curve-end labels, balanced geometric partition) ----
    ax_a = fig.add_subplot(gs[0, 0])
    v = np.linspace(-0.56, 2.02, 600)
    y_s = psi(v)
    y_h = psi_h(v)
    v_sat = float(_KAPPA * (np.exp(_B_H / _KAPPA) - 1.0))

    # Assert exact mathematical invariants
    assert abs(float(psi(0.0))) < 1e-12
    assert abs((float(psi(1e-6)) - float(psi(-1e-6))) / 2e-6 - 1.0) < 1e-4
    assert abs(float(psi_h(v_sat)) - _B_H) < 1e-12

    # Balanced geometric domain partition: whisper-pale tint on safe side (v <= 0)
    ax_a.axvspan(-0.88, 0.0, color="#f2f5f8", alpha=0.95, lw=0, zorder=0)
    ax_a.axhline(0.0, color="#dce1e4", lw=0.50, zorder=0.5)
    ax_a.axvline(0.0, color=cp["charcoal"], lw=0.55, ls="--", zorder=1)
    ax_a.plot([0.0, v_sat], [_B_H, _B_H], color=cp["guide"], lw=0.55, ls=":", zorder=1)
    ax_a.plot([v_sat, v_sat], [-0.56, _B_H], color=cp["guide"], lw=0.55, ls=":", zorder=1)

    v_id = np.linspace(-0.56, 0.47, 120)
    ax_a.plot(v_id, v_id, color=cp["slate"], lw=0.85, ls="--", zorder=2)
    ax_a.plot(v, y_s, color=cp["teal"], lw=1.35, zorder=3)
    ax_a.plot(v, y_h, color=cp["navy"], lw=1.45, zorder=4)

    ax_a.scatter([0.0], [0.0], s=16, color="#000000", zorder=5)
    ax_a.scatter([v_sat], [_B_H], s=16, color=cp["navy"], zorder=5)

    # 100% pure black regular labels (zero grey text, zero legend box, zero bbox)
    ax_a.text(0.50, 0.46, r"$y = v$", fontsize=5.8, color="#000000", va="center", ha="left")
    ax_a.text(2.07, float(psi(2.02)), r"$\psi_S(v)$", fontsize=6.0, color="#000000", va="center", ha="left")
    ax_a.text(2.07, _B_H, r"$\psi_H(v)$", fontsize=6.0, color="#000000", va="center", ha="left")

    ax_a.annotate(
        r"$\psi'(0) = 1$",
        xy=(0.0, 0.0),
        xytext=(0.46, -0.27),
        fontsize=5.9,
        color="#000000",
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.55, shrinkA=1, shrinkB=2.5),
    )
    ax_a.text(-0.44, 0.62, "Safe", fontsize=5.9, color="#000000", ha="center", va="top")
    ax_a.text(1.32, 0.62, "Exceedance", fontsize=5.9, color="#000000", ha="center", va="top")

    ax_a.set_xlim(-0.88, 2.58)
    ax_a.set_ylim(-0.56, 0.66)
    ax_a.set_xticks([0.0, v_sat])
    ax_a.set_xticklabels(["0", r"$v_{\rm sat}$"], fontsize=6.2, color="#000000")
    ax_a.set_yticks([0.0, _B_H])
    ax_a.set_yticklabels(["0", r"$b_H$"], fontsize=6.2, color="#000000")
    ax_a.set_xlabel(r"Signed deviation $v$", fontsize=6.8, fontweight="normal", color="#000000")
    ax_a.set_ylabel(r"Transformed deviation $\psi_\nu(v)$", fontsize=6.8, fontweight="normal", color="#000000")
    ax_a.set_title("Asymmetric transform", fontsize=7.0, fontweight="normal", color="#000000", loc="left", pad=8)
    add_panel_label(ax_a, "a", x=-0.16, y=1.08)

    # ---- Panel b: One-sided RKHS uncertainty set & nested SOCP upper bound ----
    ax_b = fig.add_subplot(gs[0, 1])

    x_obs = np.array([0.08, 0.30, 0.52, 0.72, 0.92])
    y_obs = np.array([-0.14, -0.04, 0.04, 0.20, -0.10])
    is_one_sided = np.array([False, False, False, True, False])
    eps_obs = np.full(5, 0.032)
    eps_target = 0.032
    R = 0.55
    ell = 0.32

    x_grid = np.linspace(0.0, 1.0, 105)
    K_dd = matern32(x_obs[:, None] - x_obs[None, :], ell)
    K_gg = matern32(x_grid[:, None] - x_grid[None, :], ell)
    K_dg = matern32(x_obs[:, None] - x_grid[None, :], ell)

    lower_obs = y_obs - eps_obs
    upper_obs = np.where(is_one_sided, R * np.sqrt(np.diag(K_dd)), y_obs + eps_obs)
    mu_obs = 0.5 * (lower_obs + upper_obs)
    delta_obs = 0.5 * (upper_obs - lower_obs)

    inv_G = np.linalg.inv(K_dd + _LAMBDA_0 * np.eye(len(x_obs)))
    W = inv_G @ K_dg
    m_ridge = mu_obs @ W
    var_rem = np.maximum(
        np.diag(K_gg) - 2.0 * np.sum(W * K_dg, axis=0) + np.sum(W * (K_dd @ W), axis=0),
        0.0,
    )
    b_ridge = R * np.sqrt(var_rem) + delta_obs @ np.abs(W) + eps_target

    socp_upper = np.empty_like(x_grid)
    socp_lower = np.empty_like(x_grid)
    for idx in range(len(x_grid)):
        pts = np.r_[x_obs, x_grid[idx]]
        K_sub = matern32(pts[:, None] - pts[None, :], ell)
        eigvals, eigvecs = np.linalg.eigh(K_sub)
        V = eigvecs * np.sqrt(np.maximum(eigvals, 0.0))[None, :]
        v_c = V[-1]
        rows_A, vals_b = [], []
        for j in range(len(x_obs)):
            vj = V[j]
            rows_A.append(-vj)
            vals_b.append(-(y_obs[j] - eps_obs[j]))
            if not is_one_sided[j]:
                rows_A.append(vj)
                vals_b.append(y_obs[j] + eps_obs[j])
        A_mat = np.vstack(rows_A)
        b_vec = np.asarray(vals_b, dtype=float)
        socp_upper[idx] = solve_socp_support(v_c, A_mat, b_vec, R) + eps_target
        socp_lower[idx] = -solve_socp_support(-v_c, A_mat, b_vec, R) - eps_target

    assert np.all(socp_upper <= m_ridge + b_ridge + 1e-3)
    assert np.all(socp_lower >= m_ridge - b_ridge - 1e-3)

    ax_b.axhline(0.0, color=cp["guide"], lw=0.55, ls="--", zorder=1)

    ax_b.fill_between(
        x_grid,
        m_ridge - b_ridge,
        m_ridge + b_ridge,
        color=cp["slate_fill"],
        alpha=0.80,
        linewidth=0.0,
        zorder=2,
    )
    ax_b.plot(x_grid, m_ridge + b_ridge, color=cp["slate"], lw=0.85, ls="--", zorder=3)
    ax_b.plot(x_grid, m_ridge - b_ridge, color=cp["slate"], lw=0.85, ls="--", zorder=3)

    ax_b.fill_between(
        x_grid,
        socp_lower,
        socp_upper,
        color=cp["navy_fill"],
        alpha=0.72,
        linewidth=0.0,
        zorder=4,
    )
    ax_b.plot(x_grid, socp_upper, color=cp["navy"], lw=1.45, zorder=5)
    ax_b.plot(x_grid, socp_lower, color=cp["navy"], lw=0.95, zorder=5)

    two_mask = ~is_one_sided
    ax_b.errorbar(
        x_obs[two_mask],
        y_obs[two_mask],
        yerr=eps_obs[two_mask],
        fmt="o",
        ms=3.6,
        color=cp["teal"],
        ecolor=cp["teal"],
        elinewidth=0.95,
        capsize=2.2,
        zorder=6,
    )

    x_one = float(x_obs[is_one_sided][0])
    y_one = float(y_obs[is_one_sided][0])
    e_one = float(eps_obs[is_one_sided][0])
    ax_b.plot([x_one - 0.020, x_one + 0.020], [y_one - e_one, y_one - e_one], color=cp["ochre"], lw=1.25, zorder=6)
    ax_b.annotate(
        "",
        xy=(x_one, 0.56),
        xytext=(x_one, y_one - e_one),
        arrowprops=dict(arrowstyle="-|>", color=cp["ochre"], lw=1.20, mutation_scale=7.0),
        zorder=6,
    )
    ax_b.scatter([x_one], [y_one], s=22, color=cp["ochre"], marker="^", zorder=7)
    ax_b.annotate(
        r"$\varepsilon_c^+ = +\infty$",
        xy=(x_one + 0.008, 0.48),
        xytext=(0.82, 0.58),
        fontsize=5.7,
        color="#000000",
        ha="left",
        va="center",
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.50, shrinkA=1, shrinkB=2),
    )

    # Crisp pure-black caliper showing gap removed by dual SOCP (zero bbox)
    idx_gap = 68
    ax_b.annotate(
        "",
        xy=(x_grid[idx_gap], m_ridge[idx_gap] + b_ridge[idx_gap]),
        xytext=(x_grid[idx_gap], socp_upper[idx_gap]),
        arrowprops=dict(arrowstyle="<->", color="#000000", lw=0.60, shrinkA=1, shrinkB=1),
        zorder=7,
    )
    ax_b.text(
        0.585,
        0.515,
        "Temp-cap\ngap",
        fontsize=5.6,
        color="#000000",
        ha="right",
        va="center",
        zorder=8,
    )

    ax_b.set_xlim(0.0, 1.0)
    ax_b.set_ylim(-0.54, 0.70)
    ax_b.set_xticks([])
    ax_b.set_yticks([0.0])
    ax_b.set_yticklabels(["0"], fontsize=6.2, color="#000000")
    ax_b.set_xlabel(r"Normalized scenario coordinate $\tilde x$", fontsize=6.8, fontweight="normal", color="#000000")
    ax_b.set_ylabel(r"Transformed residual $f(\tilde x)$", fontsize=6.8, fontweight="normal", color="#000000")
    ax_b.set_title("One-sided RKHS & SOCP bound", fontsize=7.0, fontweight="normal", color="#000000", loc="left", pad=8)
    add_panel_label(ax_b, "b", x=-0.10, y=1.08)

    # Frameless 2-column legend cleanly below Panel b (zero box, zero overlap)
    leg_b = [
        Patch(fc=cp["slate_fill"], ec=cp["slate"], lw=0.75, ls="--", label=r"Linear band $\widehat m_c \pm b_c$"),
        Patch(fc=cp["navy_fill"], ec=cp["navy"], lw=1.0, label=r"SOCP envelope $U_{H,c}$"),
        Line2D([0], [0], marker="o", color=cp["teal"], lw=0.95, ms=3.5, label=r"Two-sided ($y_c \pm \varepsilon_c$)"),
        Line2D([0], [0], marker="^", color=cp["ochre"], lw=0.95, ms=4.2, label=r"One-sided ($\varepsilon_c^+ = +\infty$)"),
    ]
    ax_b.legend(
        handles=leg_b,
        loc="upper center",
        bbox_to_anchor=(0.50, -0.175),
        ncol=2,
        fontsize=5.5,
        columnspacing=0.95,
        handlelength=1.45,
        handletextpad=0.40,
        frameon=False,
    )

    # ---- Panel c: Hierarchical relaxation vs. global inflation (exact 2D RKHS ball slice) ----
    ax_c = fig.add_subplot(gs[0, 2])
    rho = 0.65
    r0 = 1.00
    y_low = 1.30
    r_u_prime = 1.60
    r_glob = 2.05

    # Parametric boundary of exact RKHS ball f^T G^{-1} f <= R^2
    theta = np.linspace(0.0, 2.0 * np.pi, 400)
    chol = np.array([[1.0, 0.0], [rho, np.sqrt(1.0 - rho**2)]])

    def ball_xy(radius: float) -> tuple[np.ndarray, np.ndarray]:
        pts = radius * (chol @ np.vstack([np.cos(theta), np.sin(theta)]))
        return pts[0], pts[1]

    # Exact global slice {f^T G^{-1} f <= r_glob^2, f_2 >= y_low}
    e_gx, e_gy = ball_xy(r_glob)
    g_mask = e_gy >= y_low
    # Order boundary cleanly using exact intersection angles via quadratic f1(f2) at f2 = y_low
    disc_g = np.sqrt((1.0 - rho**2) * (r_glob**2 - y_low**2))
    g_f1_lo = rho * y_low - disc_g
    g_f1_hi = rho * y_low + disc_g
    g_f1_max = r_glob  # attained at f2 = rho * r_glob = 1.24 >= y_low = 1.22!
    assert rho * r_glob >= y_low

    # Build contiguous polygon for global upper cap (angle around center (0, 0))
    pts_cap = np.column_stack([e_gx[g_mask], e_gy[g_mask]])
    pts_cap = np.vstack([[g_f1_hi, y_low], pts_cap, [g_f1_lo, y_low]])
    ang = np.arctan2(pts_cap[:, 1] - y_low, pts_cap[:, 0] - rho * y_low)
    pts_cap = pts_cap[np.argsort(ang)]

    # Draw origin reference hairlines
    ax_c.axhline(0.0, color="#dce1e4", lw=0.50, zorder=0)
    ax_c.axvline(0.0, color="#dce1e4", lw=0.50, zorder=0)

    # Global relaxation feasible cap (soft warm-sand fill + ochre dashed edge)
    ax_c.fill(pts_cap[:, 0], pts_cap[:, 1], facecolor=cp["ochre_fill"], edgecolor=cp["ochre"], lw=0.95, ls="--", zorder=2)

    # Global ball faint outer outline for geometric context
    ax_c.plot(e_gx, e_gy, color=cp["ochre"], lw=0.60, ls=":", alpha=0.65, zorder=1)

    # Level-0 joint ball ||f|| <= R_0 (disjoint from f_2 >= y_low -> empty!)
    e_0x, e_0y = ball_xy(r0)
    ax_c.fill(e_0x, e_0y, facecolor=cp["slate_fill"], edgecolor=cp["charcoal"], lw=0.85, ls="--", alpha=0.65, zorder=3)
    assert y_low > r0  # guarantees F_0 = empty set

    # Spike lower bound half-space f_2 >= y_low
    ax_c.axhline(y_low, color=cp["ochre"], lw=1.0, ls="-", zorder=4)
    ax_c.annotate(
        "",
        xy=(-1.42, y_low + 0.34),
        xytext=(-1.42, y_low),
        arrowprops=dict(arrowstyle="-|>", color=cp["ochre"], lw=0.85, mutation_scale=6.5),
        zorder=5,
    )

    # Hierarchical relaxation set: decoupled |f_1| <= R_0 and y_low <= f_2 <= R_{u'}
    ax_c.add_patch(
        Rectangle(
            (-r0, y_low), 2.0 * r0, r_u_prime - y_low,
            facecolor=cp["navy_fill"], edgecolor=cp["navy"], lw=1.35, alpha=0.88, zorder=5,
        )
    )

    # Direct pure-black symbolic annotations (zero pill boxes, zero grey/colored text)
    ax_c.text(0.0, 0.02, r"$\|f\| \leq R_0$", fontsize=5.8, color="#000000", ha="center", va="center", zorder=6)
    ax_c.annotate(
        r"$\mathcal{F}_0 = \varnothing$",
        xy=(-0.15, 1.15),
        xytext=(-1.32, 0.78),
        fontsize=5.8,
        color="#000000",
        ha="center",
        va="center",
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.50, shrinkA=1.5, shrinkB=2),
        zorder=7,
    )
    ax_c.text(1.48, 1.66, "Global", fontsize=5.6, color="#000000", ha="center", va="center", zorder=6)
    ax_c.text(0.0, 1.76, "Hierarchical", fontsize=5.6, color="#000000", ha="center", va="bottom", zorder=6)
    ax_c.annotate(
        "",
        xy=(0.0, 1.60),
        xytext=(0.0, 1.73),
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.45, shrinkA=0, shrinkB=1),
    )

    # Aligned horizontal projection-interval bars inside lower open margin
    y_bar_h = -1.32
    y_bar_g = -1.66
    # Hierarchical projection on f_1: exact [-R_0, +R_0]
    ax_c.plot([-r0, r0], [y_bar_h, y_bar_h], color=cp["navy"], lw=1.7, solid_capstyle="butt", zorder=6)
    for xv in (-r0, r0):
        ax_c.plot([xv, xv], [y_bar_h - 0.08, y_bar_h + 0.08], color=cp["navy"], lw=0.9, zorder=6)
    ax_c.text(-r0 - 0.08, y_bar_h, "Hier.", fontsize=5.3, color="#000000", ha="right", va="center")

    # Global projection on f_1: exact [g_f1_lo, g_f1_max]
    ax_c.plot([g_f1_lo, g_f1_max], [y_bar_g, y_bar_g], color=cp["ochre"], lw=1.7, solid_capstyle="butt", zorder=6)
    for xv in (g_f1_lo, g_f1_max):
        ax_c.plot([xv, xv], [y_bar_g - 0.08, y_bar_g + 0.08], color=cp["ochre"], lw=0.9, zorder=6)
    ax_c.text(g_f1_lo - 0.08, y_bar_g, "Global", fontsize=5.3, color="#000000", ha="right", va="center")

    # Subtle vertical dashed drop line showing global upper bound hits +R_glob
    ax_c.plot([g_f1_max, g_f1_max], [y_bar_g + 0.08, rho * r_glob], color=cp["guide"], lw=0.50, ls=":", zorder=1)
    ax_c.plot([r0, r0], [y_bar_h + 0.08, y_low], color=cp["guide"], lw=0.50, ls=":", zorder=1)

    ax_c.set_xlim(-2.08, 2.28)
    ax_c.set_ylim(-1.95, 2.24)
    ax_c.set_xticks([-r0, 0.0, r0, r_glob])
    ax_c.set_xticklabels([r"$-R_0$", "0", r"$+R_0$", r"$+R_{\rm g}$"], fontsize=6.0, color="#000000")
    ax_c.set_yticks([0.0, y_low, r_u_prime])
    ax_c.set_yticklabels(["0", r"$y_{\rm low}$", r"$R_{u'}$"], fontsize=6.0, color="#000000")
    ax_c.set_xlabel(r"Untested $f(i', u)$", fontsize=6.8, fontweight="normal", color="#000000")
    ax_c.set_ylabel(r"Spike $f(i, u')$", fontsize=6.8, fontweight="normal", color="#000000")
    ax_c.set_title("Hierarchical relaxation", fontsize=7.0, fontweight="normal", color="#000000", loc="left", pad=8)
    add_panel_label(ax_c, "c", x=-0.16, y=1.08)

    save_figure_bundle(fig, HERE / "fig4_2_rkhs_transform_and_bounds")


# ---------------------------------------------------------------------------
# Chapter 4 Fig 4-4 (fig4_3_exact_rect_and_acquisition): Symbolic sweep & weights
# ---------------------------------------------------------------------------
def extract_max_rect_2d(
    z1: np.ndarray,
    z2: np.ndarray,
    allowed: np.ndarray,
    min_cov: int,
) -> tuple[tuple[float, float, float, float], list[float], np.ndarray]:
    xs = np.sort(np.unique(z1[allowed]))
    best_key = (-1, -1.0)
    best_rect = (0.0, 0.0, 0.0, 0.0)
    best_cuts: list[float] = []
    best_mask = np.zeros(len(z1), dtype=bool)
    r1 = float(np.ptp(z1)) or 1.0
    r2 = float(np.ptp(z2)) or 1.0

    for i in range(len(xs)):
        l1 = xs[i]
        for j in range(i, len(xs)):
            u1 = xs[j]
            in_strip = (z1 >= l1) & (z1 <= u1)
            forbid_z2 = np.sort(np.unique(z2[in_strip & (~allowed)]))
            bounds = np.concatenate(([-np.inf], forbid_z2, [np.inf]))
            for k in range(len(bounds) - 1):
                lo_open, hi_open = bounds[k], bounds[k + 1]
                cand = in_strip & allowed & (z2 > lo_open) & (z2 < hi_open)
                cov = int(np.sum(cand))
                if cov < min_cov:
                    continue
                l2 = float(np.min(z2[cand]))
                u2 = float(np.max(z2[cand]))
                width_score = (u1 - l1) / r1 + (u2 - l2) / r2
                key = (cov, width_score)
                if key > best_key:
                    best_key = key
                    best_rect = (float(l1), float(u1), l2, u2)
                    best_cuts = forbid_z2.tolist()
                    best_mask = cand.copy()
    return best_rect, best_cuts, best_mask


def plot_fig4_3() -> None:
    apply_style()
    cp = CONCEPT_PALETTE
    fig = plt.figure(figsize=figure_size("full", height_mm=80))
    gs = GridSpec(
        1, 2,
        width_ratios=[1.24, 1.00],
        wspace=0.28,
        left=0.062,
        right=0.985,
        top=0.81,
        bottom=0.23,
    )

    # ---- Panel a: Symbolic exact 2D sweep-line extraction ----
    ax_a = fig.add_subplot(gs[0, 0])
    data = [
        (0.35, 0.36, 1, True, 0.14),
        (0.42, 0.46, 1, False, 0.22),
        (0.49, 0.37, 1, False, 0.19),
        (0.54, 0.55, 1, True, 0.26),
        (0.61, 0.47, 2, False, 0.04),
        (0.69, 0.62, 2, False, 0.06),
        (0.41, 0.63, 1, False, 0.15),
        (0.67, 0.39, 2, False, 0.11),
        (0.53, 0.67, 1, False, 0.18),
        (0.44, 0.79, 0, False, -0.10),
        (0.60, 0.22, 0, False, -0.08),
        (0.50, 0.89, 0, False, -0.14),
        (0.38, 0.94, 1, False, 0.18),
        (0.63, 0.10, 2, False, 0.08),
        (0.36, 0.13, 1, False, 0.13),
        (0.10, 0.45, 0, False, -0.12),
        (0.15, 0.68, 0, False, -0.09),
        (0.12, 0.22, 1, False, 0.16),
        (0.24, 0.82, 0, False, -0.15),
        (0.27, 0.52, 0, False, -0.11),
        (0.81, 0.33, 0, False, -0.11),
        (0.85, 0.64, 0, False, -0.07),
        (0.90, 0.21, 0, False, -0.18),
        (0.79, 0.70, 2, False, 0.07),
        (0.88, 0.48, 1, False, 0.10),
        (0.18, 0.39, 1, False, 0.17),
        (0.18, 0.39, 0, False, -0.06),
    ]
    z1 = np.array([d[0] for d in data])
    z2 = np.array([d[1] for d in data])
    grade = np.array([d[2] for d in data])
    measured = np.array([d[3] for d in data])
    margin = np.array([d[4] for d in data])
    allowed = grade > 0

    effective_allowed = allowed.copy()
    for idx in range(len(data)):
        same = (np.abs(z1 - z1[idx]) < 1e-12) & (np.abs(z2 - z2[idx]) < 1e-12)
        if np.any(~allowed[same]):
            effective_allowed[same] = False

    (l1, u1, l2, u2), cuts, rect_mask = extract_max_rect_2d(z1, z2, effective_allowed, min_cov=6)
    assert int(rect_mask.sum()) >= 6
    assert bool(np.any(measured & rect_mask))
    assert not bool(np.any((~effective_allowed) & rect_mask))

    ax_a.axvspan(l1, u1, color="#f2f5f8", alpha=0.95, lw=0, zorder=0)
    ax_a.axvline(l1, color=cp["slate"], lw=0.70, ls=":", zorder=1)
    ax_a.axvline(u1, color=cp["slate"], lw=0.70, ls=":", zorder=1)

    for cut in cuts:
        ax_a.plot([l1, u1], [cut, cut], color=cp["ochre"], lw=0.95, ls="--", zorder=2)

    pad_x, pad_y = 0.016, 0.020
    rect_patch = Rectangle(
        (l1 - pad_x, l2 - pad_y),
        (u1 - l1) + 2 * pad_x,
        (u2 - l2) + 2 * pad_y,
        facecolor=cp["teal_fill"],
        edgecolor=cp["teal"],
        linewidth=1.35,
        alpha=0.82,
        zorder=2.5,
    )
    ax_a.add_patch(rect_patch)

    ax_a.scatter(z1[grade == 1], z2[grade == 1], s=24, color=cp["navy"], marker="o", label=r"$C_1$ feasible", zorder=5)
    ax_a.scatter(z1[grade == 2], z2[grade == 2], s=23, color=cp["teal"], marker="D", label=r"$C_2$ mitigation", zorder=5)
    ax_a.scatter(z1[grade == 0], z2[grade == 0], s=28, color=cp["ochre"], marker="x", linewidths=1.15, label="Excluded", zorder=6)
    ax_a.scatter(z1[measured], z2[measured], s=72, facecolors="none", edgecolors="#000000", linewidths=0.95, label=r"Support $\mathcal{B}_u$", zorder=6.5)

    in_idx = np.where(rect_mask)[0]
    ver_idx = in_idx[np.argsort(np.abs(margin[in_idx]))[:2]]
    ax_a.scatter(z1[ver_idx], z2[ver_idx], s=86, facecolors="none", edgecolors=cp["ochre"], linewidths=1.05, linestyle="--", marker="s", label=r"Critical pair $\mathcal{T}$", zorder=7)

    # 100% pure black normal-weight annotations (zero pill boxes, zero colored/grey text)
    ax_a.text(0.5 * (l1 + u1), 1.055, r"Strip $[l_1, r_1]$", fontsize=5.8, color="#000000", ha="center", va="top")
    ax_a.annotate(
        r"$\Omega^\star$",
        xy=(0.50, l2 - pad_y),
        xytext=(0.48, 0.255),
        fontsize=6.0,
        color="#000000",
        ha="center",
        va="top",
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.50, shrinkA=1, shrinkB=2),
        zorder=8,
    )
    ax_a.annotate(
        r"$F(l_1, r_1)$ cuts",
        xy=(u1, cuts[0]),
        xytext=(0.75, cuts[0] - 0.105),
        fontsize=5.7,
        color="#000000",
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.50, shrinkA=1, shrinkB=2),
    )
    ax_a.annotate(
        r"Aliased $z$",
        xy=(0.18, 0.39),
        xytext=(0.03, 0.56),
        fontsize=5.7,
        color="#000000",
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.50, shrinkA=1, shrinkB=4),
    )

    ax_a.set_xlim(0.0, 1.0)
    ax_a.set_ylim(0.0, 1.08)
    ax_a.set_xticks([l1, u1])
    ax_a.set_xticklabels([r"$l_1$", r"$r_1$"], fontsize=6.2, color="#000000")
    ax_a.set_yticks([l2, u2])
    ax_a.set_yticklabels([r"$l_2$", r"$r_2$"], fontsize=6.2, color="#000000")
    ax_a.set_xlabel(r"Verifiable reading $z_1$", fontsize=6.8, fontweight="normal", color="#000000")
    ax_a.set_ylabel(r"Verifiable reading $z_2$", fontsize=6.8, fontweight="normal", color="#000000")
    ax_a.set_title("Exact 2D rule extraction", fontsize=7.0, fontweight="normal", color="#000000", loc="left", pad=8)
    ax_a.legend(
        loc="upper center",
        bbox_to_anchor=(0.48, -0.185),
        ncol=3,
        fontsize=5.5,
        columnspacing=0.95,
        handletextpad=0.38,
        borderaxespad=0.0,
        frameon=False,
    )
    add_panel_label(ax_a, "a", x=-0.12, y=1.08)

    # ---- Panel b: Purely symbolic boundary-focusing factors ----
    ax_b = fig.add_subplot(gs[0, 1])
    u = np.linspace(-2.0, 2.0, 501)
    a_val = np.maximum(1.0 - np.abs(u), 0.0)
    p_val = np.clip(0.5 - 0.5 * u, 0.0, 1.0)
    w_val = (_OMEGA_0 + (1.0 - _OMEGA_0) * p_val) * a_val + _OMEGA_1

    assert abs(float(a_val[250]) - 1.0) < 1e-12
    assert float(w_val[np.isclose(u, -0.4)][0]) > float(w_val[np.isclose(u, 0.4)][0])

    # Balanced geometric domain partition across x = 0 (matching Fig. 4-2a)
    ax_b.axvspan(-2.0, 0.0, color="#f2f5f8", alpha=0.95, lw=0, zorder=0)
    ax_b.axvline(0.0, color=cp["charcoal"], lw=0.55, ls="--", zorder=1)

    ax_b.fill_between(u, 0.0, w_val, color=cp["navy_fill"], alpha=0.58, linewidth=0.0, zorder=2)
    ax_b.plot(u, a_val, color=cp["slate"], lw=1.00, ls="--", label=r"Uncertainty $a(x, b)$", zorder=3)
    ax_b.plot(u, p_val, color=cp["teal"], lw=1.20, ls="-.", label=r"Feasible margin $p(-x, b)$", zorder=3.5)
    ax_b.plot(u, w_val, color=cp["navy"], lw=1.45, label=r"Focusing weight $\tilde\omega(x)$", zorder=4)

    peak_w = (_OMEGA_0 + (1.0 - _OMEGA_0) * 0.5) * 1.0 + _OMEGA_1
    ax_b.scatter([0.0], [peak_w], s=18, color=cp["navy"], zorder=5)
    ax_b.annotate(
        r"Peak ($x = 0$)",
        xy=(0.0, peak_w),
        xytext=(0.42, 0.69),
        fontsize=5.8,
        color="#000000",
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.50, shrinkA=1, shrinkB=3),
    )
    ax_b.annotate(
        r"Floor $\omega_1$",
        xy=(1.50, _OMEGA_1),
        xytext=(1.05, 0.22),
        fontsize=5.8,
        color="#000000",
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.50, shrinkA=1, shrinkB=2),
    )

    ax_b.text(-1.0, 1.09, "Safe", fontsize=5.9, color="#000000", ha="center", va="top")
    ax_b.text(1.0, 1.09, "Exceedance", fontsize=5.9, color="#000000", ha="center", va="top")

    ax_b.set_xlim(-2.0, 2.0)
    ax_b.set_ylim(0.0, 1.14)
    ax_b.set_xticks([-1.0, 0.0, 1.0])
    ax_b.set_xticklabels([r"$-b$", "0", r"$+b$"], fontsize=6.2, color="#000000")
    ax_b.set_yticks([0.0, 1.0])
    ax_b.set_yticklabels(["0", "1"], fontsize=6.2, color="#000000")
    ax_b.set_xlabel(r"Signed boundary distance $x$", fontsize=6.8, fontweight="normal", color="#000000")
    ax_b.set_ylabel("Normalized weight", fontsize=6.8, fontweight="normal", color="#000000")
    ax_b.set_title("Boundary-focusing weight", fontsize=7.0, fontweight="normal", color="#000000", loc="left", pad=8)
    ax_b.legend(
        loc="upper center",
        bbox_to_anchor=(0.50, -0.185),
        ncol=2,
        fontsize=5.5,
        columnspacing=0.95,
        handlelength=1.55,
        handletextpad=0.38,
        borderaxespad=0.0,
        frameon=False,
    )
    add_panel_label(ax_b, "b", x=-0.14, y=1.08)

    save_figure_bundle(fig, HERE / "fig4_3_exact_rect_and_acquisition")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Render pure symbolic Chapter 4 figures.")
    parser.add_argument(
        "--only",
        choices=("all", "fig4_1", "fig4_2", "fig4_3"),
        default="all",
        help="Render only the selected figure (default: all).",
    )
    args = parser.parse_args()
    if args.only in ("all", "fig4_1"):
        plot_fig4_1()
    if args.only in ("all", "fig4_2"):
        plot_fig4_2()
    if args.only in ("all", "fig4_3"):
        plot_fig4_3()
    print(f"Generated symbolic ({args.only}) in:", HERE)
