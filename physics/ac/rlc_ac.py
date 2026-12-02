"""AC devrelerde direnç, bobin, sığaç; rezonans ve empedans — 11.2.5.3, 11.2.5.4"""
from __future__ import annotations

import numpy as np

from physics.ac.ac_basics import angular_frequency
from physics.utils import require_positive


def inductive_reactance(frequency: float, inductance: float):
    """X_L = ω L (Ω)."""
    require_positive("Endüktans", inductance)
    return angular_frequency(frequency) * inductance


def capacitive_reactance(frequency, capacitance: float):
    """X_C = 1 / (ω C) (Ω)."""
    require_positive("Sığa", capacitance)
    f = np.asarray(frequency, dtype=float)
    require_positive("Frekans", f)
    return 1.0 / (2 * np.pi * f * capacitance)


def impedance(resistance: float, x_l, x_c):
    """Seri RLC: Z = √(R² + (X_L − X_C)²) (Ω)."""
    require_positive("Direnç", resistance)
    return np.sqrt(resistance**2 + (np.asarray(x_l) - np.asarray(x_c)) ** 2)


def phase_angle_deg(resistance: float, x_l, x_c):
    """φ = atan((X_L − X_C)/R) (derece); φ>0: akım gerilimden geri."""
    return np.degrees(np.arctan2(np.asarray(x_l) - np.asarray(x_c), resistance))


def resonance_frequency(inductance: float, capacitance: float) -> float:
    """f₀ = 1 / (2π √(LC)) (Hz)."""
    require_positive("Endüktans", inductance)
    require_positive("Sığa", capacitance)
    return 1.0 / (2 * np.pi * np.sqrt(inductance * capacitance))


def series_rlc(resistance: float, inductance: float, capacitance: float, v_peak: float, frequency: float) -> dict:
    """Verilen frekansta seri RLC özeti."""
    xl = inductive_reactance(frequency, inductance)
    xc = float(capacitive_reactance(frequency, capacitance))
    z = float(impedance(resistance, xl, xc))
    return {
        "x_l": xl, "x_c": xc, "z": z,
        "i_peak": v_peak / z,
        "phase_deg": float(phase_angle_deg(resistance, xl, xc)),
        "power_factor": resistance / z,
        "f0": resonance_frequency(inductance, capacitance),
    }


def sweep(resistance: float, inductance: float, capacitance: float, f_min: float, f_max: float, n: int = 400):
    """Frekans taraması: (f, Z, I_oran) — I_oran, rezonanstaki akıma göre bağıl akım."""
    require_positive("En küçük frekans", f_min)
    f = np.linspace(f_min, f_max, n)
    xl = 2 * np.pi * f * inductance
    xc = capacitive_reactance(f, capacitance)
    z = impedance(resistance, xl, xc)
    return f, z, resistance / z
