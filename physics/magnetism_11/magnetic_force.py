"""Manyetik kuvvet — 11.2.4.3"""
from __future__ import annotations

import numpy as np

from physics.constants import MU_0
from physics.utils import require_positive


def force_on_wire(b: float, current_a: float, length: float, angle_deg: float = 90.0) -> float:
    """F = B I ℓ sinθ (N); θ, tel ile B arasındaki açı."""
    require_positive("Tel boyu", length)
    return abs(b * current_a * length * np.sin(np.radians(angle_deg)))


def force_on_charge(q: float, v: float, b: float, angle_deg: float = 90.0) -> float:
    """F = |q| v B sinθ (N)."""
    return abs(q) * abs(v) * abs(b) * abs(np.sin(np.radians(angle_deg)))


def force_vector(q: float, v_vec, b_vec) -> np.ndarray:
    """F = q (v × B)."""
    return q * np.cross(np.asarray(v_vec, dtype=float), np.asarray(b_vec, dtype=float))


def force_between_parallel_wires(i1: float, i2: float, distance: float, length: float = 1.0) -> float:
    """F = μ₀ I₁ I₂ ℓ / (2π d) (N)."""
    require_positive("Tel aralığı", distance)
    return MU_0 * abs(i1 * i2) * length / (2 * np.pi * distance)


def wires_interaction(i1: float, i2: float) -> str:
    """Paralel tellerin etkileşimi: aynı yönlü akımlar çeker."""
    return "birbirini çeker" if i1 * i2 > 0 else "birbirini iter"
