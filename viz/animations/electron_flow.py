"""Elektron akışı animasyonu — 10.1.1.1, 10.1.2.1"""
from __future__ import annotations

import numpy as np
import plotly.graph_objects as go

from viz.animations._common import add_play_controls
from viz.style import PALETTE, apply_layout

_W, _H = 4.0, 2.0  # dikdörtgen devre boyutları


def _perimeter_xy(s: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """s ∈ [0,1) için dikdörtgen çevre üzerindeki (x, y) konumları."""
    per = 2 * (_W + _H)
    d = (np.asarray(s) % 1.0) * per
    x = np.empty_like(d)
    y = np.empty_like(d)
    for k, v in enumerate(d):
        if v < _W:
            x[k], y[k] = v, 0.0
        elif v < _W + _H:
            x[k], y[k] = _W, v - _W
        elif v < 2 * _W + _H:
            x[k], y[k] = _W - (v - _W - _H), _H
        else:
            x[k], y[k] = 0.0, _H - (v - 2 * _W - _H)
    return x, y


def electron_flow_figure(relative_current: float, n_electrons: int = 24, n_frames: int = 40) -> go.Figure:
    """Elektronların devredeki sürüklenmesi; 0 ≤ relative_current ≤ 1 hızı belirler.

    Elektronlar eşit aralıklı olduğundan toplam kayma, aralığın tam katı seçilir; böylece
    döngü kesintisiz tekrarlanır. Elektronlar (−) yük taşıdığı için geleneksel akımın (saat yönü)
    tersine, yani saat yönünün tersine hareket eder.
    """
    rel = float(np.clip(relative_current, 0.0, 1.0))
    spacing = 1.0 / n_electrons
    cycles = int(round(rel * 6))               # tur başına en fazla 6 aralık
    s0 = np.arange(n_electrons) * spacing
    loop_x = [0, _W, _W, 0, 0]
    loop_y = [0, 0, _H, _H, 0]
    fig = go.Figure()
    fig.add_scatter(x=loop_x, y=loop_y, mode="lines", line=dict(color=PALETTE["notr"], width=6),
                    hoverinfo="skip", showlegend=False)
    x0, y0 = _perimeter_xy(s0)
    fig.add_scatter(x=x0, y=y0, mode="markers", marker=dict(size=11, color=PALETTE["negatif"],
                    line=dict(width=1, color="white")), name="Elektron (−)", hoverinfo="skip")
    frames = []
    for k in range(n_frames):
        shift = cycles * spacing * k / n_frames   # çevre boyunca saat yönünün tersi
        x, y = _perimeter_xy(s0 + shift)
        frames.append(go.Frame(data=[go.Scatter(x=x, y=y)], traces=[1], name=str(k)))
    fig.frames = frames
    # Geleneksel akım yönü: üst kenarda soldan sağa (saat yönü)
    fig.add_annotation(x=_W * 0.5, y=_H + 0.35, text="Geleneksel akım yönü →", showarrow=False,
                       font=dict(color=PALETTE["akim"]))
    fig.update_xaxes(visible=False, range=[-0.6, _W + 0.6], scaleanchor="y")
    fig.update_yaxes(visible=False, range=[-0.6, _H + 0.8])
    apply_layout(fig, "", height=300)
    return add_play_controls(fig, frame_ms=60, with_slider=False)


def electron_flow_compare_figure(rel_a: float, rel_b: float, labels: tuple[str, str] = ("A", "B"),
                                 n_electrons: int = 20, n_frames: int = 40) -> go.Figure:
    """İki devredeki elektron akışını aynı anda, yan yana oynatır (0 ≤ bağıl akım ≤ 1)."""
    from plotly.subplots import make_subplots

    spacing = 1.0 / n_electrons
    s0 = np.arange(n_electrons) * spacing
    cycles = [int(round(float(np.clip(r, 0.0, 1.0)) * 6)) for r in (rel_a, rel_b)]
    fig = make_subplots(rows=1, cols=2, subplot_titles=labels, horizontal_spacing=0.08)
    for col, cyc in enumerate(cycles, start=1):
        fig.add_scatter(x=[0, _W, _W, 0, 0], y=[0, 0, _H, _H, 0], mode="lines", line=dict(color=PALETTE["notr"], width=6),
                        hoverinfo="skip", showlegend=False, row=1, col=col)
        x0, y0 = _perimeter_xy(s0)
        fig.add_scatter(x=x0, y=y0, mode="markers", marker=dict(size=9, color=PALETTE["negatif"],
                        line=dict(width=1, color="white")), hoverinfo="skip", showlegend=False, row=1, col=col)
        fig.update_xaxes(visible=False, range=[-0.5, _W + 0.5], row=1, col=col)
        fig.update_yaxes(visible=False, range=[-0.5, _H + 0.5], row=1, col=col)
    frames = []
    for k in range(n_frames):
        data = []
        for cyc in cycles:
            x, y = _perimeter_xy(s0 + cyc * spacing * k / n_frames)
            data.append(go.Scatter(x=x, y=y))
        frames.append(go.Frame(data=data, traces=[1, 3], name=str(k)))
    fig.frames = frames
    apply_layout(fig, "", height=300)
    return add_play_controls(fig, frame_ms=60, with_slider=False)
