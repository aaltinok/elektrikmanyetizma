"""Ek hareket animasyonları: DC motor, siklotron, Hall etkisi — 11.2.4.3, 11.2.4.4, 11.2.4.5"""
from __future__ import annotations

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from physics.constants import E_CHARGE
from physics.magnetism_11 import cyclotron, hall, motor
from viz.animations._common import add_play_controls
from viz.style import PALETTE, apply_layout


def _arc(cx: float, cy: float, r: float, a0: float, a1: float, n: int = 40):
    ang = np.linspace(a0, a1, n)
    return cx + r * np.cos(ang), cy + r * np.sin(ang)


def motor_figure(turns: int, b: float, current_a: float, area: float, inertia: float, friction: float,
                 t_end: float = 3.0, n_frames: int = 72) -> go.Figure:
    """Üstten görünüş: N–S kutupları arasında komütatörlü halka kalkış yapar.

    Komütatör, halka düzlemi B'ye dik geçerken (φ = ±90°) akım yönünü değiştirir; tork hep aynı yönde kalır.
    """
    t, phi, omega = motor.spin_up(turns, b, current_a, area, inertia, friction, t_end, n=n_frames)
    phi_curve = np.linspace(-np.pi, np.pi, 361)
    tau_plain = motor.plain_torque(turns, b, current_a, area, phi_curve)
    tau_comm = motor.commutated_torque(turns, b, current_a, area, phi_curve)
    fig = make_subplots(rows=2, cols=2, column_widths=[0.55, 0.45], row_heights=[0.5, 0.5], horizontal_spacing=0.1,
                        vertical_spacing=0.18, specs=[[{"rowspan": 2}, {}], [None, {}]],
                        subplot_titles=("Üstten görünüş (B → yönünde)", "Tork – açı (φ: düzlem ile B arası)", "Açısal hız ω(t)"))
    fig.add_scatter(x=[-3.2, -2.4, -2.4, -3.2, -3.2], y=[-1.5, -1.5, 1.5, 1.5, -1.5], fill="toself", mode="lines",
                    fillcolor=PALETTE["pozitif"], line=dict(color="black"), hoverinfo="skip", showlegend=False, row=1, col=1)
    fig.add_scatter(x=[3.2, 2.4, 2.4, 3.2, 3.2], y=[-1.5, -1.5, 1.5, 1.5, -1.5], fill="toself", mode="lines",
                    fillcolor=PALETTE["negatif"], line=dict(color="black"), hoverinfo="skip", showlegend=False, row=1, col=1)
    fig.add_scatter(x=[-2.8, 2.8], y=[1.9, 1.9], mode="text", text=["N", "S"], textfont=dict(size=18), showlegend=False,
                    hoverinfo="skip", row=1, col=1)
    bx, by = [], []
    for y in np.linspace(-1.3, 1.3, 6):
        bx += [-2.3, 2.3, None]
        by += [y, y, None]
    fig.add_scatter(x=bx, y=by, mode="lines", line=dict(color="#9ecae1", width=2), hoverinfo="skip", showlegend=False, row=1, col=1)
    fig.add_scatter(x=[0.45, -0.45], y=[0, 0], mode="markers+text", text=["+", "−"], textfont=dict(color="white", size=13),
                    marker=dict(size=20, color=["#222222", "#222222"]), showlegend=False, hoverinfo="skip", row=1, col=1)   # fırçalar
    fig.add_scatter(x=np.degrees(phi_curve), y=tau_plain, mode="lines", name="Komütatörsüz", line=dict(color=PALETTE["notr"], dash="dash", width=2), row=1, col=2)
    fig.add_scatter(x=np.degrees(phi_curve), y=tau_comm, mode="lines", name="Komütatörlü", line=dict(color=PALETTE["manyetik"], width=3), row=1, col=2)
    fig.add_scatter(x=t, y=omega, mode="lines", name="ω", line=dict(color=PALETTE["negatif"], width=3), showlegend=False, row=2, col=2)
    dyn = len(fig.data)

    def geometry(p: float):
        e1 = (np.cos(p), np.sin(p))
        s = float(motor.loop_current_sign(p))
        a1x, a1y = _arc(0, 0, 0.34, p - np.pi / 2, p + np.pi / 2)
        a2x, a2y = _arc(0, 0, 0.34, p + np.pi / 2, p + 3 * np.pi / 2)
        c1, c2 = (PALETTE["pozitif"], PALETTE["negatif"]) if s > 0 else (PALETTE["negatif"], PALETTE["pozitif"])
        return e1, s, (a1x, a1y, c1), (a2x, a2y, c2)

    def frame_data(k: int):
        p = float(phi[k])
        e1, s, a1, a2 = geometry(p)
        phi_wrapped = (p + np.pi) % (2 * np.pi) - np.pi
        return [go.Scatter(x=[e1[0], -e1[0]], y=[e1[1], -e1[1]], text=["•" if s > 0 else "×", "×" if s > 0 else "•"]),
                go.Scatter(x=a1[0], y=a1[1], line=dict(color=a1[2], width=9)),
                go.Scatter(x=a2[0], y=a2[1], line=dict(color=a2[2], width=9)),
                go.Scatter(x=[np.degrees(phi_wrapped)], y=[float(motor.commutated_torque(turns, b, current_a, area, p))]),
                go.Scatter(x=[t[k]], y=[omega[k]])]

    e1, s, a1, a2 = geometry(float(phi[0]))
    fig.add_scatter(x=[e1[0], -e1[0]], y=[e1[1], -e1[1]], mode="lines+markers+text", text=["•", "×"], textposition="middle center",
                    textfont=dict(color="white", size=14), line=dict(color=PALETTE["elektrik"], width=6),
                    marker=dict(size=22, color=PALETTE["elektrik"], line=dict(width=2, color="black")), showlegend=False,
                    hoverinfo="skip", row=1, col=1)
    fig.add_scatter(x=a1[0], y=a1[1], mode="lines", line=dict(color=a1[2], width=9), showlegend=False, hoverinfo="skip", row=1, col=1)
    fig.add_scatter(x=a2[0], y=a2[1], mode="lines", line=dict(color=a2[2], width=9), showlegend=False, hoverinfo="skip", row=1, col=1)
    mk = dict(size=12, color=PALETTE["akim"], line=dict(width=2, color="white"))
    first = frame_data(0)
    fig.add_scatter(x=first[3].x, y=first[3].y, mode="markers", marker=mk, showlegend=False, row=1, col=2)   # 0. kare ile aynı konum
    fig.add_scatter(x=first[4].x, y=first[4].y, mode="markers", marker=mk, showlegend=False, row=2, col=2)
    fig.frames = [go.Frame(name=str(k), traces=list(range(dyn, dyn + 5)), data=frame_data(k)) for k in range(len(t))]
    fig.update_xaxes(range=[-3.4, 3.4], visible=False, row=1, col=1)
    fig.update_yaxes(range=[-2.2, 2.3], visible=False, scaleanchor="x", row=1, col=1)
    fig.update_xaxes(title_text="φ (°)", tickvals=[-180, -90, 0, 90, 180], row=1, col=2)
    fig.update_yaxes(title_text="τ (N·m)", row=1, col=2)
    fig.update_xaxes(title_text="t (s)", row=2, col=2)
    fig.update_yaxes(title_text="ω (rad/s)", row=2, col=2)
    apply_layout(fig, "", height=640)
    return add_play_controls(fig, frame_ms=60)


def cyclotron_figure(q: float, mass: float, b: float, voltage: float, n_half_turns: int = 10,
                     frames_per_half: int = 8) -> go.Figure:
    """Siklotron: iki dee ve aralık. Her yarım çember AYNI sürede tamamlanır; yarıçap √k ile büyür."""
    x, y, idx = cyclotron.path(n_half_turns, q, mass, b, voltage, points=60)
    unit, label = 1e3, "mm"
    x_u, y_u = x * unit, y * unit
    n_frames = n_half_turns * frames_per_half
    pts = np.round(np.linspace(0, len(x) - 1, n_frames)).astype(int)
    ymin, ymax = float(y_u.min()), float(y_u.max())
    xmax = float(np.abs(x_u).max()) * 1.12
    pad = 0.08 * (ymax - ymin)
    ke = [cyclotron.kinetic_energy_after(k, q, voltage) / E_CHARGE / 1e3 for k in range(1, n_half_turns + 1)]
    fig = make_subplots(rows=1, cols=2, column_widths=[0.62, 0.38], horizontal_spacing=0.1,
                        subplot_titles=("İki dee ve aralık (B sayfaya doğru)", "Kinetik enerji (keV) – yarım dönüş"))
    gap = 0.012 * xmax
    for side, name in ((-1, "Dee 2"), (1, "Dee 1")):
        x0, x1 = (gap, xmax) if side > 0 else (-xmax, -gap)
        fig.add_scatter(x=[x0, x1, x1, x0, x0], y=[ymin - pad, ymin - pad, ymax + pad, ymax + pad, ymin - pad], fill="toself",
                        fillcolor="rgba(150,150,150,0.18)", mode="lines", line=dict(color="#777777", width=2), hoverinfo="skip",
                        showlegend=False, row=1, col=1)
        fig.add_annotation(x=side * xmax * 0.7, y=ymax + pad * 0.5, text=name, showarrow=False, xref="x", yref="y")
    fig.add_scatter(x=np.arange(1, n_half_turns + 1), y=ke, mode="lines+markers", line=dict(color=PALETTE["elektrik"], shape="hv", width=3),
                    marker=dict(size=6), showlegend=False, row=1, col=2)
    dyn = len(fig.data)
    color = PALETTE["pozitif"]
    fig.add_scatter(x=[x_u[0]], y=[y_u[0]], mode="lines", line=dict(color=color, width=3), showlegend=False, hoverinfo="skip", row=1, col=1)
    fig.add_scatter(x=[x_u[0]], y=[y_u[0]], mode="markers", showlegend=False, hoverinfo="skip",
                    marker=dict(size=15, color=color, line=dict(width=2, color="white")), row=1, col=1)
    fig.add_scatter(x=[0], y=[ymax + pad * 0.5], mode="text", text=["← E"], textfont=dict(size=16, color=PALETTE["elektrik"]),
                    showlegend=False, hoverinfo="skip", row=1, col=1)
    fig.add_scatter(x=[1], y=[ke[0]], mode="markers", showlegend=False, marker=dict(size=13, color=PALETTE["akim"],
                    line=dict(width=2, color="white")), row=1, col=2)
    frames = []
    for k, p in enumerate(pts):
        half = int(idx[p])
        frames.append(go.Frame(name=str(k), traces=[dyn, dyn + 1, dyn + 2, dyn + 3], data=[
            go.Scatter(x=x_u[: p + 1], y=y_u[: p + 1]), go.Scatter(x=[x_u[p]], y=[y_u[p]]),
            go.Scatter(text=["← E" if half % 2 == 1 else "E →"]),        # çıkışta gelen yönde hızlandırır
            go.Scatter(x=[half], y=[ke[half - 1]])]))
    fig.frames = frames
    fig.update_xaxes(range=[-xmax * 1.05, xmax * 1.05], title_text=f"x ({label})", row=1, col=1)
    fig.update_yaxes(range=[ymin - 1.6 * pad, ymax + 1.6 * pad], title_text=f"y ({label})", scaleanchor="x", row=1, col=1)
    fig.update_xaxes(title_text="Yarım dönüş sayısı", row=1, col=2)
    fig.update_yaxes(title_text="E_k (keV)", row=1, col=2)
    apply_layout(fig, "", height=520)
    return add_play_controls(fig, frame_ms=70)


def hall_figure(current_a: float, b: float, density: float, thickness: float, width: float, electrons: bool = True,
                n_frames: int = 60, n_carriers: int = 36) -> go.Figure:
    """Hall etkisi: akım +x, B sayfaya doğru. Taşıyıcılar +y kenarına sapar, kenarlarda yük birikir ve
    Hall alanı Lorentz kuvvetini dengelediğinde sapma durur. V_H işareti taşıyıcı türünü belirler."""
    q = -E_CHARGE if electrons else E_CHARGE
    v_h_inf = hall.hall_voltage(current_a, b, density, q, thickness) * 1e3          # mV
    rng = np.random.default_rng(3)
    xs = rng.uniform(0.2, 5.8, n_carriers)
    ys = rng.uniform(0.25, 1.75, n_carriers)
    tau = 0.3                                                       # görsel birikim zaman sabiti (kare ölçeği)
    frames_xy = np.empty((n_frames, n_carriers, 2))
    direction = -1.0 if electrons else 1.0                          # elektron akıma ters yönde sürüklenir
    cur = np.stack([xs, ys], axis=1)
    for k in range(n_frames):
        frames_xy[k] = cur
        u = 0.045 * np.exp(-(k / n_frames) / tau)                   # +y yönündeki sapma hızı Hall alanıyla azalır
        cur = cur.copy()
        cur[:, 0] = (cur[:, 0] + direction * 0.07) % 6.0
        cur[:, 1] = np.minimum(cur[:, 1] + u, 1.85)
    acc = 1 - np.exp(-(np.arange(n_frames) / n_frames) / tau)
    sign_top = "−" if electrons else "+"
    sign_bot = "+" if electrons else "−"
    col_top = PALETTE["negatif"] if electrons else PALETTE["pozitif"]
    col_bot = PALETTE["pozitif"] if electrons else PALETTE["negatif"]
    fig = make_subplots(rows=2, cols=1, row_heights=[0.62, 0.38], vertical_spacing=0.14,
                        subplot_titles=("Yarı iletken şerit (akım → yönünde, B sayfaya doğru ⊗)", "Hall gerilimi V_H(t)"))
    fig.add_scatter(x=[0, 6, 6, 0, 0], y=[0, 0, 2, 2, 0], mode="lines", fill="toself", fillcolor="rgba(180,200,220,0.25)",
                    line=dict(color="#555555", width=3), hoverinfo="skip", showlegend=False, row=1, col=1)
    gx, gy = np.meshgrid(np.linspace(0.5, 5.5, 6), np.linspace(0.5, 1.5, 3))
    fig.add_scatter(x=gx.ravel(), y=gy.ravel(), mode="text", text=["×"] * gx.size, textfont=dict(color="#9ecae1", size=18),
                    hoverinfo="skip", showlegend=False, row=1, col=1)
    fig.add_annotation(x=3, y=2.35, ax=1.5, ay=2.35, xref="x", yref="y", axref="x", ayref="y", showarrow=True, arrowhead=3,
                       arrowwidth=3, text="I", font=dict(size=14))
    carriers = len(fig.data)
    fig.add_scatter(x=frames_xy[0, :, 0], y=frames_xy[0, :, 1], mode="markers", showlegend=False, hoverinfo="skip",
                    marker=dict(size=9, color=col_top if electrons else col_bot, line=dict(width=1, color="white")), row=1, col=1)
    edge_x = np.linspace(0.4, 5.6, 9)
    fig.add_scatter(x=edge_x, y=[2.0] * 9, mode="text", text=[sign_top] * 9, showlegend=False, hoverinfo="skip",
                    textfont=dict(color=col_top, size=8), row=1, col=1)
    fig.add_scatter(x=edge_x, y=[0.0] * 9, mode="text", text=[sign_bot] * 9, showlegend=False, hoverinfo="skip",
                    textfont=dict(color=col_bot, size=8), row=1, col=1)
    t = np.arange(n_frames) / n_frames
    fig.add_scatter(x=t, y=v_h_inf * (1 - np.exp(-t / tau)), mode="lines", line=dict(color=PALETTE["elektrik"], width=3),
                    showlegend=False, row=2, col=1)
    mark = len(fig.data)
    fig.add_scatter(x=[0], y=[0], mode="markers+text", text=[""], textposition="top center", showlegend=False,
                    marker=dict(size=12, color=PALETTE["akim"], line=dict(width=2, color="white")), row=2, col=1)
    frames = []
    for k in range(n_frames):
        size = 8 + 18 * acc[k]
        frames.append(go.Frame(name=str(k), traces=[carriers, carriers + 1, carriers + 2, mark], data=[
            go.Scatter(x=frames_xy[k, :, 0], y=frames_xy[k, :, 1]),
            go.Scatter(textfont=dict(color=col_top, size=size)), go.Scatter(textfont=dict(color=col_bot, size=size)),
            go.Scatter(x=[t[k]], y=[v_h_inf * acc[k]], text=[f"{v_h_inf * acc[k]:+.3g} mV"])]))
    fig.frames = frames
    fig.update_xaxes(range=[-0.2, 6.2], visible=False, row=1, col=1)
    fig.update_yaxes(range=[-0.3, 2.7], visible=False, scaleanchor="x", row=1, col=1)
    fig.update_xaxes(title_text="Zaman (göreli)", row=2, col=1)
    span = max(abs(v_h_inf), 1e-9)
    fig.update_yaxes(title_text="V_H (mV)", range=[-1.25 * span, 1.25 * span], row=2, col=1)
    apply_layout(fig, "", height=640)
    return add_play_controls(fig, frame_ms=60)
