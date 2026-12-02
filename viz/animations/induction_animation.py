"""Mıknatıs–halka indüksiyon animasyonu — 11.2.4.7, 11.2.4.8"""
from __future__ import annotations

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from viz.animations._common import add_play_controls
from viz.style import PALETTE, apply_layout


def _magnet_polygons(zc: float, half_len: float, half_w: float):
    """Düşey mıknatıs: üst yarı N (kırmızı), alt yarı S (mavi). Birim: cm."""
    n = ([-half_w, half_w, half_w, -half_w, -half_w], [zc, zc, zc + half_len, zc + half_len, zc])
    s = ([-half_w, half_w, half_w, -half_w, -half_w], [zc - half_len, zc - half_len, zc, zc, zc - half_len])
    return n, s


def magnet_through_loop_figure(t, z, phi, emf, loop_radius: float, n_frames: int = 60) -> go.Figure:
    """Üst: geometri (mıknatıs düşer, halka z=0'da). Alt: Φ(t) ve ε(t); işaretçiler kareyle birlikte hareket eder."""
    t = np.asarray(t)
    z_cm = np.asarray(z) * 100
    r_cm = loop_radius * 100
    half_len, half_w = 1.5, 0.8
    fig = make_subplots(rows=3, cols=1, row_heights=[0.42, 0.29, 0.29], vertical_spacing=0.09,
                        subplot_titles=("Mıknatıs ve halka", "Manyetik akı Φ(t) (µWb)", "İndüksiyon EMK ε(t) (mV)"))
    # Halka (kesit): iki iletken nokta + çerçeve çizgisi
    fig.add_scatter(x=[-r_cm, r_cm], y=[0, 0], mode="lines+markers", line=dict(color=PALETTE["elektrik"], width=6),
                    marker=dict(size=14, color=PALETTE["elektrik"]), showlegend=False, hoverinfo="skip",
                    row=1, col=1)
    n_poly, s_poly = _magnet_polygons(z_cm[0], half_len, half_w)
    fig.add_scatter(x=n_poly[0], y=n_poly[1], fill="toself", mode="lines", fillcolor=PALETTE["pozitif"],
                    line=dict(color="black"), showlegend=False, hoverinfo="skip", row=1, col=1)
    fig.add_scatter(x=s_poly[0], y=s_poly[1], fill="toself", mode="lines", fillcolor=PALETTE["negatif"],
                    line=dict(color="black"), showlegend=False, hoverinfo="skip", row=1, col=1)
    fig.add_scatter(x=t, y=np.asarray(phi) * 1e6, mode="lines", line=dict(color=PALETTE["akı"], width=3),
                    showlegend=False, row=2, col=1)
    fig.add_scatter(x=t, y=np.asarray(emf) * 1e3, mode="lines", line=dict(color=PALETTE["emk"], width=3),
                    showlegend=False, row=3, col=1)
    mk = dict(size=12, color=PALETTE["akim"], line=dict(width=2, color="white"))
    fig.add_scatter(x=[t[0]], y=[phi[0] * 1e6], mode="markers", marker=mk, showlegend=False, row=2, col=1)
    fig.add_scatter(x=[t[0]], y=[emf[0] * 1e3], mode="markers", marker=mk, showlegend=False, row=3, col=1)
    # veri izleri: 0 halka, 1 N, 2 S, 3 Φ eğrisi, 4 ε eğrisi, 5 Φ işaretçisi, 6 ε işaretçisi
    idx = np.linspace(0, len(t) - 1, n_frames).astype(int)
    frames = []
    for k, i in enumerate(idx):
        n_poly, s_poly = _magnet_polygons(z_cm[i], half_len, half_w)
        frames.append(go.Frame(name=str(k), traces=[1, 2, 5, 6], data=[
            go.Scatter(x=n_poly[0], y=n_poly[1]), go.Scatter(x=s_poly[0], y=s_poly[1]),
            go.Scatter(x=[t[i]], y=[phi[i] * 1e6]), go.Scatter(x=[t[i]], y=[emf[i] * 1e3])]))
    fig.frames = frames
    span = max(abs(z_cm.max()), abs(z_cm.min())) + half_len + 1
    fig.update_xaxes(range=[-6, 6], visible=False, row=1, col=1)
    fig.update_yaxes(range=[-span, span], title_text="z (cm)", row=1, col=1)
    fig.update_xaxes(title_text="Zaman (s)", row=3, col=1)
    apply_layout(fig, "", height=680)
    fig.update_layout(margin=dict(l=55, r=20, t=40, b=110))
    return add_play_controls(fig, frame_ms=60)
