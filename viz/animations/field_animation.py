"""Düzgün alanda yüklü parçacık animasyonu — 11.2.3.3"""
from __future__ import annotations

import numpy as np
import plotly.graph_objects as go

from physics.fields.charged_particles import trajectory
from viz.animations._common import add_play_controls
from viz.style import PALETTE, apply_layout


def particle_in_plates_figure(q: float, mass: float, field: float, v0: float, plate_length: float,
                              gap: float, n_frames: int = 50) -> go.Figure:
    """Levhalar arasında parçacık yörüngesi; levhaya çarparsa orada durur.

    Alan +y yönündedir (üst levha −, alt levha +… yani alan alttan üste). Pozitif yük yukarı sapar.
    """
    _, x, y = trajectory(q, mass, field, v0, plate_length, n=400)
    hit = np.nonzero(np.abs(y) >= gap / 2)[0]
    end = int(hit[0]) if hit.size else len(x) - 1
    x, y = x[: end + 1], y[: end + 1]
    idx = np.linspace(0, end, n_frames).astype(int)
    fig = go.Figure()
    for yy, name, color in ((gap / 2, "Üst levha (−)", PALETTE["negatif"]),
                            (-gap / 2, "Alt levha (+)", PALETTE["pozitif"])):
        fig.add_scatter(x=[0, plate_length], y=[yy, yy], mode="lines", line=dict(color=color, width=8),
                        name=name, hoverinfo="skip")
    fig.add_scatter(x=x, y=y, mode="lines", line=dict(color=PALETTE["notr"], dash="dot", width=2),
                    name="Yörünge", hoverinfo="skip")
    marker_color = PALETTE["pozitif"] if q > 0 else PALETTE["negatif"]
    fig.add_scatter(x=[x[0]], y=[y[0]], mode="markers", marker=dict(size=16, color=marker_color,
                    line=dict(width=2, color="white")), name="Parçacık")
    particle_trace = len(fig.data) - 1
    fig.frames = [go.Frame(data=[go.Scatter(x=[x[i]], y=[y[i]])], traces=[particle_trace], name=str(k))
                  for k, i in enumerate(idx)]
    fig.update_xaxes(range=[-0.05 * plate_length, 1.05 * plate_length], title_text="x (m)")
    fig.update_yaxes(range=[-0.7 * gap, 0.7 * gap], title_text="y (m)")
    apply_layout(fig, "Düzgün elektrik alanda hareket", height=360)
    return add_play_controls(fig, frame_ms=50, slider_label="Kare")
