"""AC dalga formları, fazör ve rezonans grafikleri — 11.2.5.x"""
from __future__ import annotations

import numpy as np
import plotly.graph_objects as go

from viz.style import PALETTE, apply_layout


def waves_figure(t, series: dict[str, tuple[np.ndarray, str]], title: str = "AC dalga biçimleri",
                 y_label: str = "Değer") -> go.Figure:
    """``series``: {ad: (değerler, renk)}; zaman ms olarak gösterilir."""
    fig = go.Figure()
    for name, (y, color) in series.items():
        fig.add_scatter(x=np.asarray(t) * 1e3, y=y, mode="lines", name=name, line=dict(color=color, width=3))
    fig.add_hline(y=0, line=dict(color=PALETTE["notr"], width=1))
    return apply_layout(fig, title, "Zaman (ms)", y_label, height=360)


def ac_dc_figure(t, v_ac, v_dc, v_rms: float) -> go.Figure:
    """AC dalga ile aynı ısıtmayı yapan DC düzeyi (etkin değer)."""
    fig = go.Figure()
    fig.add_scatter(x=np.asarray(t) * 1e3, y=v_ac, mode="lines", name="AC", line=dict(color=PALETTE["elektrik"], width=3))
    fig.add_scatter(x=np.asarray(t) * 1e3, y=v_dc, mode="lines", name=f"Eşdeğer DC = {v_rms:.1f} V (etkin)",
                    line=dict(color=PALETTE["negatif"], width=3, dash="dash"))
    fig.add_hline(y=0, line=dict(color=PALETTE["notr"], width=1))
    return apply_layout(fig, "AC ve eşdeğer DC", "Zaman (ms)", "Gerilim (V)", height=340)


def phasor_figure(v_amp: float, i_amp: float, phi_deg: float) -> go.Figure:
    """Fazör diyagramı: gerilim yatay, akım −φ kadar döndürülmüş (φ>0 ise akım geri)."""
    phi = np.radians(phi_deg)
    i_len = v_amp * 0.8 if v_amp else 1.0
    fig = go.Figure()
    fig.add_annotation(x=v_amp, y=0, ax=0, ay=0, xref="x", yref="y", axref="x", ayref="y", showarrow=True,
                       arrowhead=3, arrowwidth=4, arrowcolor=PALETTE["elektrik"])
    fig.add_annotation(x=i_len * np.cos(-phi), y=i_len * np.sin(-phi), ax=0, ay=0, xref="x", yref="y",
                       axref="x", ayref="y", showarrow=True, arrowhead=3, arrowwidth=4,
                       arrowcolor=PALETTE["akim"])
    fig.add_scatter(x=[v_amp * 1.05], y=[0], mode="text", text=["V"], showlegend=False,
                    textfont=dict(color=PALETTE["elektrik"], size=16))
    fig.add_scatter(x=[i_len * 1.1 * np.cos(-phi)], y=[i_len * 1.1 * np.sin(-phi)], mode="text", text=["I"],
                    showlegend=False, textfont=dict(color=PALETTE["akim"], size=16))
    lim = max(v_amp, 1e-9) * 1.3
    fig.update_xaxes(range=[-lim * 0.2, lim], zeroline=True, scaleanchor="y", scaleratio=1)
    fig.update_yaxes(range=[-lim * 0.7, lim * 0.7], zeroline=True)
    return apply_layout(fig, f"Fazör diyagramı (φ = {phi_deg:.1f}°)", height=340)


def impedance_figure(f, z, f0: float, f_now: float | None = None) -> go.Figure:
    """Empedans–frekans eğrisi; rezonans frekansı vurgulanır."""
    fig = go.Figure(go.Scatter(x=f, y=z, mode="lines", name="Z(f)", line=dict(color=PALETTE["manyetik"], width=3)))
    fig.add_vline(x=f0, line=dict(color=PALETTE["pozitif"], dash="dash"),
                  annotation_text=f"f₀ = {f0:.0f} Hz", annotation_position="top right")
    if f_now is not None:
        fig.add_vline(x=f_now, line=dict(color=PALETTE["akim"], dash="dot"))
    return apply_layout(fig, "Empedans – frekans", "Frekans (Hz)", "Z (Ω)", height=340)


def dual_waves_figure(t, v, i, v_label: str = "Gerilim v (V)", i_label: str = "Akım i (A)") -> go.Figure:
    """Gerilim ve akımı ayrı eksenlerde (sol/sağ) aynı zaman çizgisinde gösterir."""
    from plotly.subplots import make_subplots
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    x = np.asarray(t) * 1e3
    fig.add_scatter(x=x, y=v, mode="lines", name="v(t)", line=dict(color=PALETTE["elektrik"], width=3),
                    secondary_y=False)
    fig.add_scatter(x=x, y=i, mode="lines", name="i(t)", line=dict(color=PALETTE["akim"], width=3, dash="dash"),
                    secondary_y=True)
    fig.update_yaxes(title_text=v_label, secondary_y=False)
    fig.update_yaxes(title_text=i_label, secondary_y=True)
    fig.add_hline(y=0, line=dict(color=PALETTE["notr"], width=1))
    return apply_layout(fig, "Gerilim ve akım", "Zaman (ms)", "", height=360)
