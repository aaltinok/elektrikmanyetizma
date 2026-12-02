"""Manyetik alan kaynakları: tel, halka, bobin — 11.2.4.1, 11.2.4.2"""
from __future__ import annotations

import numpy as np

from physics.constants import MU_0
from physics.utils import require_positive


def wire_field(current_a: float, distance: float) -> float:
    """Düz tel: B = μ₀ I / (2π r) (T)."""
    require_positive("Uzaklık", distance)
    return MU_0 * abs(current_a) / (2 * np.pi * distance)


def loop_center_field(current_a: float, radius: float, turns: int = 1) -> float:
    """Dairesel halka merkezi: B = μ₀ N I / (2R) (T)."""
    require_positive("Yarıçap", radius)
    require_positive("Sarım sayısı", turns)
    return MU_0 * turns * abs(current_a) / (2 * radius)


def loop_axis_field(current_a: float, radius: float, z, turns: int = 1):
    """Halka ekseni üzerinde z uzaklığında: B = μ₀ N I R² / (2 (R²+z²)^{3/2})."""
    require_positive("Yarıçap", radius)
    z = np.asarray(z, dtype=float)
    return MU_0 * turns * abs(current_a) * radius**2 / (2 * (radius**2 + z**2) ** 1.5)


def turns_per_meter(turns: int, length: float) -> float:
    """n = N / ℓ (sarım/m)."""
    require_positive("Boy", length)
    return turns / length


def solenoid_field(current_a: float, n_per_meter: float) -> float:
    """Uzun bobin içi: B = μ₀ n I (T)."""
    require_positive("Sarım yoğunluğu", n_per_meter)
    return MU_0 * n_per_meter * abs(current_a)
