"""Alternatif akım temelleri — 11.2.5.1, 11.2.5.2"""
from __future__ import annotations

import numpy as np

from physics.utils import require_positive


def angular_frequency(frequency: float) -> float:
    """ω = 2π f (rad/s)."""
    require_positive("Frekans", frequency)
    return 2 * np.pi * frequency


def period(frequency: float) -> float:
    """T = 1 / f (s)."""
    require_positive("Frekans", frequency)
    return 1.0 / frequency


def sinusoid(peak: float, frequency: float, t, phase_rad: float = 0.0):
    """x(t) = x_maks sin(ωt + φ)."""
    return peak * np.sin(angular_frequency(frequency) * np.asarray(t, dtype=float) + phase_rad)


def rms(peak: float) -> float:
    """x_etkin = x_maks / √2."""
    return abs(peak) / np.sqrt(2.0)


def peak_from_rms(value_rms: float) -> float:
    """x_maks = √2 · x_etkin."""
    return abs(value_rms) * np.sqrt(2.0)


def mean_power_resistive(v_rms: float, resistance: float) -> float:
    """Dirençte ortalama güç: P = V_etkin² / R (W). Aynı etkin değerli DC ile eşit ısıtma."""
    require_positive("Direnç", resistance)
    return v_rms**2 / resistance


def dc_equivalent_waveforms(v_peak: float, frequency: float, cycles: int = 3, n: int = 600):
    """AC–DC karşılaştırması: (t, v_ac, v_dc_eşdeğer) dizileri."""
    t = np.linspace(0.0, cycles / frequency, n)
    return t, sinusoid(v_peak, frequency, t), np.full_like(t, rms(v_peak))
