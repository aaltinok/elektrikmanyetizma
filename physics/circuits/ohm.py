"""Ohm Yasası hesaplamaları — 10.1.2.1"""
from __future__ import annotations

import numpy as np

from physics.utils import require_nonzero, require_positive


def current(voltage: float, resistance: float) -> float:
    """I = V / R"""
    require_nonzero("Direnç", resistance, "Direnç sıfır olamaz.")
    return voltage / resistance


def voltage(current: float, resistance: float) -> float:
    """V = I · R"""
    return current * resistance


def resistance(voltage: float, current: float) -> float:
    """R = V / I"""
    require_nonzero("Akım", current, "Akım sıfır olamaz.")
    return voltage / current


def vi_curve(resistance_ohm: float, v_max: float, n: int = 50) -> tuple[np.ndarray, np.ndarray]:
    """Omik bir direncin V–I verisi: (V, I) dizileri."""
    require_positive("Direnç", resistance_ohm)
    require_positive("Maksimum gerilim", v_max)
    v = np.linspace(0.0, v_max, n)
    return v, v / resistance_ohm
