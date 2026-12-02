"""Alan akış parçacıkları: vektör alanın yönünü ve şiddetini hareketle gösterir (11.2.1.2, 10.1.4.1)"""
from __future__ import annotations

from collections.abc import Callable, Sequence

import numpy as np
import plotly.graph_objects as go

from physics.fields.electric_field import field_vector
from physics.magnetism_10.wire_field import field_grid
from viz.animations._common import add_play_controls
from viz.style import PALETTE, apply_layout

FieldFn = Callable[[np.ndarray, np.ndarray], tuple[np.ndarray, np.ndarray]]


def _unit_step(field: FieldFn, pos: np.ndarray, h: float) -> np.ndarray:
    """Birim alan yönünde RK4 adımı (çember gibi kapalı eğrilerde yarıçapı korur)."""
    def unit(p):
        fx, fy = field(p[:, 0], p[:, 1])
        mag = np.hypot(fx, fy)
        mag = np.where(mag == 0, 1.0, mag)
        return np.stack([fx / mag, fy / mag], axis=1)
    k1 = unit(pos)
    k2 = unit(pos + 0.5 * h * k1)
    k3 = unit(pos + 0.5 * h * k2)
    k4 = unit(pos + h * k3)
    return pos + h / 6.0 * (k1 + 2 * k2 + 2 * k3 + k4)


def simulate_flow(field: FieldFn, seeds: np.ndarray, extent: float, n_frames: int, steps_per_frame: int,
                  step: float, sinks: Sequence[tuple[float, float]] = (), sink_radius: float = 0.1,
                  direction: float = 1.0, max_age: int | None = None) -> np.ndarray:
    """Parçacık konumları (n_frames, N, 2). Alan dışına çıkan, yutağa (negatif yük) ulaşan ya da yaşlanan
    parçacık kendi başlangıç noktasına döner."""
    pos = np.array(seeds, dtype=float)
    age = np.zeros(len(pos), dtype=int)

    def sign_field(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        fx, fy = field(x, y)
        return direction * fx, direction * fy

    out = np.empty((n_frames, *pos.shape))
    for k in range(n_frames):
        out[k] = pos
        for _ in range(steps_per_frame):
            pos = _unit_step(sign_field, pos, step)
            age += 1
            dead = (np.abs(pos) > extent).any(axis=1)
            for sx, sy in sinks:
                dead |= np.hypot(pos[:, 0] - sx, pos[:, 1] - sy) < sink_radius
            if max_age is not None:
                dead |= age > max_age
            pos[dead] = seeds[dead]
            age[dead] = 0
    return out


def _flow_figure(frames_xy: np.ndarray, extent: float, title: str, charge_traces=()) -> go.Figure:
    fig = go.Figure()
    for tr in charge_traces:
        fig.add_trace(tr)
    fig.add_scatter(x=frames_xy[0, :, 0], y=frames_xy[0, :, 1], mode="markers", name="Parçacıklar",
                    marker=dict(size=6, color=PALETTE["vurgu"], line=dict(width=0.5, color="black"), opacity=0.9),
                    hoverinfo="skip", showlegend=False)
    idx = len(fig.data) - 1
    fig.frames = [go.Frame(data=[go.Scatter(x=f[:, 0], y=f[:, 1])], traces=[idx], name=str(k))
                  for k, f in enumerate(frames_xy)]
    fig.update_xaxes(range=[-extent, extent], title_text="x (m)", scaleanchor="y")
    fig.update_yaxes(range=[-extent, extent], title_text="y (m)")
    apply_layout(fig, title, height=520)
    return add_play_controls(fig, frame_ms=45)


def electric_flow_figure(charges: Sequence[tuple[float, float, float]], extent: float = 2.0, n_frames: int = 60,
                         seeds_per_charge: int = 14) -> go.Figure:
    """Elektrik alanda akan parçacıklar: pozitif yükten çıkıp negatif yüke (veya sonsuza) gider."""
    charges = [(q, x, y) for q, x, y in charges if q != 0]
    if not charges:
        raise ValueError("En az bir sıfırdan farklı yük gerekir.")
    positives = [c for c in charges if c[0] > 0]
    direction = 1.0 if positives else -1.0
    sources = positives or [c for c in charges if c[0] < 0]
    sinks = [(x, y) for q, x, y in charges if q * direction < 0]
    rng = np.random.default_rng(7)
    seeds = []
    for q, x, y in sources:
        ang = np.linspace(0, 2 * np.pi, seeds_per_charge, endpoint=False) + rng.uniform(0, 0.4)
        seeds += [(x + 0.12 * np.cos(a), y + 0.12 * np.sin(a)) for a in ang]
    seeds = np.array(seeds)
    # her parçacığa farklı yaş (başlangıç) vererek akışı sürekli görünür kılar
    field: FieldFn = lambda x, y: field_vector(x, y, charges)  # noqa: E731
    warm = simulate_flow(field, seeds, extent, 1, 0, 0.03 * extent, sinks, direction=direction)[0]
    frames = simulate_flow(field, warm, extent, n_frames, 3, 0.02 * extent, sinks, direction=direction, max_age=260)
    traces = [go.Scatter(x=[x], y=[y], mode="markers+text", text=["+" if q > 0 else "−"],
                         textfont=dict(color="white", size=15),
                         marker=dict(size=24, color=PALETTE["pozitif"] if q > 0 else PALETTE["negatif"]),
                         showlegend=False, hoverinfo="skip") for q, x, y in charges]
    return _flow_figure(frames, extent, "Elektrik alan akışı", traces)


def magnetic_flow_figure(wires: Sequence[tuple[float, float, float]], extent: float = 0.3, n_frames: int = 60,
                         per_ring: int = 10) -> go.Figure:
    """Düz tellerin manyetik alanında dönen parçacıklar (çizgiler kapalıdır). I>0: ⊙, I<0: ⊗."""
    wires = [(x, y, i) for x, y, i in wires if i != 0]
    if not wires:
        raise ValueError("En az bir sıfırdan farklı akım gerekir.")
    seeds = []
    for x0, y0, _ in wires:
        for r in (0.35, 0.6, 0.85):
            ang = np.linspace(0, 2 * np.pi, per_ring, endpoint=False)
            seeds += [(x0 + r * extent * 0.5 * np.cos(a), y0 + r * extent * 0.5 * np.sin(a)) for a in ang]
    seeds = np.array(seeds)
    field: FieldFn = lambda x, y: field_grid(x, y, wires, min_r=extent / 40)  # noqa: E731
    frames = simulate_flow(field, seeds, extent, n_frames, 3, 0.012 * extent)
    traces = [go.Scatter(x=[x], y=[y], mode="markers+text", text=["•" if i > 0 else "×"], textposition="middle center",
                         textfont=dict(size=16), marker=dict(size=22, color="white", line=dict(width=2, color="black")),
                         showlegend=False, hoverinfo="skip") for x, y, i in wires]
    return _flow_figure(frames, extent, "Manyetik alan akışı (tel çevresinde dönüş)", traces)
