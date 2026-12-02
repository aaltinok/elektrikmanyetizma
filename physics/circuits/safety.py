"""Elektrik güvenliği — 10.1.2.4"""
from __future__ import annotations

from collections.abc import Sequence

from physics.constants import MAINS_VOLTAGE
from physics.utils import require_positive

DEFAULT_BODY_RESISTANCE = 1000.0  # Ω (ıslak/iyi temaslı cilt için kabaca)

# (üst sınır A, etki) — yaklaşık, eğitim amaçlı eşikler
_RISK_LEVELS: tuple[tuple[float, str], ...] = (
    (0.0005, "Algılanmaz"),
    (0.010, "Hissedilir, rahatsız edici"),
    (0.030, "Kas kasılması, bırakamama riski"),
    (0.075, "Tehlikeli: solunum güçlüğü"),
)
_LETHAL = "Hayati tehlike (kalp ritmi bozulabilir)"


def total_current(powers_w: Sequence[float], voltage: float = MAINS_VOLTAGE) -> float:
    """Aynı prize/hatta paralel bağlı cihazların toplam akımı (A)."""
    require_positive("Gerilim", voltage)
    return float(sum(powers_w)) / voltage


def fuse_trips(total_current_a: float, fuse_rating_a: float) -> bool:
    """Toplam akım sigorta değerini aşarsa sigorta atar."""
    require_positive("Sigorta değeri", fuse_rating_a)
    return total_current_a > fuse_rating_a


def body_current(voltage: float, body_resistance: float = DEFAULT_BODY_RESISTANCE) -> float:
    """Vücuttan geçen akım (A): I = V / R_vücut."""
    require_positive("Vücut direnci", body_resistance)
    return voltage / body_resistance


def risk_level(current_a: float) -> str:
    """Vücuttan geçen akımın yaklaşık etkisi."""
    for upper, label in _RISK_LEVELS:
        if current_a < upper:
            return label
    return _LETHAL


def fuse_temperature_ratio(t, current_a: float, rated_current: float, time_constant: float):
    """Sigorta telinin erime sıcaklığına oranı: θ/θ_erime = (I/I_n)² (1 − e^{−t/τ}); ≥ 1 ise tel erir.

    Isıl denge modeli: C dθ/dt = I²R − h θ; I_n, sürekli taşınabilen en büyük akımdır.
    """
    import numpy as np
    require_positive("Anma akımı", rated_current)
    require_positive("Isıl zaman sabiti", time_constant)
    return (current_a / rated_current) ** 2 * (1.0 - np.exp(-np.asarray(t, dtype=float) / time_constant))


def fuse_melt_time(current_a: float, rated_current: float, time_constant: float) -> float:
    """Erime süresi t = τ ln(I²/(I² − I_n²)) (s); I ≤ I_n ise sigorta atmaz (sonsuz)."""
    import math
    require_positive("Anma akımı", rated_current)
    require_positive("Isıl zaman sabiti", time_constant)
    if current_a <= rated_current:
        return math.inf
    return time_constant * math.log(current_a**2 / (current_a**2 - rated_current**2))
