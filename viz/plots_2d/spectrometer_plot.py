"""Kütle spektrometresi şeması — 11.2.4.10"""
from __future__ import annotations

import numpy as np
import plotly.graph_objects as go

from viz.style import PALETTE, SERIES, apply_layout


def spectrometer_figure(radii_m: dict[str, float]) -> go.Figure:
    """Yarım çember yörüngeler ve dedektör çarpma noktaları (birimler: cm)."""
    fig = go.Figure()
    phi = np.linspace(0, np.pi, 120)
    r_max = max(radii_m.values()) * 100
    fig.add_scatter(x=[-0.15 * r_max, 2.3 * r_max], y=[0, 0], mode="lines", line=dict(color="black", width=6),
                    name="Dedektör", hoverinfo="skip")
    for k, (name, r) in enumerate(radii_m.items()):
        rc = r * 100
        fig.add_scatter(x=rc - rc * np.cos(phi), y=rc * np.sin(phi), mode="lines", name=name,
                        line=dict(color=SERIES[k % len(SERIES)], width=3))
        fig.add_scatter(x=[2 * rc], y=[0], mode="markers+text", text=[f"{2 * rc:.2f} cm"], textposition="bottom center",
                        marker=dict(size=11, color=SERIES[k % len(SERIES)]), showlegend=False)
    fig.add_scatter(x=[0], y=[0], mode="markers+text", text=["Giriş"], textposition="top left",
                    marker=dict(size=10, color=PALETTE["notr"]), showlegend=False)
    fig.update_xaxes(title_text="x (cm)", scaleanchor="y", range=[-0.3 * r_max, 2.4 * r_max])
    fig.update_yaxes(title_text="y (cm)", range=[-0.6 * r_max, 1.25 * r_max])
    fig.add_annotation(x=1.6 * r_max, y=1.1 * r_max, text="B: sayfaya doğru (⊗)", showarrow=False)
    return apply_layout(fig, "İyonlar kütleye göre ayrışır", height=400)
