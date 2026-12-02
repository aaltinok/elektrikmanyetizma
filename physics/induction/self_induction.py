"""Öz-indüksiyon — 11.2.4.9"""
from __future__ import annotations

import numpy as np

from physics.constants import MU_0
from physics.utils import require_nonzero, require_positive


def self_induced_emf(inductance: float, current_change: float, dt: float) -> float:
    """ε = −L ΔI/Δt (V)."""
    require_nonzero("Zaman aralığı", dt)
    return -inductance * current_change / dt


def solenoid_inductance(turns: int, area: float, length: float, mu_r: float = 1.0) -> float:
    """L = μ₀ μ_r N² A / ℓ (H)."""
    require_positive("Sarım sayısı", turns)
    require_positive("Kesit alanı", area)
    require_positive("Boy", length)
    return MU_0 * mu_r * turns**2 * area / length


def stored_energy(inductance: float, current_a: float) -> float:
    """U = ½ L I² (J)."""
    return 0.5 * inductance * current_a**2


def rl_time_constant(inductance: float, resistance: float) -> float:
    """τ = L / R (s)."""
    require_positive("Direnç", resistance)
    return inductance / resistance


def rl_growth_current(v0: float, resistance: float, inductance: float, t):
    """I(t) = (V₀/R)(1 − e^{−t/τ}): akımın kuruluşu."""
    tau = rl_time_constant(inductance, resistance)
    return v0 / resistance * (1.0 - np.exp(-np.asarray(t, dtype=float) / tau))


def rl_decay_current(i0: float, resistance: float, inductance: float, t):
    """Kaynak çıkarılınca I(t) = I₀ e^{−Rt/L}."""
    tau = rl_time_constant(inductance, resistance)
    return i0 * np.exp(-np.asarray(t, dtype=float) / tau)


def bulb_brightness(current_a, i_max: float):
    """Ampul parlaklığı ∝ P = I²R; en büyük akıma göre 0–1 bağıl değer."""
    require_positive("En büyük akım", i_max)
    return (np.asarray(current_a, dtype=float) / i_max) ** 2
