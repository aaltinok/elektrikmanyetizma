"""Elektrik alanı — 11.2.1.2"""
from __future__ import annotations

from collections.abc import Sequence

import numpy as np

from physics.constants import K
from physics.utils import require_positive


def point_charge_field(q: float, distance: float) -> float:
    """E = k |q| / r² (N/C)."""
    require_positive("Uzaklık", distance)
    return K * abs(q) / distance**2


def field_vector(x, y, charges: Sequence[tuple[float, float, float]], min_r: float = 1e-3):
    """Nokta yükler (q, x0, y0) için (Ex, Ey) bileşenleri (N/C); dizi girdisi desteklenir."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    ex = np.zeros_like(x)
    ey = np.zeros_like(y)
    for q, x0, y0 in charges:
        dx, dy = x - x0, y - y0
        r = np.maximum(np.hypot(dx, dy), min_r)
        scale = K * q / r**3
        ex += scale * dx
        ey += scale * dy
    return ex, ey


def field_magnitude(x, y, charges: Sequence[tuple[float, float, float]]):
    """|E| (N/C)."""
    ex, ey = field_vector(x, y, charges)
    return np.hypot(ex, ey)


def force_on_test_charge(q_test: float, e_vector: tuple[float, float]) -> tuple[float, float]:
    """F = q E."""
    return q_test * e_vector[0], q_test * e_vector[1]
