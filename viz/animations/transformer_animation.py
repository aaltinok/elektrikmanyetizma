"""Transformatör animasyonu: çekirdekte değişen akı, birincil ve ikincil gerilim — 11.2.6.1"""
from __future__ import annotations

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from viz.animations._common import add_play_controls
from viz.style import PALETTE, apply_layout


def _coil(x: float, y0: float, y1: float, loops: int, amp: float = 0.22):
    """Dikey bobin (sinüs biçimli sargı çizgisi)."""
    y = np.linspace(y0, y1, loops * 24)
    return x + amp * np.sin(2 * np.pi * loops * (y - y0) / (y1 - y0)), y


def transformer_figure(v_peak: float, n_primary: int, n_secondary: int, freq: float = 50.0, n_frames: int = 72,
                       periods: float = 2.0) -> go.Figure:
    """Üstte demir çekirdekli şema (akı işaretçileri), altta v_p(t) ve v_s(t).

    v_p = V sin ωt ise Φ ∝ −cos ωt: akı gerilimden 90° geridedir. İdeal: v_s = v_p · N_s/N_p.
    """
    omega = 2 * np.pi * freq
    ratio = n_secondary / n_primary
    t = np.linspace(0, periods / freq, 400)
    vp = v_peak * np.sin(omega * t)
    vs = ratio * vp
    fig = make_subplots(rows=2, cols=1, row_heights=[0.6, 0.4], vertical_spacing=0.12,
                        specs=[[{}], [{"secondary_y": True}]],
                        subplot_titles=("Demir çekirdek ve bobinler (renk/boyut: akı Φ)", "Gerilimler"))
    fig.add_scatter(x=[0, 4, 4, 0, 0, None, 1, 3, 3, 1, 1], y=[0, 0, 3, 3, 0, None, 0.8, 0.8, 2.2, 2.2, 0.8],
                    mode="lines", line=dict(color="#888888", width=6), hoverinfo="skip", showlegend=False, row=1, col=1)
    loops_p = int(np.clip(round(n_primary / 100), 2, 12))
    loops_s = int(np.clip(round(n_secondary / 100), 2, 12))
    xp, yp = _coil(0.5, 0.5, 2.5, loops_p)
    xs, ys = _coil(3.5, 0.5, 2.5, loops_s)
    fig.add_scatter(x=xp, y=yp, mode="lines", line=dict(color=PALETTE["elektrik"], width=3), hoverinfo="skip",
                    showlegend=False, row=1, col=1)
    fig.add_scatter(x=xs, y=ys, mode="lines", line=dict(color=PALETTE["negatif"], width=3), hoverinfo="skip",
                    showlegend=False, row=1, col=1)
    px = [2.0, 2.0, 0.5 + 0.0, 3.5]               # üst, alt, sol, sağ bacak (akı işaretçileri)
    py = [2.85, 0.15, 1.5, 1.5]
    phi0 = -np.cos(0.0)
    fig.add_scatter(x=px, y=py, mode="markers", showlegend=False, hoverinfo="skip",
                    marker=dict(size=[10 + 26 * abs(phi0)] * 4, color=[phi0] * 4, colorscale="RdBu", cmin=-1, cmax=1,
                                line=dict(width=2, color="white")), row=1, col=1)
    fig.add_annotation(x=0.0, y=3.3, text=f"N_p = {n_primary}", showarrow=False, xref="x", yref="y", font=dict(color=PALETTE["elektrik"]))
    fig.add_annotation(x=4.0, y=3.3, text=f"N_s = {n_secondary}", showarrow=False, xref="x", yref="y", font=dict(color=PALETTE["negatif"]))
    fig.add_scatter(x=t * 1e3, y=vp, mode="lines", line=dict(color=PALETTE["elektrik"], width=3), name="v_p", row=2, col=1)
    fig.add_scatter(x=t * 1e3, y=vs, mode="lines", line=dict(color=PALETTE["negatif"], width=3, dash="dash"), name="v_s",
                    row=2, col=1, secondary_y=True)
    mk = dict(size=11, line=dict(width=2, color="white"))
    fig.add_scatter(x=[0], y=[0], mode="markers", marker=dict(color=PALETTE["elektrik"], **mk), showlegend=False,
                    row=2, col=1)
    fig.add_scatter(x=[0], y=[0], mode="markers", marker=dict(color=PALETTE["negatif"], **mk), showlegend=False,
                    row=2, col=1, secondary_y=True)
    # veri izleri: 0 çekirdek, 1 birincil, 2 ikincil, 3 akı işaretçileri, 4 v_p, 5 v_s, 6 v_p işaretçisi, 7 v_s işaretçisi
    frames = []
    for k, idx in enumerate(np.linspace(0, len(t) - 1, n_frames).astype(int)):
        phi = -np.cos(omega * t[idx])
        frames.append(go.Frame(name=str(k), traces=[3, 6, 7], data=[
            go.Scatter(x=px, y=py, marker=dict(size=[10 + 26 * abs(phi)] * 4, color=[phi] * 4, colorscale="RdBu",
                                               cmin=-1, cmax=1, line=dict(width=2, color="white"))),
            go.Scatter(x=[t[idx] * 1e3], y=[vp[idx]]), go.Scatter(x=[t[idx] * 1e3], y=[vs[idx]])]))
    fig.frames = frames
    fig.update_xaxes(range=[-0.5, 4.5], visible=False, row=1, col=1)
    fig.update_yaxes(range=[-0.3, 3.6], visible=False, scaleanchor="x", row=1, col=1)
    fig.update_xaxes(title_text="Zaman (ms)", row=2, col=1)
    fig.update_yaxes(title_text="v_p (V)", row=2, col=1, secondary_y=False)
    fig.update_yaxes(title_text="v_s (V)", row=2, col=1, secondary_y=True)
    apply_layout(fig, "", height=820)
    return add_play_controls(fig, frame_ms=55)
