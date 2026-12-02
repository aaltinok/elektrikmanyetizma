"""Sığaç işlevi: RC devresinde yüklenme ve boşalma — 11.2.3.6"""
from __future__ import annotations

import numpy as np

from physics.utils import require_positive


def time_constant(resistance: float, capacitance: float) -> float:
    """τ = R C (s)."""
    require_positive("Direnç", resistance)
    require_positive("Sığa", capacitance)
    return resistance * capacitance


def charging_voltage(v0: float, resistance: float, capacitance: float, t):
    """V_C(t) = V₀ (1 − e^{−t/τ})."""
    tau = time_constant(resistance, capacitance)
    return v0 * (1.0 - np.exp(-np.asarray(t, dtype=float) / tau))


def discharging_voltage(v0: float, resistance: float, capacitance: float, t):
    """V_C(t) = V₀ e^{−t/τ}."""
    tau = time_constant(resistance, capacitance)
    return v0 * np.exp(-np.asarray(t, dtype=float) / tau)


def charging_current(v0: float, resistance: float, capacitance: float, t):
    """I(t) = (V₀/R) e^{−t/τ}."""
    tau = time_constant(resistance, capacitance)
    return v0 / resistance * np.exp(-np.asarray(t, dtype=float) / tau)
