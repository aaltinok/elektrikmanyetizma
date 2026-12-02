"""Sığa — 11.2.3.4, 11.2.3.5"""
from __future__ import annotations

from collections.abc import Sequence

from physics.constants import EPSILON_0
from physics.utils import require_positive


def capacitance(area: float, distance: float, eps_r: float = 1.0) -> float:
    """Paralel levhalı sığaç: C = ε₀ ε_r A / d (F)."""
    require_positive("Levha alanı", area)
    require_positive("Levha aralığı", distance)
    require_positive("Bağıl geçirgenlik", eps_r)
    return EPSILON_0 * eps_r * area / distance


def charge(c: float, voltage: float) -> float:
    """Q = C V (C)."""
    return c * voltage


def stored_energy(c: float, voltage: float) -> float:
    """U = ½ C V² (J)."""
    return 0.5 * c * voltage**2


def series_capacitance(caps: Sequence[float]) -> float:
    """1/C = Σ 1/Cᵢ."""
    if not caps:
        raise ValueError("En az bir sığaç gerekir.")
    for c in caps:
        require_positive("Sığa", c)
    return 1.0 / sum(1.0 / c for c in caps)


def parallel_capacitance(caps: Sequence[float]) -> float:
    """C = Σ Cᵢ."""
    if not caps:
        raise ValueError("En az bir sığaç gerekir.")
    for c in caps:
        require_positive("Sığa", c)
    return float(sum(caps))


def slab_capacitance(area: float, distance: float, eps_r: float, fraction: float) -> float:
    """Levha boyunun ``fraction`` kadarını dolduran dielektrik: paralel birleşim,
    C = ε₀A/d · [(1 − f) + ε_r f]."""
    if not 0.0 <= fraction <= 1.0:
        raise ValueError("Dolgu oranı 0 ile 1 arasında olmalıdır.")
    full = capacitance(area, distance, 1.0)
    require_positive("Bağıl geçirgenlik", eps_r)
    return full * ((1.0 - fraction) + eps_r * fraction)


def slab_states(area: float, distance: float, eps_r: float, fraction: float, v0: float, battery_connected: bool) -> dict:
    """Dielektrik kayarken (C, Q, V, U) değerleri.

    Pil bağlıysa V = V₀ sabit (Q, U artar); pil yoksa Q sabit (V, U azalır).
    """
    c0 = capacitance(area, distance, 1.0)
    c = slab_capacitance(area, distance, eps_r, fraction)
    if battery_connected:
        v, q = v0, c * v0
    else:
        q = c0 * v0
        v = q / c
    return {"C": c, "Q": q, "V": v, "U": 0.5 * c * v**2}
