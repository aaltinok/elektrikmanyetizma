"""Akı–zaman ve üçlü (konum–akı–EMK) grafik — 11.2.4.6–11.2.4.8"""
from __future__ import annotations

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from viz.style import PALETTE, apply_layout


def flux_angle_figure(theta_deg, flux, current_theta: float | None = None) -> go.Figure:
    """Φ(θ) eğrisi; ``current_theta`` seçili açıyı işaretler."""
    fig = go.Figure(go.Scatter(x=theta_deg, y=flux, mode="lines", name="Φ(θ)",
                               line=dict(color=PALETTE["akı"], width=3)))
    fig.add_hline(y=0, line=dict(color=PALETTE["notr"], width=1))
    if current_theta is not None:
        phi = float(np.interp(current_theta, theta_deg, flux))
        fig.add_scatter(x=[current_theta], y=[phi], mode="markers", name="Seçili",
                        marker=dict(size=13, color=PALETTE["pozitif"], line=dict(width=2, color="white")))
    fig.update_xaxes(tickvals=[0, 90, 180, 270, 360])
    return apply_layout(fig, "Manyetik akı – açı", "θ (derece)", "Φ (Wb)", height=340)


def flux_emf_figure(t, z, phi, emf, t_now: float | None = None) -> go.Figure:
    """Üç grafik aynı zaman ekseninde: konum z(t), akı Φ(t) ve EMK ε(t)."""
    t = np.asarray(t, dtype=float)
    fig = make_subplots(rows=3, cols=1, shared_xaxes=True, vertical_spacing=0.07,
                        subplot_titles=("Mıknatısın konumu z(t)", "Manyetik akı Φ(t)", "İndüksiyon EMK ε(t)"))
    fig.add_scatter(x=t, y=np.asarray(z) * 100, mode="lines", line=dict(color=PALETTE["notr"], width=3),
                    showlegend=False, row=1, col=1)
    fig.add_scatter(x=t, y=np.asarray(phi) * 1e6, mode="lines", line=dict(color=PALETTE["akı"], width=3),
                    showlegend=False, row=2, col=1)
    fig.add_scatter(x=t, y=np.asarray(emf) * 1e3, mode="lines", line=dict(color=PALETTE["emk"], width=3),
                    showlegend=False, row=3, col=1)
    fig.update_yaxes(title_text="z (cm)", row=1, col=1)
    fig.update_yaxes(title_text="Φ (µWb)", row=2, col=1)
    fig.update_yaxes(title_text="ε (mV)", row=3, col=1)
    fig.update_xaxes(title_text="Zaman (s)", row=3, col=1)
    if t_now is not None:
        for r in (1, 2, 3):
            fig.add_vline(x=t_now, line=dict(color=PALETTE["akim"], dash="dot"), row=r, col=1)
    return apply_layout(fig, "", height=620)
