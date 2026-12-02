"""Elektriksel potansiyel enerji, potansiyel ve iş — 11.2.2.1, 11.2.2.3"""
from __future__ import annotations

from collections.abc import Sequence

import numpy as np

from physics.constants import K
from physics.utils import require_positive


def point_charge_potential(q: float, distance: float) -> float:
    """V = k q / r (V)."""
    require_positive("Uzaklık", distance)
    return K * q / distance


def potential_grid(x, y, charges: Sequence[tuple[float, float, float]], min_r: float = 1e-3):
    """Nokta yükler (q, x0, y0) için skaler potansiyel V(x, y) (V)."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    v = np.zeros_like(x)
    for q, x0, y0 in charges:
        v += K * q / np.maximum(np.hypot(x - x0, y - y0), min_r)
    return v


def potential_energy(q1: float, q2: float, distance: float) -> float:
    """U = k q₁ q₂ / r (J)."""
    require_positive("Uzaklık", distance)
    return K * q1 * q2 / distance


def work_by_field(q: float, v_start: float, v_end: float) -> float:
    """Alanın yaptığı iş: W = q (V_i − V_s) (J)."""
    return q * (v_start - v_end)


def external_work(q: float, v_start: float, v_end: float) -> float:
    """Yükü yavaşça taşıyan dış etkenin işi: ΔU = q ΔV (J)."""
    return q * (v_end - v_start)
