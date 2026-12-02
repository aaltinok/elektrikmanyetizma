"""Transformatör — 11.2.6.1"""
from __future__ import annotations

from physics.utils import require_positive


def turns_ratio(n_secondary: int, n_primary: int) -> float:
    """a = N_s / N_p."""
    require_positive("Birincil sarım sayısı", n_primary)
    require_positive("İkincil sarım sayısı", n_secondary)
    return n_secondary / n_primary


def secondary_voltage(v_primary: float, n_primary: int, n_secondary: int) -> float:
    """V_s = V_p · N_s / N_p."""
    return v_primary * turns_ratio(n_secondary, n_primary)


def secondary_current_ideal(i_primary: float, n_primary: int, n_secondary: int) -> float:
    """İdeal: V_p I_p = V_s I_s ⇒ I_s = I_p · N_p / N_s."""
    return i_primary / turns_ratio(n_secondary, n_primary)


def efficiency(p_secondary: float, p_primary: float) -> float:
    """Verim: η = P_s / P_p (0–1 arası)."""
    require_positive("Birincil güç", p_primary)
    return p_secondary / p_primary


def primary_current(p_secondary: float, v_primary: float, eta: float = 1.0) -> float:
    """I_p = P_s / (η V_p)."""
    require_positive("Birincil gerilim", v_primary)
    require_positive("Verim", eta)
    return p_secondary / (eta * v_primary)


def transformer_kind(n_primary: int, n_secondary: int) -> str:
    """Yükseltici / alçaltıcı / 1:1."""
    if n_secondary > n_primary:
        return "yükseltici"
    if n_secondary < n_primary:
        return "alçaltıcı"
    return "1:1 (ayırıcı)"


def line_loss(power_w: float, line_voltage: float, line_resistance: float) -> tuple[float, float]:
    """İletim hattında (akım, ısı kaybı): I = P/V, P_kayıp = I²R (A, W)."""
    require_positive("Güç", power_w)
    require_positive("Hat gerilimi", line_voltage)
    require_positive("Hat direnci", line_resistance)
    i = power_w / line_voltage
    return i, i**2 * line_resistance
