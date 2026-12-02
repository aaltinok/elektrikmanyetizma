"""Elektrik alan çizgileri — 11.2.1.2"""
from __future__ import annotations

from collections.abc import Sequence

import numpy as np
from matplotlib.figure import Figure

from physics.fields.electric_field import field_vector
from viz.style import PALETTE, draw_charge, new_mpl_figure

Charge = tuple[float, float, float]  # (q, x, y)


def field_lines_figure(charges: Sequence[Charge], extent: float = 2.0,
                       test_point: tuple[float, float] | None = None,
                       test_force: tuple[float, float] | None = None) -> Figure:
    """Akım çizgilerini (alan çizgilerini) ve isteğe bağlı deneme yükü kuvvetini çizer."""
    fig = new_mpl_figure(6.2, 5.4)
    ax = fig.subplots()
    ax.set_xlim(-extent, extent)
    ax.set_ylim(-extent, extent)
    ax.set_aspect("equal")
    ax.set_xlabel("x (m)")
    ax.set_ylabel("y (m)")
    if any(q != 0 for q, _, _ in charges):
        g = np.linspace(-extent, extent, 120)
        x, y = np.meshgrid(g, g)
        ex, ey = field_vector(x, y, charges, min_r=0.05)
        mag = np.hypot(ex, ey)
        color = np.log10(mag + 1e-9)
        strm = ax.streamplot(x, y, ex, ey, color=color, cmap="YlOrRd", density=1.5, linewidth=1.2,
                             arrowsize=1.2)
        fig.colorbar(strm.lines, ax=ax, label="log₁₀|E| (N/C)", shrink=0.8)
    for q, qx, qy in charges:
        draw_charge(ax, qx, qy, q, radius=0.06 * extent / 2)
    if test_point is not None:
        ax.plot(*test_point, marker="o", color=PALETTE["vurgu"], markersize=9, zorder=7)
        if test_force is not None and np.hypot(*test_force) > 0:
            f = np.asarray(test_force) / np.hypot(*test_force) * 0.3 * extent
            ax.annotate("", xy=(test_point[0] + f[0], test_point[1] + f[1]), xytext=test_point,
                        arrowprops=dict(arrowstyle="-|>", color="black", lw=2.5), zorder=8)
    ax.set_title("Elektrik alan çizgileri")
    return fig
