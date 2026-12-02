"""V–I grafiği (Ohm Yasası) — 10.1.2.1"""
from __future__ import annotations

import plotly.graph_objects as go

from physics.circuits.ohm import vi_curve
from viz.style import PALETTE, SERIES, apply_layout


def vi_figure(resistors: dict[str, float], v_max: float, point: tuple[float, float] | None = None) -> go.Figure:
    """Her direnç için bir doğru; ``point`` = (V, I) ölçüm noktası."""
    fig = go.Figure()
    for k, (label, r) in enumerate(resistors.items()):
        v, i = vi_curve(r, v_max)
        fig.add_scatter(x=v, y=i, mode="lines", name=f"{label} = {r:g} Ω",
                        line=dict(color=SERIES[k % len(SERIES)], width=3),
                        hovertemplate="V=%{x:.2f} V<br>I=%{y:.3f} A<extra></extra>")
    if point is not None:
        fig.add_scatter(x=[point[0]], y=[point[1]], mode="markers", name="Ölçüm",
                        marker=dict(size=13, color=PALETTE["pozitif"], line=dict(width=2, color="white")))
    return apply_layout(fig, "Gerilim–akım grafiği", "Gerilim V (V)", "Akım I (A)")
