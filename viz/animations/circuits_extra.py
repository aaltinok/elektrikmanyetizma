"""Ek devre animasyonları: LC salınımı, bobinli ampul, sigorta atması, pil yükü — 10.1.2.x, 11.2.4.9, 11.2.5.4"""
from __future__ import annotations

import numpy as np
import plotly.graph_objects as go
from plotly.colors import sample_colorscale
from plotly.subplots import make_subplots

from physics.ac import lc_circuit as lc
from physics.circuits import safety
from physics.circuits import series_parallel as sp
from physics.induction import self_induction as si
from viz.animations._common import add_play_controls
from viz.style import PALETTE, apply_layout

BULB_SCALE = [[0.0, "#555555"], [1.0, "#ffe14d"]]


def _coil(x: float, y0: float, y1: float, loops: int = 5, amp: float = 0.22):
    y = np.linspace(y0, y1, loops * 24)
    return x + amp * np.sin(2 * np.pi * loops * (y - y0) / (y1 - y0)), y


def lc_oscillation_figure(q0: float, inductance: float, capacitance: float, resistance: float = 0.0,
                          n_frames: int = 72, periods: float = 2.5) -> go.Figure:
    """Sığaç ↔ bobin: yük, akım ve enerji alışverişi. R = 0 ise toplam enerji sabit, R > 0 ise sönümlüdür."""
    wd = lc.damped_angular_frequency(resistance, inductance, capacitance)
    t = np.linspace(0.0, periods * 2 * np.pi / wd, 500)
    q = lc.charge(t, q0, inductance, capacitance, resistance)
    i = lc.current(t, q0, inductance, capacitance, resistance)
    uc, ul = lc.energies(t, q0, inductance, capacitance, resistance)
    i_max = float(np.max(np.abs(i))) or 1.0
    u_unit, u_label = (1e3, "mJ") if uc[0] > 1e-4 else (1e6, "µJ")
    t_ms = t * 1e3
    fig = make_subplots(rows=2, cols=1, row_heights=[0.5, 0.5], vertical_spacing=0.12,
                        subplot_titles=("Devre: sığaç (sol) ve bobin (sağ)", ""))
    fig.add_scatter(x=[1, 5, 5, None, 5, 5, 1, 1, None, 1, 1], y=[0.3, 0.3, 0.6, None, 2.4, 2.7, 2.7, 1.9, None, 1.1, 0.3],
                    mode="lines", line=dict(color="black", width=3), hoverinfo="skip", showlegend=False, row=1, col=1)
    fig.add_scatter(x=[0.6, 1.4, None, 0.6, 1.4], y=[1.7, 1.7, None, 1.3, 1.3], mode="lines",
                    line=dict(color="black", width=7), hoverinfo="skip", showlegend=False, row=1, col=1)
    cx, cy = _coil(5.0, 0.6, 2.4)
    fig.add_scatter(x=cx, y=cy, mode="lines", line=dict(color=PALETTE["manyetik"], width=4), hoverinfo="skip",
                    showlegend=False, row=1, col=1)
    dyn = len(fig.data)
    fig.add_scatter(x=[1, 1], y=[1.95, 1.05], mode="markers+text", text=["+", "−"], showlegend=False, hoverinfo="skip",
                    textfont=dict(color="white", size=15), marker=dict(size=[32, 32], color=[PALETTE["pozitif"], PALETTE["negatif"]]),
                    row=1, col=1)                                                   # dyn: plaka yükleri
    fig.add_scatter(x=[5.9], y=[1.5], mode="markers+text", text=["⊗"], showlegend=False, hoverinfo="skip",
                    marker=dict(size=4, color=PALETTE["manyetik"], opacity=0.45), row=1, col=1)   # dyn: B göstergesi
    fig.add_scatter(x=[3], y=[2.7], mode="markers", showlegend=False, hoverinfo="skip",
                    marker=dict(size=0, symbol="triangle-right", color=PALETTE["akim"]), row=1, col=1)   # dyn: akım oku
    fig.add_scatter(x=t_ms, y=uc * u_unit, mode="lines", name="U_C (elektrik)", line=dict(color=PALETTE["elektrik"], width=3), row=2, col=1)
    fig.add_scatter(x=t_ms, y=ul * u_unit, mode="lines", name="U_L (manyetik)", line=dict(color=PALETTE["manyetik"], width=3), row=2, col=1)
    fig.add_scatter(x=t_ms, y=(uc + ul) * u_unit, mode="lines", name="Toplam", line=dict(color="black", width=2, dash="dash"), row=2, col=1)
    fig.add_scatter(x=[0], y=[uc[0] * u_unit], mode="markers", showlegend=False, marker=dict(size=12, color=PALETTE["elektrik"],
                    line=dict(width=2, color="white")), row=2, col=1)               # dyn
    fig.add_scatter(x=[0], y=[ul[0] * u_unit], mode="markers", showlegend=False, marker=dict(size=12, color=PALETTE["manyetik"],
                    line=dict(width=2, color="white")), row=2, col=1)               # dyn
    frames = []
    for k, idx in enumerate(np.linspace(0, len(t) - 1, n_frames).astype(int)):
        qs, is_ = q[idx] / q0, i[idx] / i_max
        top_pos = qs >= 0
        size = 8 + 24 * abs(qs)
        frames.append(go.Frame(name=str(k), traces=[dyn, dyn + 1, dyn + 2, dyn + 6, dyn + 7], data=[
            go.Scatter(text=["+" if top_pos else "−", "−" if top_pos else "+"], marker=dict(
                size=[size, size], color=[PALETTE["pozitif"] if top_pos else PALETTE["negatif"],
                                          PALETTE["negatif"] if top_pos else PALETTE["pozitif"]])),
            go.Scatter(text=["⊗" if is_ >= 0 else "⊙"], marker=dict(size=4 + 40 * abs(is_), color=PALETTE["manyetik"], opacity=0.45)),
            go.Scatter(marker=dict(size=4 + 22 * abs(is_) if abs(is_) > 0.02 else 0,
                                   symbol="triangle-left" if is_ >= 0 else "triangle-right", color=PALETTE["akim"])),
            go.Scatter(x=[t_ms[idx]], y=[uc[idx] * u_unit]), go.Scatter(x=[t_ms[idx]], y=[ul[idx] * u_unit])]))
    fig.frames = frames
    fig.update_xaxes(range=[0, 6.6], visible=False, row=1, col=1)
    fig.update_yaxes(range=[0, 3.1], visible=False, scaleanchor="x", row=1, col=1)
    fig.update_xaxes(title_text="Zaman (ms)", row=2, col=1)
    fig.update_yaxes(title_text=f"Enerji ({u_label})", row=2, col=1)
    apply_layout(fig, "", height=720)
    fig.update_layout(legend=dict(orientation="h", x=1.0, y=0.5, xanchor="right", yanchor="bottom"))   # alt grafiğin üstünde, başlıkla çakışmaz
    return add_play_controls(fig, frame_ms=55)


def rl_bulb_figure(emf: float, resistance: float, inductance: float, n_frames: int = 60) -> go.Figure:
    """Anahtar kapanınca: yalnız ampul anında, bobinli ampul yavaş parlar (öz-indüksiyon, τ = L/R)."""
    tau = si.rl_time_constant(inductance, resistance)
    t = np.linspace(0.0, 5 * tau, 300)
    i_max = emf / resistance
    b_coil = si.bulb_brightness(si.rl_growth_current(emf, resistance, inductance, t), i_max)
    b_plain = np.ones_like(t)
    scale, unit = (1e3, "ms") if tau < 0.5 else (1.0, "s")
    fig = make_subplots(rows=1, cols=2, column_widths=[0.45, 0.55], horizontal_spacing=0.08,
                        subplot_titles=("Anahtar t = 0'da kapanır", "Ampul parlaklığı (∝ I²)"))
    for y, label, coil in ((2.1, "A: yalnız ampul", False), (0.7, "B: ampul + bobin (seri)", True)):
        fig.add_scatter(x=[0.5, 4.5, 4.5, 0.5, 0.5], y=[y - 0.45, y - 0.45, y + 0.45, y + 0.45, y - 0.45], mode="lines",
                        line=dict(color="black", width=3), hoverinfo="skip", showlegend=False, row=1, col=1)
        fig.add_annotation(x=0.5, y=y + 0.7, text=label, showarrow=False, xanchor="left", xref="x", yref="y")
        if coil:
            xs = np.linspace(1.3, 2.7, 120)
            ys = y + 0.45 + 0.16 * np.sin(2 * np.pi * 5 * (xs - 1.3) / 1.4)
            fig.add_scatter(x=xs, y=ys, mode="lines", line=dict(color=PALETTE["manyetik"], width=5), hoverinfo="skip",
                            showlegend=False, row=1, col=1)
    bulbs = len(fig.data)
    fig.add_scatter(x=[3.6, 3.6], y=[2.55, 1.15], mode="markers", showlegend=False, hoverinfo="skip",
                    marker=dict(size=46, color=[0.0, 0.0], colorscale=BULB_SCALE, cmin=0, cmax=1, line=dict(width=3, color="black")),
                    row=1, col=1)
    fig.add_scatter(x=t * scale, y=b_plain, mode="lines", name="A: yalnız ampul", line=dict(color=PALETTE["elektrik"], width=3), row=1, col=2)
    fig.add_scatter(x=t * scale, y=b_coil, mode="lines", name="B: bobinli", line=dict(color=PALETTE["negatif"], width=3), row=1, col=2)
    fig.add_vline(x=tau * scale, line=dict(color=PALETTE["notr"], dash="dot"), annotation_text="τ = L/R", row=1, col=2)
    marks = len(fig.data)
    fig.add_scatter(x=[0, 0], y=[1.0, 0.0], mode="markers", showlegend=False, marker=dict(size=12, color=[PALETTE["elektrik"], PALETTE["negatif"]],
                    line=dict(width=2, color="white")), row=1, col=2)
    frames = []
    for k, idx in enumerate(np.linspace(0, len(t) - 1, n_frames).astype(int)):
        a = 0.0 if k == 0 else 1.0                       # yalnız ampul: anahtar kapanır kapanmaz tam parlak
        b = float(b_coil[idx])
        frames.append(go.Frame(name=str(k), traces=[bulbs, marks], data=[
            go.Scatter(marker=dict(color=[a, b], colorscale=BULB_SCALE, cmin=0, cmax=1, size=[46 + 14 * a, 46 + 14 * b],
                                   line=dict(width=3, color="black"))),
            go.Scatter(x=[t[idx] * scale] * 2, y=[1.0, b])]))      # A'nın kararlı değeri 1; ampul rengi ayrıca a'yı gösterir
    fig.frames = frames
    fig.update_xaxes(range=[0, 5.2], visible=False, row=1, col=1)
    fig.update_yaxes(range=[-0.3, 3.1], visible=False, scaleanchor="x", row=1, col=1)
    fig.update_xaxes(title_text=f"Zaman ({unit})", row=1, col=2)
    fig.update_yaxes(title_text="Bağıl parlaklık", range=[-0.05, 1.1], row=1, col=2)
    apply_layout(fig, "", height=420)
    return add_play_controls(fig, frame_ms=60)


def fuse_figure(current_a: float, rated_current: float, time_constant: float, n_frames: int = 70) -> go.Figure:
    """Aşırı akımda sigorta teli ısınır; θ/θ_erime = 1 olunca erir ve akım kesilir."""
    melt = safety.fuse_melt_time(current_a, rated_current, time_constant)
    t_end = melt * 1.5 if np.isfinite(melt) else 4 * time_constant
    t = np.linspace(0.0, t_end, 400)
    ratio = safety.fuse_temperature_ratio(t, current_a, rated_current, time_constant)
    blown = t >= melt
    ratio_plot = np.where(blown, np.nan, ratio)
    amps = np.where(blown, 0.0, current_a)
    fig = make_subplots(rows=2, cols=1, row_heights=[0.38, 0.62], vertical_spacing=0.14, specs=[[{}], [{"secondary_y": True}]],
                        subplot_titles=("Devre: kaynak → sigorta → yük", "Sigorta teli sıcaklığı ve akım"))
    fig.add_scatter(x=[0, 2.4, None, 3.6, 6], y=[1, 1, None, 1, 1], mode="lines", line=dict(color="black", width=4),
                    hoverinfo="skip", showlegend=False, row=1, col=1)
    fig.add_scatter(x=[6.0], y=[1.0], mode="markers+text", text=["yük"], textposition="middle right", showlegend=False,
                    marker=dict(size=22, color="#cccccc", line=dict(width=2, color="black")), hoverinfo="skip", row=1, col=1)
    elem = len(fig.data)
    fig.add_scatter(x=[2.4, 3.6], y=[1, 1], mode="lines", showlegend=False, hoverinfo="skip",
                    line=dict(color="#999999", width=8), row=1, col=1)                         # dyn: sigorta teli
    fig.add_scatter(x=[3.0], y=[1.0], mode="markers", showlegend=False, hoverinfo="skip",
                    marker=dict(size=0, symbol="star", color="#ffcc00", line=dict(width=1, color="#ff6600")), row=1, col=1)   # dyn: kıvılcım
    fig.add_scatter(x=t, y=ratio_plot, mode="lines", name="θ/θ_erime", line=dict(color=PALETTE["pozitif"], width=3), row=2, col=1)
    fig.add_scatter(x=t, y=amps, mode="lines", name="Akım (A)", line=dict(color=PALETTE["akim"], width=2, dash="dash"),
                    row=2, col=1, secondary_y=True)
    fig.add_hline(y=1.0, line=dict(color=PALETTE["notr"], dash="dot"), annotation_text="erime sıcaklığı", row=2, col=1)
    mark = len(fig.data)
    fig.add_scatter(x=[0], y=[0], mode="markers", showlegend=False, marker=dict(size=12, color=PALETTE["pozitif"],
                    line=dict(width=2, color="white")), row=2, col=1)                           # dyn
    frames = []
    for k, idx in enumerate(np.linspace(0, len(t) - 1, n_frames).astype(int)):
        if blown[idx]:
            data = [go.Scatter(x=[2.4, 2.85, None, 3.15, 3.6], y=[1, 1, None, 1, 1], line=dict(color="#ff5500", width=8)),
                    go.Scatter(marker=dict(size=26)), go.Scatter(x=[t[idx]], y=[1.0])]
        else:
            color = sample_colorscale("YlOrRd", [float(np.clip(ratio[idx], 0, 1)) * 0.95 + 0.02])[0] if ratio[idx] > 0.02 else "#999999"
            data = [go.Scatter(x=[2.4, 3.6], y=[1, 1], line=dict(color=color, width=8)),
                    go.Scatter(marker=dict(size=0)), go.Scatter(x=[t[idx]], y=[ratio[idx]])]
        frames.append(go.Frame(name=str(k), traces=[elem, elem + 1, mark], data=data))
    fig.frames = frames
    fig.update_xaxes(range=[-0.3, 7.2], visible=False, row=1, col=1)
    fig.update_yaxes(range=[0.4, 1.6], visible=False, row=1, col=1)
    fig.update_xaxes(title_text="Zaman (s)", row=2, col=1)
    fig.update_yaxes(title_text="θ/θ_erime", range=[0, max(1.3, float(np.nanmax(ratio_plot)) * 1.05)], row=2, col=1, secondary_y=False)
    fig.update_yaxes(title_text="Akım (A)", range=[0, current_a * 1.25], row=2, col=1, secondary_y=True)
    apply_layout(fig, "", height=620)
    return add_play_controls(fig, frame_ms=55)


def battery_load_figure(emf: float, r_internal: float, r_min: float, r_max: float, n_frames: int = 60) -> go.Figure:
    """Yük direnci r_max → r_min azalırken: uç gerilimi V = ε − I r düşer; güç R = r'de en büyüktür."""
    rs = np.geomspace(r_max, r_min, 300)
    i = emf / (rs + r_internal)
    v_term = emf - i * r_internal
    p = np.array([sp.load_power(emf, r_internal, r) for r in rs])
    eta = np.array([sp.source_efficiency(r_internal, r) for r in rs])
    fig = make_subplots(rows=1, cols=2, horizontal_spacing=0.12, subplot_titles=("Uç gerilimi – akım", "Yüke aktarılan güç – yük direnci"))
    fig.add_scatter(x=i, y=v_term, mode="lines", name="V = ε − I r", line=dict(color=PALETTE["elektrik"], width=3), row=1, col=1)
    order = np.argsort(rs)
    fig.add_scatter(x=rs[order], y=p[order], mode="lines", name="P(R)", line=dict(color=PALETTE["manyetik"], width=3), row=1, col=2)
    fig.add_vline(x=r_internal, line=dict(color=PALETTE["pozitif"], dash="dash"), annotation_text="R = r (en büyük güç)", row=1, col=2)
    mark = len(fig.data)
    fig.add_scatter(x=[i[0]], y=[v_term[0]], mode="markers+text", text=[""], textposition="top right", showlegend=False,
                    marker=dict(size=13, color=PALETTE["akim"], line=dict(width=2, color="white")), row=1, col=1)
    fig.add_scatter(x=[rs[0]], y=[p[0]], mode="markers+text", text=[""], textposition="top center", showlegend=False,
                    marker=dict(size=13, color=PALETTE["akim"], line=dict(width=2, color="white")), row=1, col=2)
    frames = []
    for k, idx in enumerate(np.linspace(0, len(rs) - 1, n_frames).astype(int)):
        frames.append(go.Frame(name=str(k), traces=[mark, mark + 1], data=[
            go.Scatter(x=[i[idx]], y=[v_term[idx]], text=[f"R = {rs[idx]:.3g} Ω"]),
            go.Scatter(x=[rs[idx]], y=[p[idx]], text=[f"η = %{100 * eta[idx]:.0f}"])]))
    fig.frames = frames
    fig.update_xaxes(title_text="Akım I (A)", row=1, col=1)
    fig.update_yaxes(title_text="Uç gerilimi (V)", range=[0, emf * 1.1], row=1, col=1)
    fig.update_xaxes(title_text="Yük direnci R (Ω)", type="log", row=1, col=2)
    fig.update_yaxes(title_text="P (W)", row=1, col=2)
    apply_layout(fig, "", height=440)
    return add_play_controls(fig, frame_ms=55)
