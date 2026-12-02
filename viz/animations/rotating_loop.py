"""Düzgün alanda dönen çerçeve: akı ve EMK animasyonu — 11.2.4.6, 11.2.4.11"""
from __future__ import annotations

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from viz.animations._common import add_play_controls
from viz.style import PALETTE, apply_layout


def rotating_loop_figure(turns: int, b: float, area: float, freq: float, n_frames: int = 72,
                         periods: float = 2.0) -> go.Figure:
    """Üstten görünüş: B → yönünde; çerçeve düzlemi bir doğru, normal ok olarak çizilir.

    Φ(t) = B A cos(ωt), ε(t) = N B A ω sin(ωt). Alt grafikte işaretçiler kareyle birlikte ilerler.
    """
    omega = 2 * np.pi * freq
    t = np.linspace(0, periods / freq, 400)
    phi = b * area * np.cos(omega * t) * 1e3           # mWb (tek sarım)
    emf = turns * b * area * omega * np.sin(omega * t)  # V
    fig = make_subplots(rows=3, cols=1, row_heights=[0.4, 0.3, 0.3], vertical_spacing=0.09,
                        subplot_titles=("Üstten görünüş (B → yönünde)", "Akı Φ(t) (mWb, tek sarım)", "EMK ε(t) (V)"))
    bx, by = [], []
    for y in np.linspace(-1.2, 1.2, 7):
        bx += [-1.6, 1.6, None]
        by += [y, y, None]
    fig.add_scatter(x=bx, y=by, mode="lines", line=dict(color="#9ecae1", width=2), hoverinfo="skip",
                    showlegend=False, row=1, col=1)
    fig.add_annotation(x=1.55, y=1.35, text="B →", showarrow=False, font=dict(color=PALETTE["manyetik"], size=15),
                       xref="x", yref="y")

    def geometry(theta):
        loop = go.Scatter(x=[1.0 * np.sin(theta), -1.0 * np.sin(theta)], y=[-1.0 * np.cos(theta), 1.0 * np.cos(theta)])
        normal = go.Scatter(x=[0, 0.8 * np.cos(theta)], y=[0, 0.8 * np.sin(theta)])
        return loop, normal

    loop0, normal0 = geometry(0.0)
    fig.add_scatter(x=loop0.x, y=loop0.y, mode="lines+markers", line=dict(color=PALETTE["elektrik"], width=8),
                    marker=dict(size=12, color=PALETTE["elektrik"]), showlegend=False, hoverinfo="skip", row=1, col=1)
    fig.add_scatter(x=normal0.x, y=normal0.y, mode="lines+markers", line=dict(color=PALETTE["akim"], width=3),
                    marker=dict(size=[0, 10], symbol="triangle-up", color=PALETTE["akim"]), showlegend=False,
                    hoverinfo="skip", row=1, col=1)
    fig.add_scatter(x=t, y=phi, mode="lines", line=dict(color=PALETTE["akı"], width=3), showlegend=False, row=2, col=1)
    fig.add_scatter(x=t, y=emf, mode="lines", line=dict(color=PALETTE["emk"], width=3), showlegend=False, row=3, col=1)
    mk = dict(size=12, color=PALETTE["akim"], line=dict(width=2, color="white"))
    fig.add_scatter(x=[t[0]], y=[phi[0]], mode="markers", marker=mk, showlegend=False, row=2, col=1)
    fig.add_scatter(x=[t[0]], y=[emf[0]], mode="markers", marker=mk, showlegend=False, row=3, col=1)
    frames = []
    for k, i in enumerate(np.linspace(0, len(t) - 1, n_frames).astype(int)):
        loop, normal = geometry(omega * t[i])
        frames.append(go.Frame(name=str(k), traces=[1, 2, 5, 6],
                               data=[loop, normal, go.Scatter(x=[t[i]], y=[phi[i]]), go.Scatter(x=[t[i]], y=[emf[i]])]))
    fig.frames = frames
    fig.update_xaxes(range=[-1.7, 1.7], visible=False, row=1, col=1)
    fig.update_yaxes(range=[-1.5, 1.5], visible=False, scaleanchor="x", row=1, col=1)
    fig.update_xaxes(title_text="Zaman (s)", row=3, col=1)
    apply_layout(fig, "", height=700)
    fig.update_layout(margin=dict(l=55, r=20, t=40, b=110))
    return add_play_controls(fig, frame_ms=55)
