"""Fazör ve rezonans animasyonları — 11.2.5.1, 11.2.5.3, 11.2.5.4"""
from __future__ import annotations

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from physics.ac import rlc_ac
from viz.animations._common import add_play_controls
from viz.style import PALETTE, apply_layout


def phasor_wave_figure(v_amp: float, i_amp: float, phi_deg: float, freq: float, n_frames: int = 72,
                       periods: float = 2.0) -> go.Figure:
    """Dönen fazörler (sol) ve izdüşümlerinin çizdiği sinüs dalgaları (sağ). φ>0: akım gerilimden geri."""
    omega = 2 * np.pi * freq
    phi = np.radians(phi_deg)
    t = np.linspace(0, periods / freq, 400)
    v_t = v_amp * np.sin(omega * t)
    i_t = i_amp * np.sin(omega * t - phi)
    r_i = 0.7                                   # akım fazörü görsel uzunluğu (V'ye göre ölçekli)
    fig = make_subplots(rows=1, cols=2, column_widths=[0.4, 0.6], horizontal_spacing=0.1,
                        subplot_titles=("Fazör diyagramı", "Dalga biçimleri (izdüşümler)"))
    th = np.linspace(0, 2 * np.pi, 120)
    fig.add_scatter(x=np.cos(th), y=np.sin(th), mode="lines", line=dict(color="#cccccc", width=1), hoverinfo="skip",
                    showlegend=False, row=1, col=1)

    def arrows(angle_v: float):
        v = go.Scatter(x=[0, np.cos(angle_v)], y=[0, np.sin(angle_v)])
        i = go.Scatter(x=[0, r_i * np.cos(angle_v - phi)], y=[0, r_i * np.sin(angle_v - phi)])
        return v, i

    v0, i0 = arrows(0.0)
    fig.add_scatter(x=v0.x, y=v0.y, mode="lines+markers", line=dict(color=PALETTE["elektrik"], width=5),
                    marker=dict(size=[0, 12]), name="V", row=1, col=1)
    fig.add_scatter(x=i0.x, y=i0.y, mode="lines+markers", line=dict(color=PALETTE["akim"], width=5),
                    marker=dict(size=[0, 12]), name="I", row=1, col=1)
    fig.add_scatter(x=t * 1e3, y=v_t, mode="lines", line=dict(color=PALETTE["elektrik"], width=3), name="v(t)", row=1, col=2)
    fig.add_scatter(x=t * 1e3, y=i_t / i_amp * v_amp, mode="lines", line=dict(color=PALETTE["akim"], width=3, dash="dash"),
                    name="i(t) (ölçekli)", row=1, col=2)
    mk = dict(size=11, line=dict(width=2, color="white"))
    fig.add_scatter(x=[0], y=[0], mode="markers", marker=dict(color=PALETTE["elektrik"], **mk), showlegend=False, row=1, col=2)
    fig.add_scatter(x=[0], y=[-i_amp * np.sin(phi) / i_amp * v_amp], mode="markers",
                    marker=dict(color=PALETTE["akim"], **mk), showlegend=False, row=1, col=2)
    # veri izleri: 0 çember, 1 V fazörü, 2 I fazörü, 3 v(t), 4 i(t), 5 v işaretçisi, 6 i işaretçisi
    frames = []
    for k, idx in enumerate(np.linspace(0, len(t) - 1, n_frames).astype(int)):
        a = omega * t[idx]
        v_arrow, i_arrow = arrows(a)
        frames.append(go.Frame(name=str(k), traces=[1, 2, 5, 6], data=[
            v_arrow, i_arrow, go.Scatter(x=[t[idx] * 1e3], y=[v_t[idx]]),
            go.Scatter(x=[t[idx] * 1e3], y=[i_t[idx] / i_amp * v_amp])]))
    fig.frames = frames
    fig.update_xaxes(range=[-1.3, 1.3], scaleanchor="y", zeroline=True, row=1, col=1)
    fig.update_yaxes(range=[-1.3, 1.3], zeroline=True, row=1, col=1)
    fig.update_xaxes(title_text="Zaman (ms)", row=1, col=2)
    fig.update_yaxes(title_text="Gerilim (V)", row=1, col=2)
    apply_layout(fig, "", height=430)
    return add_play_controls(fig, frame_ms=55)


def resonance_sweep_figure(resistance: float, inductance: float, capacitance: float, v_amp: float,
                           f_min: float, f_max: float, n_frames: int = 60) -> go.Figure:
    """Frekans taranırken akım genliği tepesi (sol) ve fazör açısı (sağ). Rezonansta I en büyük, φ = 0."""
    f = np.linspace(f_min, f_max, 400)
    xl = 2 * np.pi * f * inductance
    xc = rlc_ac.capacitive_reactance(f, capacitance)
    z = rlc_ac.impedance(resistance, xl, xc)
    i_amp = v_amp / z
    phi = np.radians(rlc_ac.phase_angle_deg(resistance, xl, xc))
    f0 = rlc_ac.resonance_frequency(inductance, capacitance)
    fig = make_subplots(rows=1, cols=2, column_widths=[0.6, 0.4], horizontal_spacing=0.1,
                        subplot_titles=("Akım genliği – frekans", "Fazörler (V yatay)"))
    fig.add_scatter(x=f, y=i_amp, mode="lines", line=dict(color=PALETTE["manyetik"], width=3), name="I(f)", row=1, col=1)
    fig.add_vline(x=f0, line=dict(color=PALETTE["pozitif"], dash="dash"), annotation_text=f"f₀ = {f0:.0f} Hz",
                  annotation_position="top right", row=1, col=1)
    fig.add_scatter(x=[f[0]], y=[i_amp[0]], mode="markers+text", text=[f"{f[0]:.0f} Hz"], textposition="top center",
                    marker=dict(size=13, color=PALETTE["akim"], line=dict(width=2, color="white")), showlegend=False,
                    row=1, col=1)
    fig.add_scatter(x=[0, 1], y=[0, 0], mode="lines+markers", line=dict(color=PALETTE["elektrik"], width=5),
                    marker=dict(size=[0, 12]), name="V", row=1, col=2)
    length0 = i_amp[0] / i_amp.max()
    fig.add_scatter(x=[0, length0 * np.cos(-phi[0])], y=[0, length0 * np.sin(-phi[0])], mode="lines+markers",
                    line=dict(color=PALETTE["akim"], width=5), marker=dict(size=[0, 12]), name="I (ölçekli)", row=1, col=2)
    # veri izleri: 0 eğri, 1 işaretçi, 2 V fazörü, 3 I fazörü
    frames = []
    for k, idx in enumerate(np.linspace(0, len(f) - 1, n_frames).astype(int)):
        ln = i_amp[idx] / i_amp.max()
        frames.append(go.Frame(name=str(k), traces=[1, 3], data=[
            go.Scatter(x=[f[idx]], y=[i_amp[idx]], text=[f"{f[idx]:.0f} Hz"]),
            go.Scatter(x=[0, ln * np.cos(-phi[idx])], y=[0, ln * np.sin(-phi[idx])])]))
    fig.frames = frames
    fig.update_xaxes(title_text="Frekans (Hz)", row=1, col=1)
    fig.update_yaxes(title_text="I (A)", row=1, col=1)
    fig.update_xaxes(range=[-0.2, 1.2], scaleanchor="y2", row=1, col=2)
    fig.update_yaxes(range=[-1.1, 1.1], row=1, col=2)
    apply_layout(fig, "", height=420)
    return add_play_controls(fig, frame_ms=60)
