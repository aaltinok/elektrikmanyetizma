"""LC ve seri RLC serbest salınımı: sığaç ↔ bobin enerji alışverişi — 11.2.5.4"""
from __future__ import annotations

import numpy as np

from physics.utils import require_non_negative, require_positive


def natural_angular_frequency(inductance: float, capacitance: float) -> float:
    """ω₀ = 1/√(LC) (rad/s)."""
    require_positive("Endüktans", inductance)
    require_positive("Sığa", capacitance)
    return 1.0 / np.sqrt(inductance * capacitance)


def critical_resistance(inductance: float, capacitance: float) -> float:
    """Kritik sönüm direnci R_k = 2√(L/C) (Ω); R < R_k ise salınım vardır."""
    require_positive("Endüktans", inductance)
    require_positive("Sığa", capacitance)
    return 2.0 * np.sqrt(inductance / capacitance)


def damped_angular_frequency(resistance: float, inductance: float, capacitance: float) -> float:
    """ω_d = √(ω₀² − γ²), γ = R/(2L). Aşırı sönümlüyse ValueError."""
    require_non_negative("Direnç", resistance)
    w0 = natural_angular_frequency(inductance, capacitance)
    gamma = resistance / (2.0 * inductance)
    if gamma >= w0:
        raise ValueError("Aşırı sönümlü devre: salınım yoktur (R ≥ 2√(L/C)).")
    return float(np.sqrt(w0**2 - gamma**2))


def charge(t, q0: float, inductance: float, capacitance: float, resistance: float = 0.0):
    """Sığaç yükü q(t); q(0) = q₀ ve i(0) = 0: q = q₀ e^{−γt}(cos ω_d t + (γ/ω_d) sin ω_d t)."""
    wd = damped_angular_frequency(resistance, inductance, capacitance)
    gamma = resistance / (2.0 * inductance)
    t = np.asarray(t, dtype=float)
    return q0 * np.exp(-gamma * t) * (np.cos(wd * t) + gamma / wd * np.sin(wd * t))


def current(t, q0: float, inductance: float, capacitance: float, resistance: float = 0.0):
    """Boşalma akımı i(t) = −dq/dt = q₀ (ω₀²/ω_d) e^{−γt} sin ω_d t (A); sığaç boşalırken pozitiftir."""
    wd = damped_angular_frequency(resistance, inductance, capacitance)
    w0 = natural_angular_frequency(inductance, capacitance)
    gamma = resistance / (2.0 * inductance)
    t = np.asarray(t, dtype=float)
    return q0 * w0**2 / wd * np.exp(-gamma * t) * np.sin(wd * t)


def energies(t, q0: float, inductance: float, capacitance: float, resistance: float = 0.0):
    """(U_C, U_L) = (q²/2C, ½Li²) dizileri (J). R = 0 ise toplamları sabittir."""
    q = charge(t, q0, inductance, capacitance, resistance)
    i = current(t, q0, inductance, capacitance, resistance)
    return q**2 / (2.0 * capacitance), 0.5 * inductance * i**2
