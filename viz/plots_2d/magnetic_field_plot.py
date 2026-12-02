"""Manyetik alan çizgileri: mıknatıs, tel, pusula — 10.1.3.1, 10.1.4.1, 11.2.4.x"""
from __future__ import annotations

from collections.abc import Sequence

import numpy as np
from matplotlib.figure import Figure
from matplotlib.patches import Circle, Polygon

from physics.magnetism_10.magnets import dipole_field
from physics.magnetism_10.wire_field import field_grid
from viz.style import PALETTE, new_mpl_figure


def bar_magnet_figure(angle_deg: float = 0.0, show_compass: bool = True, extent: float = 3.0) -> Figure:
    """Çubuk mıknatıs alan çizgileri; kuzey (kırmızı) ve güney (mavi) kutuplar."""
    fig = new_mpl_figure(6.2, 5.0)
    ax = fig.subplots()
    g = np.linspace(-extent, extent, 200)
    x, y = np.meshgrid(g, g)
    bx, by = dipole_field(x, y, angle_deg)
    mag = np.hypot(bx, by)
    ax.streamplot(x, y, bx, by, color=np.log10(mag + 1e-9), cmap="Greens", density=1.6,
                  linewidth=1.2, arrowsize=1.1)
    th = np.radians(angle_deg)
    u = np.array([np.cos(th), np.sin(th)])
    n_vec = np.array([-u[1], u[0]])
    half, w = 0.45, 0.16
    for sign, color, label in ((+1, PALETTE["pozitif"], "N"), (-1, PALETTE["negatif"], "S")):
        c = sign * u * half / 2
        corners = [c + a * u * half / 2 + b * n_vec * w for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        ax.add_patch(_polygon(corners, color))
        ax.text(*c, label, color="white", ha="center", va="center", fontweight="bold", zorder=6)
    if show_compass:
        gc = np.linspace(-extent * 0.8, extent * 0.8, 9)
        cx, cy = np.meshgrid(gc, gc)
        keep = np.hypot(cx, cy) > 0.9
        bxc, byc = dipole_field(cx[keep], cy[keep], angle_deg)
        norm = np.hypot(bxc, byc)
        ax.quiver(cx[keep], cy[keep], bxc / norm, byc / norm, color="k", pivot="mid",
                  scale=24, width=0.006, headwidth=4, zorder=4)
    ax.set_xlim(-extent, extent)
    ax.set_ylim(-extent, extent)
    ax.set_aspect("equal")
    ax.set_title("Çubuk mıknatısın manyetik alanı (oklar: pusula iğnesi)")
    return fig


def _polygon(corners, color) -> Polygon:
    """Mıknatıs kutbu için dolu çokgen yama."""
    return Polygon(np.array(corners), closed=True, facecolor=color, edgecolor="k", zorder=5)


def wires_figure(wires: Sequence[tuple[float, float, float]], extent: float = 0.3) -> Figure:
    """Sayfaya dik tellerin alan çizgileri. I>0: ⊙ (dışarı), I<0: ⊗ (içeri)."""
    fig = new_mpl_figure(6.2, 5.2)
    ax = fig.subplots()
    g = np.linspace(-extent, extent, 160)
    x, y = np.meshgrid(g, g)
    bx, by = field_grid(x, y, wires, min_r=extent / 40)
    mag = np.hypot(bx, by)
    if mag.max() > 0:
        ax.streamplot(x, y, bx, by, color=np.log10(mag + 1e-12), cmap="Greens", density=1.6,
                      linewidth=1.2, arrowsize=1.1)
    for x0, y0, cur in wires:
        ax.add_patch(Circle((x0, y0), extent * 0.04, facecolor="white", edgecolor="k", lw=1.8, zorder=5))
        ax.text(x0, y0, "•" if cur > 0 else "×", ha="center", va="center", fontsize=13,
                fontweight="bold", zorder=6)
    ax.set_xlim(-extent, extent)
    ax.set_ylim(-extent, extent)
    ax.set_aspect("equal")
    ax.set_xlabel("x (m)")
    ax.set_ylabel("y (m)")
    ax.set_title("Akım geçen tellerin manyetik alanı")
    return fig


def compass_deflection_figure(deflection_deg: float) -> Figure:
    """Dünya alanı ve tel alanının bileşkesi doğrultusunda sapan pusula iğnesi."""
    fig = new_mpl_figure(4.2, 4.2)
    ax = fig.subplots()
    ax.add_patch(Circle((0, 0), 1.0, facecolor="white", edgecolor="k", lw=2))
    for ang, lab in ((90, "K"), (0, "D"), (-90, "G"), (180, "B")):
        ax.text(1.15 * np.cos(np.radians(ang)), 1.15 * np.sin(np.radians(ang)), lab, ha="center",
                va="center", fontweight="bold")
    th = np.radians(90 + deflection_deg)
    ax.annotate("", xy=(0.85 * np.cos(th), 0.85 * np.sin(th)), xytext=(0, 0),
                arrowprops=dict(arrowstyle="-|>", color=PALETTE["pozitif"], lw=3))
    ax.annotate("", xy=(-0.85 * np.cos(th), -0.85 * np.sin(th)), xytext=(0, 0),
                arrowprops=dict(arrowstyle="-|>", color=PALETTE["negatif"], lw=3))
    ax.set_xlim(-1.4, 1.4)
    ax.set_ylim(-1.4, 1.4)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(f"Pusula sapması ≈ {deflection_deg:.1f}°")
    return fig
