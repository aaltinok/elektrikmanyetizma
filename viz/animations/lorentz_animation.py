"""Lorentz yörüngesi animasyonu — 11.2.4.5, 11.2.4.10"""
from __future__ import annotations

import numpy as np
import plotly.graph_objects as go

from viz.animations._common import add_play_controls
from viz.style import PALETTE, apply_layout


def lorentz_figure(positions: np.ndarray, charge_sign: float, max_points: int = 160, n_frames: int = 60,
                   unit_scale: float = 1.0, unit: str = "m") -> go.Figure:
    """xy düzlemindeki yörünge (B, sayfaya dik) ve hareket eden parçacık."""
    step = max(1, len(positions) // max_points)
    p = positions[::step] * unit_scale
    x, y = p[:, 0], p[:, 1]
    idx = np.linspace(0, len(p) - 1, n_frames).astype(int)
    color = PALETTE["pozitif"] if charge_sign > 0 else PALETTE["negatif"]
    fig = go.Figure()
    fig.add_scatter(x=x, y=y, mode="lines", line=dict(color=PALETTE["notr"], width=2, dash="dot"),
                    name="Yörünge", hoverinfo="skip")
    fig.add_scatter(x=[x[0]], y=[y[0]], mode="lines", line=dict(color=color, width=4), name="İz", hoverinfo="skip")
    fig.add_scatter(x=[x[0]], y=[y[0]], mode="markers", marker=dict(size=16, color=color,
                    line=dict(width=2, color="white")), name="Parçacık")
    fig.frames = [go.Frame(name=str(k), traces=[1, 2], data=[go.Scatter(x=x[: i + 1], y=y[: i + 1]),
                                                            go.Scatter(x=[x[i]], y=[y[i]])])
                  for k, i in enumerate(idx)]
    pad = 0.1 * max(np.ptp(x), np.ptp(y), 1e-12)
    cx, cy = (x.max() + x.min()) / 2, (y.max() + y.min()) / 2
    half = max(np.ptp(x), np.ptp(y)) / 2 + pad
    fig.update_xaxes(range=[cx - half, cx + half], title_text=f"x ({unit})", scaleanchor="y")
    fig.update_yaxes(range=[cy - half, cy + half], title_text=f"y ({unit})")
    apply_layout(fig, "Parçacık yörüngesi (B alanı sayfaya dik)", height=440)
    return add_play_controls(fig, frame_ms=45)


def helix_3d_figure(positions: np.ndarray, charge_sign: float, unit_scale: float = 100.0, unit: str = "cm") -> go.Figure:
    """B (z ekseni) boyunca v∥ bileşeni olan parçacığın sarmal yörüngesi (3B)."""
    p = positions * unit_scale
    color = PALETTE["pozitif"] if charge_sign > 0 else PALETTE["negatif"]
    z_top = float(p[:, 2].max())
    fig = go.Figure()
    fig.add_scatter3d(x=p[:, 0], y=p[:, 1], z=p[:, 2], mode="lines", line=dict(color=p[:, 2], colorscale="Viridis", width=6),
                      name="Yörünge")
    fig.add_scatter3d(x=[p[0, 0]], y=[p[0, 1]], z=[p[0, 2]], mode="markers", marker=dict(size=6, color=color),
                      name="Başlangıç")
    cx, cy = float(p[:, 0].mean()), float(p[:, 1].mean())
    fig.add_scatter3d(x=[cx, cx], y=[cy, cy], z=[0, max(z_top, 1e-9) * 1.1], mode="lines+text",
                      line=dict(color=PALETTE["manyetik"], width=4, dash="dash"), text=["", "B"], name="B yönü")
    fig.update_layout(scene=dict(xaxis_title=f"x ({unit})", yaxis_title=f"y ({unit})", zaxis_title=f"z ({unit})",
                                 aspectmode="cube", camera=dict(eye=dict(x=1.7, y=1.5, z=0.8))),
                      height=500, margin=dict(l=0, r=0, t=30, b=0), title=dict(text="Sarmal (helis) yörünge", x=0.02),
                      legend=dict(orientation="h"))
    return fig


def lorentz_compare_figure(paths: list[np.ndarray], labels: list[str], colors: list[str], unit_scale: float = 100.0,
                           unit: str = "cm", n_frames: int = 70) -> go.Figure:
    """Aynı alanda farklı parçacıkların/hızların yörüngeleri AYNI fiziksel zaman çizgisinde oynatılır.

    Tüm diziler aynı zaman adımıyla örneklenmiş olmalıdır (aynı uzunlukta).
    """
    if not paths or len({len(p) for p in paths}) != 1:
        raise ValueError("Yörünge dizileri aynı uzunlukta ve boş olmayan olmalıdır.")
    pts = [p[:, :2] * unit_scale for p in paths]
    fig = go.Figure()
    for xy, name, color in zip(pts, labels, colors):
        fig.add_scatter(x=[xy[0, 0]], y=[xy[0, 1]], mode="lines", line=dict(color=color, width=3), name=name, hoverinfo="skip")
        fig.add_scatter(x=[xy[0, 0]], y=[xy[0, 1]], mode="markers", marker=dict(size=14, color=color,
                        line=dict(width=2, color="white")), showlegend=False, hoverinfo="skip")
    idx = np.linspace(0, len(pts[0]) - 1, n_frames).astype(int)
    frames = []
    for k, i in enumerate(idx):
        data = []
        for xy in pts:
            data += [go.Scatter(x=xy[: i + 1, 0], y=xy[: i + 1, 1]), go.Scatter(x=[xy[i, 0]], y=[xy[i, 1]])]
        frames.append(go.Frame(name=str(k), traces=list(range(2 * len(pts))), data=data))
    fig.frames = frames
    allxy = np.vstack(pts)
    half = max(np.ptp(allxy[:, 0]), np.ptp(allxy[:, 1])) / 2 * 1.1
    cx, cy = (allxy[:, 0].max() + allxy[:, 0].min()) / 2, (allxy[:, 1].max() + allxy[:, 1].min()) / 2
    fig.update_xaxes(range=[cx - half, cx + half], title_text=f"x ({unit})", scaleanchor="y")
    fig.update_yaxes(range=[cy - half, cy + half], title_text=f"y ({unit})")
    apply_layout(fig, "Aynı zaman çizgisinde karşılaştırma", height=480)
    return add_play_controls(fig, frame_ms=45)
