"""Ek alan animasyonları: osiloskop, dielektrik, demir tozu, pusula salınımı, girdap diski — 10.1.3.1, 10.1.4.2, 11.2.3.x, 11.2.4.7"""
from __future__ import annotations

from math import gcd

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from physics.fields import capacitance as cap
from physics.fields import crt
from physics.induction import eddy
from physics.magnetism_10 import earth_field, magnets
from physics.magnetism_10.wire_field import field_grid
from viz.animations._common import add_play_controls
from viz.style import PALETTE, apply_layout


# ---------------------------------------------------------------- osiloskop / CRT
def crt_figure(mode: str, nx: int, ny: int, phase_deg: float, vx_peak: float, vy_peak: float,
               accel_voltage: float = 1500.0, plate_length: float = 0.03, gap: float = 0.008, screen_distance: float = 0.18,
               n_frames: int = 90, n_samples: int = 700) -> go.Figure:
    """Ekranda ışık noktası. mode='xy': x = V_x sin(2π n_x f₀t), y = V_y sin(2π n_y f₀t + φ) (Lissajous).
    mode='zaman': x testere dişi (zaman tabanı), y sinüs (osiloskopta dalga biçimi).
    Gerilimlerden ekran konumuna dönüşüm crt.screen_deflection ile yapılır (cm)."""
    if mode not in ("xy", "zaman"):
        raise ValueError("mode 'xy' veya 'zaman' olmalıdır.")
    f0 = 50.0
    base = gcd(int(nx), int(ny)) if mode == "xy" else 1
    period = 1.0 / (base * f0) if mode == "xy" else 1.0 / f0
    t = np.linspace(0.0, period, n_samples, endpoint=(mode == "xy"))   # zaman tabanında son örnek geri dönüş olmasın
    if mode == "xy":
        ux, uy = crt.lissajous(t, nx * f0, ny * f0, phase_deg, vx_peak, vy_peak)
    else:
        ux = crt.sawtooth(t, f0) * vx_peak
        uy = vy_peak * np.sin(2 * np.pi * ny * f0 * t + np.radians(phase_deg))
    sens = crt.sensitivity(plate_length, gap, screen_distance, accel_voltage) * 100        # cm/V
    sx, sy = ux * sens, uy * sens
    lim = max(float(np.abs(sx).max()), float(np.abs(sy).max()), 1e-9) * 1.25
    fig = make_subplots(rows=2, cols=2, column_widths=[0.55, 0.45], horizontal_spacing=0.12, vertical_spacing=0.2,
                        specs=[[{"rowspan": 2}, {}], [None, {}]],
                        subplot_titles=("Ekran (ışık noktası)", "Yatay levha gerilimi V_x(t)", "Düşey levha gerilimi V_y(t)"))
    gx, gy = [], []
    for g in np.linspace(-lim, lim, 9):
        gx += [g, g, None, -lim, lim, None]
        gy += [-lim, lim, None, g, g, None]
    fig.add_scatter(x=gx, y=gy, mode="lines", line=dict(color="#cfd8e3", width=1), hoverinfo="skip", showlegend=False, row=1, col=1)
    fig.add_scatter(x=t * 1e3, y=ux, mode="lines", line=dict(color=PALETTE["elektrik"], width=3), showlegend=False, row=1, col=2)
    fig.add_scatter(x=t * 1e3, y=uy, mode="lines", line=dict(color=PALETTE["manyetik"], width=3), showlegend=False, row=2, col=2)
    dyn = len(fig.data)
    fig.add_scatter(x=[sx[0]], y=[sy[0]], mode="lines", line=dict(color="#22aa44", width=2), hoverinfo="skip", showlegend=False, row=1, col=1)
    fig.add_scatter(x=[sx[0]], y=[sy[0]], mode="markers", marker=dict(size=14, color="#66ff88", line=dict(width=2, color="#117733")),
                    hoverinfo="skip", showlegend=False, row=1, col=1)
    mk = dict(size=11, color=PALETTE["akim"], line=dict(width=2, color="white"))
    fig.add_scatter(x=[0], y=[ux[0]], mode="markers", marker=mk, showlegend=False, row=1, col=2)
    fig.add_scatter(x=[0], y=[uy[0]], mode="markers", marker=mk, showlegend=False, row=2, col=2)
    idx = np.round(np.linspace(0, n_samples - 1, n_frames)).astype(int)
    fig.frames = [go.Frame(name=str(k), traces=[dyn, dyn + 1, dyn + 2, dyn + 3], data=[
        go.Scatter(x=sx[: p + 1], y=sy[: p + 1]), go.Scatter(x=[sx[p]], y=[sy[p]]),
        go.Scatter(x=[t[p] * 1e3], y=[ux[p]]), go.Scatter(x=[t[p] * 1e3], y=[uy[p]])]) for k, p in enumerate(idx)]
    fig.update_xaxes(range=[-lim, lim], title_text="x (cm)", row=1, col=1)
    fig.update_yaxes(range=[-lim, lim], title_text="y (cm)", scaleanchor="x", row=1, col=1)
    fig.update_xaxes(title_text="t (ms)", row=1, col=2)
    fig.update_xaxes(title_text="t (ms)", row=2, col=2)
    fig.update_yaxes(title_text="V (V)", row=1, col=2)
    fig.update_yaxes(title_text="V (V)", row=2, col=2)
    apply_layout(fig, "", height=560)
    return add_play_controls(fig, frame_ms=50)


# ---------------------------------------------------------------- dielektrik kayması
def dielectric_figure(area: float, distance: float, eps_r: float, v0: float, battery_connected: bool,
                      n_frames: int = 41) -> go.Figure:
    """Dielektrik levha sığaca kayarken C, Q, V, U değişimi. Pil bağlıysa V sabit; değilse Q sabit."""
    fractions = np.linspace(0.0, 1.0, n_frames)
    states = [cap.slab_states(area, distance, eps_r, f, v0, battery_connected) for f in fractions]
    base = states[0]

    def ratios(s):
        return [s["C"] / base["C"], s["Q"] / base["Q"], s["V"] / base["V"], s["U"] / base["U"]]

    y_max = max(max(ratios(s)) for s in states) * 1.15
    names = ["C", "Q", "V", "U"]
    colors = [PALETTE["manyetik"], PALETTE["pozitif"], PALETTE["elektrik"], PALETTE["akı"]]
    fig = make_subplots(rows=2, cols=2, column_widths=[0.55, 0.45], horizontal_spacing=0.1, vertical_spacing=0.2,
                        specs=[[{"rowspan": 2}, {"type": "xy"}], [None, {"type": "xy"}]],
                        subplot_titles=("Paralel levhalı sığaç", "Başlangıca göre oran", "Sığa C(f)"))
    for y in (1.75, 0.65):
        fig.add_scatter(x=[0.5, 5.5], y=[y, y], mode="lines", line=dict(color="black", width=8), hoverinfo="skip", showlegend=False, row=1, col=1)
    if battery_connected:
        fig.add_scatter(x=[3, 3, None, 3, 3], y=[1.75, 2.4, None, 0.65, 0.0], mode="lines", line=dict(color="black", width=3),
                        hoverinfo="skip", showlegend=False, row=1, col=1)
        fig.add_annotation(x=3, y=2.65, text="pil bağlı (V sabit)", showarrow=False, xref="x", yref="y")
    else:
        fig.add_annotation(x=3, y=2.65, text="pil çıkarıldı (Q sabit)", showarrow=False, xref="x", yref="y")
    dyn = len(fig.data)
    slab_x0 = 5.5
    fig.add_scatter(x=[slab_x0, slab_x0 + 0.5, slab_x0 + 0.5, slab_x0, slab_x0], y=[0.7, 0.7, 1.7, 1.7, 0.7], mode="lines", fill="toself",
                    fillcolor="rgba(240,180,60,0.45)", line=dict(color="#c78a00", width=2), hoverinfo="skip", showlegend=False,
                    row=1, col=1)                                                                                # dyn: dielektrik
    xq = np.linspace(0.8, 5.2, 8)
    fig.add_scatter(x=xq, y=[1.9] * 8, mode="text", text=["+"] * 8, textfont=dict(color=PALETTE["pozitif"], size=10),
                    hoverinfo="skip", showlegend=False, row=1, col=1)                                            # dyn
    fig.add_scatter(x=xq, y=[0.5] * 8, mode="text", text=["−"] * 8, textfont=dict(color=PALETTE["negatif"], size=10),
                    hoverinfo="skip", showlegend=False, row=1, col=1)                                            # dyn
    fig.add_trace(go.Bar(x=names, y=ratios(base), marker_color=colors, showlegend=False), row=1, col=2)          # dyn
    cs = [s["C"] / base["C"] for s in states]
    fig.add_scatter(x=fractions, y=cs, mode="lines", line=dict(color=PALETTE["manyetik"], width=3), showlegend=False, row=2, col=2)
    fig.add_scatter(x=[0], y=[1.0], mode="markers", showlegend=False, marker=dict(size=12, color=PALETTE["akim"],
                    line=dict(width=2, color="white")), row=2, col=2)                                            # dyn
    frames = []
    for k, (f, s) in enumerate(zip(fractions, states)):
        left = slab_x0 - 5.0 * f                         # dielektrik sağdan içeri kayar
        rq = s["Q"] / base["Q"]
        size = 6 + 10 * rq                               # yük işaretlerinin boyutu Q ile orantılı
        frames.append(go.Frame(name=str(k), traces=[dyn, dyn + 1, dyn + 2, dyn + 3, dyn + 5], data=[
            go.Scatter(x=[left, slab_x0 + 0.5, slab_x0 + 0.5, left, left], y=[0.7, 0.7, 1.7, 1.7, 0.7]),
            go.Scatter(textfont=dict(color=PALETTE["pozitif"], size=size)), go.Scatter(textfont=dict(color=PALETTE["negatif"], size=size)),
            go.Bar(x=names, y=ratios(s)), go.Scatter(x=[f], y=[s["C"] / base["C"]])]))
    fig.frames = frames
    fig.update_xaxes(range=[0, 6.5], visible=False, row=1, col=1)
    fig.update_yaxes(range=[-0.2, 3.0], visible=False, scaleanchor="x", row=1, col=1)
    fig.update_yaxes(range=[0, y_max], title_text="Oran", row=1, col=2)
    fig.update_xaxes(title_text="Dolgu oranı f", row=2, col=2)
    fig.update_yaxes(title_text="C / C₀", row=2, col=2)
    apply_layout(fig, "", height=560)
    return add_play_controls(fig, frame_ms=70)


# ---------------------------------------------------------------- demir tozu
FILINGS_KINDS = ("magnet", "attract", "repel", "wire")


def _filings_field(kind: str, x, y):
    if kind == "magnet":
        return magnets.dipole_field(x, y, 0.0)
    if kind in ("attract", "repel"):
        return magnets.two_dipole_field(x, y, 2.2, attract=(kind == "attract"))
    return field_grid(x, y, [(0.0, 0.0, 1.0)], min_r=0.05)


def filings_figure(kind: str, n_grid: int = 24, extent: float = 3.0, n_frames: int = 40) -> go.Figure:
    """Mıknatıs/tel çevresine serpilen demir tozu: kendi hâline bırakılan çubuklar alan doğrultusuna dizilir."""
    if kind not in FILINGS_KINDS:
        raise ValueError(f"kind şunlardan biri olmalı: {FILINGS_KINDS}")
    rng = np.random.default_rng(11)
    g = np.linspace(-extent, extent, n_grid)
    gx, gy = np.meshgrid(g, g)
    px = gx.ravel() + rng.uniform(-0.08, 0.08, gx.size)
    py = gy.ravel() + rng.uniform(-0.08, 0.08, gy.size)
    half_w = 0.45 if kind == "magnet" else 1.35          # mıknatıs bloklarının yarı genişliği
    keep = np.ones(px.size, bool)
    if kind == "wire":
        keep &= np.hypot(px, py) > 0.3
    elif kind == "magnet":
        keep &= ~((np.abs(px) < 0.6) & (np.abs(py) < 0.3))
    else:
        keep &= ~((np.abs(np.abs(px) - 1.1) < 0.55) & (np.abs(py) < 0.3))
    px, py = px[keep], py[keep]
    bx, by = _filings_field(kind, px, py)
    target = np.arctan2(by, bx)
    mag = np.hypot(bx, by)
    rate = np.clip(np.sqrt(mag / np.median(mag)), 0.35, 3.0)          # güçlü alanda daha hızlı dizilir
    theta0 = rng.uniform(0.0, np.pi, px.size)
    diff0 = (theta0 - target + np.pi / 2) % np.pi - np.pi / 2          # çubuk yönü π periyotludur
    seg = 0.20

    def lines(s: float):
        th = target + diff0 * np.exp(-rate * s)
        dx, dy = 0.5 * seg * np.cos(th), 0.5 * seg * np.sin(th)
        xs = np.stack([px - dx, px + dx, np.full_like(px, np.nan)], axis=1).ravel()
        ys = np.stack([py - dy, py + dy, np.full_like(py, np.nan)], axis=1).ravel()
        return xs, ys

    fig = go.Figure()
    shapes = {"magnet": [(0.0, 0.5)], "attract": [(-1.1, +1), (1.1, +1)], "repel": [(-1.1, +1), (1.1, -1)]}.get(kind, [])
    for item in shapes:
        cx = item[0]
        sign = item[1] if kind != "magnet" else 1
        for k, (x0, x1) in enumerate(((cx - half_w / 2 if kind != "magnet" else -0.6, cx if kind != "magnet" else 0.0),
                                      (cx if kind != "magnet" else 0.0, cx + half_w / 2 if kind != "magnet" else 0.6))):
            north = (k == 1) if sign > 0 else (k == 0)
            fig.add_scatter(x=[x0, x1, x1, x0, x0], y=[-0.25, -0.25, 0.25, 0.25, -0.25], mode="lines", fill="toself",
                            fillcolor=PALETTE["pozitif"] if north else PALETTE["negatif"], line=dict(color="black"),
                            hoverinfo="skip", showlegend=False)
    if kind == "wire":
        fig.add_scatter(x=[0], y=[0], mode="markers+text", text=["•"], textfont=dict(size=16), showlegend=False, hoverinfo="skip",
                        marker=dict(size=22, color="white", line=dict(width=2, color="black")))
    dyn = len(fig.data)
    x0s, y0s = lines(0.0)
    fig.add_scatter(x=x0s, y=y0s, mode="lines", line=dict(color="#333333", width=2), hoverinfo="skip", showlegend=False)
    frames = []
    for k, s in enumerate(np.linspace(0.0, 4.0, n_frames)):      # ~4 birim: tozlar hâlâ hareket ederken biter
        xs, ys = lines(float(s))
        frames.append(go.Frame(name=str(k), traces=[dyn], data=[go.Scatter(x=xs, y=ys)]))
    fig.frames = frames
    fig.update_xaxes(range=[-extent, extent], visible=False)
    fig.update_yaxes(range=[-extent, extent], visible=False, scaleanchor="x")
    titles = {"magnet": "Çubuk mıknatıs", "attract": "Zıt kutuplar karşı karşıya (çeker)",
              "repel": "Aynı kutuplar karşı karşıya (iter)", "wire": "Akım geçen düz tel (⊙)"}
    apply_layout(fig, f"Demir tozu: {titles[kind]}", height=560)
    return add_play_controls(fig, frame_ms=70)


# ---------------------------------------------------------------- pusula salınımı
def compass_figure(b_wire: float, b_horizontal: float, f_earth_hz: float, zeta: float, n_frames: int = 90) -> go.Figure:
    """Tel akımı açılınca pusula iğnesi denge açısı etrafında sönümlü salınır; zarf e^{−ζωt}."""
    w = earth_field.compass_angular_frequency(f_earth_hz, b_wire, b_horizontal)
    t_end = float(np.clip(4.5 / (zeta * w), 2.0, 12.0))
    t = np.linspace(0.0, t_end, 600)
    theta, eq = earth_field.compass_response(t, b_wire, b_horizontal, f_earth_hz, zeta)
    env = eq * np.exp(-zeta * w * t)
    fig = make_subplots(rows=1, cols=2, column_widths=[0.42, 0.58], horizontal_spacing=0.1,
                        subplot_titles=("Pusula (üstten görünüş)", "İğne sapması θ(t)"))
    ang = np.linspace(0, 2 * np.pi, 120)
    fig.add_scatter(x=np.cos(ang), y=np.sin(ang), mode="lines", line=dict(color="black", width=3), hoverinfo="skip", showlegend=False, row=1, col=1)
    fig.add_scatter(x=[0, 0], y=[-1.35, 1.35], mode="lines+text", text=["", "tel (K–G)"], textposition="top center",
                    line=dict(color=PALETTE["elektrik"], width=4, dash="dash"), hoverinfo="skip", showlegend=False, row=1, col=1)
    fig.add_scatter(x=[0, 0, 1.2, -1.2], y=[1.18, -1.18, 0, 0], mode="text", text=["K", "G", "D", "B"], hoverinfo="skip",
                    showlegend=False, textfont=dict(size=14), row=1, col=1)
    fig.add_scatter(x=t, y=theta, mode="lines", line=dict(color=PALETTE["negatif"], width=3), showlegend=False, row=1, col=2)
    fig.add_scatter(x=t, y=eq + env, mode="lines", line=dict(color=PALETTE["notr"], width=1, dash="dot"), showlegend=False, row=1, col=2)
    fig.add_scatter(x=t, y=eq - env, mode="lines", line=dict(color=PALETTE["notr"], width=1, dash="dot"), showlegend=False, row=1, col=2)
    fig.add_hline(y=eq, line=dict(color=PALETTE["pozitif"], dash="dash"), annotation_text=f"θ_denge = {eq:.1f}°", row=1, col=2)
    dyn = len(fig.data)

    def needle(th_deg: float):
        r = np.radians(th_deg)
        return (np.sin(r), np.cos(r))

    tip0 = needle(0.0)
    fig.add_scatter(x=[0, tip0[0] * 0.9], y=[0, tip0[1] * 0.9], mode="lines", line=dict(color=PALETTE["pozitif"], width=8), showlegend=False,
                    hoverinfo="skip", row=1, col=1)
    fig.add_scatter(x=[0, -tip0[0] * 0.9], y=[0, -tip0[1] * 0.9], mode="lines", line=dict(color=PALETTE["negatif"], width=8), showlegend=False,
                    hoverinfo="skip", row=1, col=1)
    fig.add_scatter(x=[0], y=[0], mode="markers", showlegend=False, marker=dict(size=13, color=PALETTE["akim"],
                    line=dict(width=2, color="white")), row=1, col=2)
    frames = []
    for k, i in enumerate(np.linspace(0, len(t) - 1, n_frames).astype(int)):
        tip = needle(float(theta[i]))
        frames.append(go.Frame(name=str(k), traces=[dyn, dyn + 1, dyn + 2], data=[
            go.Scatter(x=[0, tip[0] * 0.9], y=[0, tip[1] * 0.9]), go.Scatter(x=[0, -tip[0] * 0.9], y=[0, -tip[1] * 0.9]),
            go.Scatter(x=[t[i]], y=[theta[i]])]))
    fig.frames = frames
    fig.update_xaxes(range=[-1.5, 1.5], visible=False, row=1, col=1)
    fig.update_yaxes(range=[-1.5, 1.5], visible=False, scaleanchor="x", row=1, col=1)
    fig.update_xaxes(title_text="t (s)", row=1, col=2)
    fig.update_yaxes(title_text="θ (°)", row=1, col=2)
    apply_layout(fig, "", height=450)
    return add_play_controls(fig, frame_ms=55)


# ---------------------------------------------------------------- girdap diski
def eddy_disk_figure(omega0: float, inertia: float, damping: float, slot_factor: float = 0.3, n_frames: int = 72) -> go.Figure:
    """Mıknatıs alanından geçen iki disk: tam disk güçlü, yarıklı disk zayıf frenlenir (girdap akımı yolları kesilir)."""
    k_slot = eddy.slotted_damping(damping, slot_factor)
    tau = inertia / k_slot
    t = np.linspace(0.0, 2.5 * tau, 400)
    cases = (("Tam disk", damping), ("Yarıklı disk", k_slot))
    omegas = [eddy.disk_spindown_omega(t, omega0, inertia, k) for _, k in cases]
    angles = [eddy.disk_angle(t, omega0, inertia, k) for _, k in cases]
    fig = make_subplots(rows=2, cols=2, row_heights=[0.62, 0.38], vertical_spacing=0.14, horizontal_spacing=0.06,
                        specs=[[{}, {}], [{"colspan": 2}, None]],
                        subplot_titles=(cases[0][0], cases[1][0], "Açısal hız ω(t): yarıklı disk daha uzun döner"))
    ring = np.linspace(0, 2 * np.pi, 120)
    for col in (1, 2):
        fig.add_scatter(x=np.cos(ring), y=np.sin(ring), mode="lines", fill="toself", fillcolor="rgba(180,190,200,0.35)",
                        line=dict(color="#555555", width=3), hoverinfo="skip", showlegend=False, row=1, col=col)
        fig.add_scatter(x=[0.45, 0.95, 0.95, 0.45, 0.45], y=[-0.36, -0.36, 0.36, 0.36, -0.36], mode="lines", fill="toself",
                        fillcolor="rgba(214,39,40,0.12)", line=dict(color=PALETTE["pozitif"], width=2, dash="dot"), hoverinfo="skip",
                        showlegend=False, row=1, col=col)
        fig.add_scatter(x=[0.7], y=[0.0], mode="text", text=["⊗ B"], textfont=dict(size=12, color=PALETTE["pozitif"]), hoverinfo="skip",
                        showlegend=False, row=1, col=col)
    for (name, _), w, color in zip(cases, omegas, (PALETTE["negatif"], PALETTE["manyetik"])):
        fig.add_scatter(x=t, y=w, mode="lines", name=name, line=dict(color=color, width=3), row=2, col=1)
    dyn = len(fig.data)

    def spokes(theta: float, slotted: bool):
        xs, ys = [], []
        for j in range(8):
            a = theta + j * np.pi / 4
            if slotted:
                xs += [0.35 * np.cos(a), 0.95 * np.cos(a), None]
                ys += [0.35 * np.sin(a), 0.95 * np.sin(a), None]
            else:
                xs += [0.0, 0.95 * np.cos(a), None]
                ys += [0.0, 0.95 * np.sin(a), None]
        return xs, ys

    def loops(w_rel: float):
        r = 0.06 + 0.1 * w_rel
        a, b_ = np.cos(ring) * r, np.sin(ring) * r
        return (0.7 + a).tolist() + [None] + (0.7 + a).tolist(), (0.18 + b_).tolist() + [None] + (-0.18 + b_).tolist()

    for col, slotted in ((1, False), (2, True)):
        sx, sy = spokes(0.0, slotted)
        fig.add_scatter(x=sx, y=sy, mode="lines", line=dict(color="white" if slotted else "#666666", width=6 if slotted else 2),
                        hoverinfo="skip", showlegend=False, row=1, col=col)
        fig.add_scatter(x=[0.7 * np.cos(0.0)], y=[0.7 * np.sin(0.0)], mode="markers", showlegend=False, hoverinfo="skip",
                        marker=dict(size=12, color=PALETTE["pozitif"], line=dict(width=2, color="white")), row=1, col=col)
        lx, ly = loops(1.0)
        fig.add_scatter(x=lx, y=ly, mode="lines", line=dict(color=PALETTE["elektrik"], width=6), hoverinfo="skip", showlegend=False, row=1, col=col)
    for w, color in zip(omegas, (PALETTE["negatif"], PALETTE["manyetik"])):
        fig.add_scatter(x=[0], y=[w[0]], mode="markers", showlegend=False, marker=dict(size=12, color=color,
                        line=dict(width=2, color="white")), row=2, col=1)
    frames = []
    for k, i in enumerate(np.linspace(0, len(t) - 1, n_frames).astype(int)):
        data = []
        for c, slotted in enumerate((False, True)):
            th = float(angles[c][i])
            sx, sy = spokes(th, slotted)
            lx, ly = loops(float(omegas[c][i] / omega0))
            data += [go.Scatter(x=sx, y=sy), go.Scatter(x=[0.7 * np.cos(th)], y=[0.7 * np.sin(th)]),
                     go.Scatter(x=lx, y=ly, line=dict(color=PALETTE["elektrik"], width=1 + 5 * float(omegas[c][i] / omega0)))]
        data += [go.Scatter(x=[t[i]], y=[omegas[0][i]]), go.Scatter(x=[t[i]], y=[omegas[1][i]])]
        frames.append(go.Frame(name=str(k), traces=list(range(dyn, dyn + 8)), data=data))
    fig.frames = frames
    for col in (1, 2):
        fig.update_xaxes(range=[-1.2, 1.2], visible=False, row=1, col=col)
        fig.update_yaxes(range=[-1.2, 1.2], visible=False, scaleanchor=f"x{'' if col == 1 else 2}", row=1, col=col)
    fig.update_xaxes(title_text="t (s)", row=2, col=1)
    fig.update_yaxes(title_text="ω (rad/s)", row=2, col=1)
    apply_layout(fig, "", height=640)
    return add_play_controls(fig, frame_ms=55)
