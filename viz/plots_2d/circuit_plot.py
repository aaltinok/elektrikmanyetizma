"""Devre şeması — 10.1.2.1, 10.1.2.2"""
from __future__ import annotations

from collections.abc import Sequence

import numpy as np
import plotly.graph_objects as go

from viz.style import PALETTE, apply_layout


def _zigzag(x0: float, y0: float, x1: float, y1: float, n: int = 6, amp: float = 0.07):
    """İki nokta arasında direnç sembolü (zigzag) koordinatları."""
    t = np.linspace(0, 1, 2 * n + 1)
    xs = x0 + (x1 - x0) * t
    ys = y0 + (y1 - y0) * t
    off = np.zeros_like(t)
    off[1:-1:2] = amp
    off[2:-1:2] = -amp
    if abs(x1 - x0) >= abs(y1 - y0):   # yatay
        ys = ys + off
    else:                              # dikey
        xs = xs + off
    return xs, ys


def circuit_figure(kind: str, emf: float, resistors: Sequence[float],
                   currents: Sequence[float] | None = None,
                   resistor_colors: Sequence[str] | None = None) -> go.Figure:
    """Seri ('seri') veya paralel ('paralel') devre şeması.

    ``currents``: seri için tek değer ya da kol akımları; çizgi kalınlığı akımla ölçeklenir.
    ``resistor_colors``: her direnç için çizgi rengi (varsayılan: sabit renk).
    """
    if kind not in ("seri", "paralel"):
        raise ValueError("kind 'seri' veya 'paralel' olmalıdır.")
    n = len(resistors)
    fig = go.Figure()

    def rcolor(k: int) -> str:
        return resistor_colors[k] if resistor_colors else PALETTE["elektrik"]

    top, bot = 1.0, 0.0
    cmax = max((abs(c) for c in currents), default=1.0) if currents else 1.0

    def lw(c):
        return 2.0 + 5.0 * abs(c) / cmax if currents and cmax > 0 else 3.0

    right = max(2.0, 1.4 * n + 0.8)
    # Üreteç (sol kenar)
    fig.add_scatter(x=[0, 0], y=[bot, 0.42], mode="lines", line=dict(color="black", width=3), showlegend=False,
                    hoverinfo="skip")
    fig.add_scatter(x=[-0.18, 0.18], y=[0.42, 0.42], mode="lines", line=dict(color="black", width=6),
                    showlegend=False, hoverinfo="skip")
    fig.add_scatter(x=[-0.09, 0.09], y=[0.58, 0.58], mode="lines", line=dict(color="black", width=3),
                    showlegend=False, hoverinfo="skip")
    fig.add_scatter(x=[0, 0], y=[0.58, top], mode="lines", line=dict(color="black", width=3),
                    showlegend=False, hoverinfo="skip")
    fig.add_annotation(x=-0.3, y=0.5, text=f"ε = {emf:g} V", showarrow=False, xanchor="right")
    fig.add_annotation(x=0.28, y=0.66, text="+", showarrow=False, font=dict(size=16, color=PALETTE["pozitif"]))

    if kind == "seri":
        xs_nodes = np.linspace(0.5, right - 0.5, n)
        fig.add_scatter(x=[0, xs_nodes[0] - 0.4], y=[top, top], mode="lines",
                        line=dict(color=PALETTE["akim"], width=lw(currents[0]) if currents else 3),
                        showlegend=False, hoverinfo="skip")
        for k, (xc, r) in enumerate(zip(xs_nodes, resistors)):
            zx, zy = _zigzag(xc - 0.4, top, xc + 0.4, top)
            fig.add_scatter(x=zx, y=zy, mode="lines", line=dict(color=rcolor(k), width=4),
                            showlegend=False, hoverinfo="skip")
            fig.add_annotation(x=xc, y=top + 0.2, text=f"R{k + 1} = {r:g} Ω", showarrow=False)
            nxt = xs_nodes[k + 1] - 0.4 if k + 1 < n else right
            fig.add_scatter(x=[xc + 0.4, nxt], y=[top, top], mode="lines",
                            line=dict(color=PALETTE["akim"], width=lw(currents[0]) if currents else 3),
                            showlegend=False, hoverinfo="skip")
        fig.add_scatter(x=[right, right, 0], y=[top, bot, bot], mode="lines",
                        line=dict(color=PALETTE["akim"], width=lw(currents[0]) if currents else 3),
                        showlegend=False, hoverinfo="skip")
        if currents:
            fig.add_annotation(x=right / 2, y=bot - 0.18, text=f"I = {currents[0]:.3g} A", showarrow=False)
    else:
        xs_branch = np.linspace(1.0, right - 0.6, n)
        for rail in (top, bot):
            fig.add_scatter(x=[0, right - 0.6 + 0.4], y=[rail, rail], mode="lines",
                            line=dict(color=PALETTE["akim"], width=3), showlegend=False, hoverinfo="skip")
        for k, (xb, r) in enumerate(zip(xs_branch, resistors)):
            fig.add_scatter(x=[xb, xb], y=[top, top - 0.22], mode="lines",
                            line=dict(color=PALETTE["akim"], width=lw(currents[k]) if currents else 3),
                            showlegend=False, hoverinfo="skip")
            zx, zy = _zigzag(xb, top - 0.22, xb, bot + 0.22, n=5, amp=0.07)
            fig.add_scatter(x=zx, y=zy, mode="lines", line=dict(color=rcolor(k), width=4),
                            showlegend=False, hoverinfo="skip")
            fig.add_scatter(x=[xb, xb], y=[bot + 0.22, bot], mode="lines",
                            line=dict(color=PALETTE["akim"], width=lw(currents[k]) if currents else 3),
                            showlegend=False, hoverinfo="skip")
            label = f"R{k + 1} = {r:g} Ω" + (f"<br>I = {currents[k]:.3g} A" if currents else "")
            fig.add_annotation(x=xb + 0.12, y=0.5, text=label, showarrow=False, xanchor="left")
    fig.update_xaxes(visible=False, range=[-1.6, right + 0.6], scaleanchor="y", scaleratio=1)
    fig.update_yaxes(visible=False, range=[-0.5, 1.5])
    return apply_layout(fig, f"{'Seri' if kind == 'seri' else 'Paralel'} devre şeması", height=300)


_DOTS_PER_UNIT = 5.0     # birim uzunluktaki nokta sayısı (tüm kollarda aynı yoğunluk)
_MAX_SHIFT = 3           # animasyon boyunca en hızlı kolda kayılacak nokta aralığı sayısı


def _geometry(kind: str, n: int) -> tuple[float, np.ndarray]:
    """circuit_figure ile aynı yerleşim: (sağ kenar, direnç/kol konumları)."""
    right = max(2.0, 1.4 * n + 0.8)
    xs = np.linspace(0.5, right - 0.5, n) if kind == "seri" else np.linspace(1.0, right - 0.6, n)
    return right, xs


def flow_segments(kind: str, resistors: Sequence[float], currents: Sequence[float]):
    """Akımın taşındığı doğru parçaları: [(başlangıç, bitiş, akım)] (geleneksel akım, saat yönü).

    Paralel devrede ray parçalarının akımı, kolların ayrılmasıyla kademeli azalır (kirchhoff düğüm yasası).
    """
    n = len(resistors)
    right, xs = _geometry(kind, n)
    if kind == "seri":
        i = abs(currents[0])
        return [((0, 1), (right, 1), i), ((right, 1), (right, 0), i), ((right, 0), (0, 0), i), ((0, 0), (0, 1), i)]
    i_branch = [abs(c) for c in currents]
    total = sum(i_branch)
    junctions = [0.0, *xs]
    segs = [((0, 0), (0, 1), total)]
    remaining = total
    for j in range(n):
        segs.append(((junctions[j], 1), (junctions[j + 1], 1), remaining))          # üst ray
        segs.append(((junctions[j + 1], 0), (junctions[j], 0), remaining))          # alt ray
        segs.append(((junctions[j + 1], 1), (junctions[j + 1], 0), i_branch[j]))    # kol
        remaining -= i_branch[j]
    return segs


def _dots(segments, i_ref: float):
    """Her parça için noktaların (başlangıç, vektör, faz, kayma) bilgileri."""
    starts, vecs, phases, shifts = [], [], [], []
    for (p0, p1), current in ((s[:2], s[2]) for s in segments):
        length = float(np.hypot(p1[0] - p0[0], p1[1] - p0[1]))
        count = max(1, int(round(length * _DOTS_PER_UNIT)))
        rel = current / i_ref if i_ref > 0 else 0.0
        m = 0 if current <= 1e-12 else max(1, int(round(rel * _MAX_SHIFT)))   # tam aralık katı → kesintisiz döngü
        for k in range(count):
            starts.append(p0)
            vecs.append((p1[0] - p0[0], p1[1] - p0[1]))
            phases.append(k / count)
            shifts.append(m / count)
    return np.array(starts, float), np.array(vecs, float), np.array(phases), np.array(shifts)


def circuit_flow_figure(kind: str, emf: float, resistors: Sequence[float], currents: Sequence[float],
                        n_frames: int = 40) -> go.Figure:
    """Canlı akım: noktalar iletkenler boyunca akar (hız ∝ akım); direnç rengi ısınmayı (I²R) gösterir."""
    from plotly.colors import sample_colorscale

    from viz.animations._common import add_play_controls

    if kind not in ("seri", "paralel"):
        raise ValueError("kind 'seri' veya 'paralel' olmalıdır.")
    cur = [abs(c) for c in currents]
    branch_i = cur * len(resistors) if kind == "seri" else cur
    heat = np.array([i**2 * r for i, r in zip(branch_i, resistors)], dtype=float)
    frac = heat / heat.max() if heat.max() > 0 else np.zeros_like(heat)
    colors = sample_colorscale("YlOrRd", list(0.15 + 0.85 * frac))
    fig = circuit_figure(kind, emf, resistors, currents, resistor_colors=colors)
    segments = flow_segments(kind, resistors, currents)
    i_ref = max(s[2] for s in segments)
    starts, vecs, phases, shifts = _dots(segments, i_ref)

    def positions(k: int):
        u = (phases + shifts * k / n_frames) % 1.0
        pos = starts + vecs * u[:, None]
        return pos[:, 0], pos[:, 1]

    x0, y0 = positions(0)
    fig.add_scatter(x=x0, y=y0, mode="markers", marker=dict(size=7, color=PALETTE["akim"],
                    line=dict(width=1, color="white")), name="Akım (geleneksel yön)", hoverinfo="skip", showlegend=False)
    dot_trace = len(fig.data) - 1
    fig.frames = [go.Frame(data=[go.Scatter(x=positions(k)[0], y=positions(k)[1])], traces=[dot_trace], name=str(k))
                  for k in range(n_frames)]
    fig.add_annotation(x=0.99, y=0.02, xref="paper", yref="paper", xanchor="right", showarrow=False,
                       text="Noktalar: geleneksel akım · Direnç rengi: ısınma (I²R)", font=dict(size=11))
    fig.update_layout(title=dict(text=fig.layout.title.text + " — canlı akım"), height=430)
    return add_play_controls(fig, frame_ms=60, with_slider=True)
