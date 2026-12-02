"""Düzgün elektrik alanda yüklü parçacık — 11.2.3.3"""
from __future__ import annotations

import numpy as np

from physics.utils import require_positive


def acceleration(q: float, field: float, mass: float) -> float:
    """a = q E / m (m/s²)."""
    require_positive("Kütle", mass)
    return q * field / mass


def speed_after_potential(q: float, mass: float, voltage: float) -> float:
    """Durgun halden V potansiyel farkıyla hızlanma: v = √(2|q|V / m)."""
    require_positive("Kütle", mass)
    return float(np.sqrt(2 * abs(q) * abs(voltage) / mass))


def trajectory(q: float, mass: float, field: float, v0: float, length: float,
               n: int = 200) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Alana dik v₀ ile giren parçacığın yörüngesi: (t, x, y).

    x = v₀ t,  y = ½ a t²  (y alan doğrultusu, a = qE/m).
    """
    require_positive("İlk hız", v0)
    require_positive("Levha boyu", length)
    a = acceleration(q, field, mass)
    t_exit = length / v0
    t = np.linspace(0.0, t_exit, n)
    return t, v0 * t, 0.5 * a * t**2


def exit_deflection(q: float, mass: float, field: float, v0: float, length: float) -> float:
    """Levhalardan çıkışta sapma: y = q E ℓ² / (2 m v₀²)."""
    require_positive("İlk hız", v0)
    return acceleration(q, field, mass) * length**2 / (2 * v0**2)
