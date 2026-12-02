"""Elektromotor kuvvet (EMK) — 11.2.4.11"""
from __future__ import annotations

import numpy as np

from physics.utils import require_positive


def motional_emf(b: float, length: float, v: float, angle_deg: float = 90.0) -> float:
    """Hareketli iletken: ε = B ℓ v sinθ (V)."""
    require_positive("Boy", length)
    return b * length * v * float(np.sin(np.radians(angle_deg)))


def rod_on_rails(b: float, length: float, v: float, resistance: float) -> dict:
    """Raylar üzerinde kayan çubuk: EMK, akım, manyetik kuvvet ve güç."""
    require_positive("Direnç", resistance)
    emf = motional_emf(b, length, v)
    i = emf / resistance
    return {"emf": emf, "current": i, "force": b * i * length, "power": emf * i}


def generator_emf(turns: int, b: float, area: float, omega: float, t):
    """Jeneratör: ε(t) = N B A ω sin(ωt)."""
    return turns * b * area * omega * np.sin(omega * np.asarray(t, dtype=float))


def generator_peak_emf(turns: int, b: float, area: float, omega: float) -> float:
    """ε_maks = N B A ω."""
    return turns * b * area * omega
