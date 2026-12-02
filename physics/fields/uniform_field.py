"""Düzgün elektrik alan ve paralel levhalar — 11.2.2.2, 11.2.3.1, 11.2.3.2"""
from __future__ import annotations

import numpy as np

from physics.constants import EPSILON_0
from physics.utils import require_positive


def field_strength(voltage: float, distance: float) -> float:
    """E = V / d (V/m)."""
    require_positive("Levha aralığı", distance)
    return voltage / distance


def potential_difference(field: float, distance: float) -> float:
    """V = E · d (V)."""
    return field * distance


def potential_at(field: float, x, v0: float = 0.0):
    """Pozitif levhadan x uzaklıktaki potansiyel: V(x) = V₀ − E x."""
    return v0 - field * np.asarray(x, dtype=float)


def plate_field_from_charge_density(sigma: float) -> float:
    """Sonsuz levhalar arası alan: E = σ / ε₀ (V/m)."""
    return sigma / EPSILON_0


def work_in_uniform_field(q: float, field: float, displacement: float) -> float:
    """Alan doğrultusundaki yer değiştirmede iş: W = q E d (J)."""
    return q * field * displacement
