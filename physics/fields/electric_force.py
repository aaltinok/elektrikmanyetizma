"""Elektriksel kuvvet (Coulomb) — 11.2.1.1"""
from __future__ import annotations

from collections.abc import Sequence

import numpy as np

from physics.constants import K
from physics.utils import require_positive


def coulomb_force(q1: float, q2: float, distance: float) -> float:
    """F = k q₁ q₂ / r². Pozitif: itme, negatif: çekme."""
    require_positive("Uzaklık", distance)
    return K * q1 * q2 / distance**2


def net_force_on(q: float, position: tuple[float, float],
                 charges: Sequence[tuple[float, float, float]]) -> tuple[float, float]:
    """(x, y) konumundaki q yüküne diğer yüklerin (qi, xi, yi) bileşke kuvveti."""
    fx = fy = 0.0
    for qi, xi, yi in charges:
        dx, dy = position[0] - xi, position[1] - yi
        r = float(np.hypot(dx, dy))
        require_positive("Uzaklık", r)
        f = K * q * qi / r**2
        fx += f * dx / r
        fy += f * dy / r
    return fx, fy


def force_nature(q1: float, q2: float) -> str:
    """Kuvvetin türü."""
    return "itme" if q1 * q2 > 0 else "çekme"
