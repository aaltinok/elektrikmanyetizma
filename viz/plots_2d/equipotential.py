"""Eşpotansiyel harita ve potansiyel profili — 11.2.2.1, 11.2.2.3"""
from __future__ import annotations

from collections.abc import Sequence

import numpy as np
import plotly.graph_objects as go
from matplotlib.figure import Figure

from physics.fields.electric_field import field_vector
from physics.fields.potential import potential_grid
from viz.style import PALETTE, apply_layout, draw_charge, new_mpl_figure

Charge = tuple[float, float, float]


def equipotential_figure(charges: Sequence[Charge], extent: float = 2.0, n_levels: int = 15,
                         show_field: bool = True) -> Figure:
    """Eşpotansiyel eğriler (tek çizgi) ve istenirse alan çizgileri."""
    fig = new_mpl_figure(6.2, 5.4)
    ax = fig.subplots()
    g = np.linspace(-extent, extent, 220)
    x, y = np.meshgrid(g, g)
    v = potential_grid(x, y, charges, min_r=0.05)
    if np.ptp(v) > 0:
        v_lim = np.percentile(np.abs(v), 90)
        v_clip = np.clip(v, -v_lim, v_lim)
        levels = np.linspace(-v_lim, v_lim, n_levels)
        cs = ax.contourf(x, y, v_clip, levels=levels, cmap="RdBu_r", alpha=0.55)
        ax.contour(x, y, v_clip, levels=levels, colors="k", linewidths=0.6)
        fig.colorbar(cs, ax=ax, label="V (volt)", shrink=0.8)
        if show_field:
            ex, ey = field_vector(x, y, charges, min_r=0.05)
            ax.streamplot(x, y, ex, ey, color="0.25", density=0.9, linewidth=0.7, arrowsize=0.9)
    for q, qx, qy in charges:
        draw_charge(ax, qx, qy, q, radius=0.06 * extent / 2)
    ax.set_xlim(-extent, extent)
    ax.set_ylim(-extent, extent)
    ax.set_aspect("equal")
    ax.set_xlabel("x (m)")
    ax.set_ylabel("y (m)")
    ax.set_title("Eşpotansiyel eğriler (alan çizgilerine diktir)")
    return fig


def potential_profile_figure(charges: Sequence[Charge], extent: float = 2.0, y0: float = 0.0) -> go.Figure:
    """x ekseni boyunca V(x) profili (y = y0)."""
    x = np.linspace(-extent, extent, 600)
    v = potential_grid(x, np.full_like(x, y0), charges, min_r=0.05)
    cap = np.percentile(np.abs(v), 97) * 1.5 if np.ptp(v) > 0 else 1.0
    fig = go.Figure(go.Scatter(x=x, y=np.clip(v, -cap, cap), mode="lines",
                               line=dict(color=PALETTE["elektrik"], width=3), name="V(x)"))
    for q, qx, _ in charges:
        fig.add_vline(x=qx, line=dict(color=PALETTE["pozitif"] if q > 0 else PALETTE["negatif"], dash="dot"))
    return apply_layout(fig, "Potansiyel profili", "x (m)", "V (volt)", height=340)


def potential_surface_figure(charges: Sequence[Charge], extent: float = 2.0, n: int = 90) -> go.Figure:
    """V(x, y) yüzeyi (3B): pozitif yük tepe, negatif yük çukur. Tabana eşpotansiyel eğriler yansıtılır."""
    g = np.linspace(-extent, extent, n)
    x, y = np.meshgrid(g, g)
    v = potential_grid(x, y, charges, min_r=0.08)
    lim = float(np.percentile(np.abs(v), 92)) if np.ptp(v) > 0 else 1.0
    v = np.clip(v, -lim, lim) / 1e3
    fig = go.Figure(go.Surface(
        x=g, y=g, z=v, colorscale="RdBu_r", cmin=-lim / 1e3, cmax=lim / 1e3, showscale=True,
        colorbar=dict(title="V (kV)", len=0.7),
        contours=dict(z=dict(show=True, usecolormap=True, project_z=True, highlightcolor="white"))))
    fig.update_layout(scene=dict(xaxis_title="x (m)", yaxis_title="y (m)", zaxis_title="V (kV)",
                                 camera=dict(eye=dict(x=1.5, y=-1.6, z=0.9))),
                      height=520, margin=dict(l=0, r=0, t=30, b=0), title=dict(text="Potansiyel yüzeyi", x=0.02))
    return fig
