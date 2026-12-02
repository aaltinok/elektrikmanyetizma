"""Dünya'nın manyetik alanı — 10.1.4.2"""
from __future__ import annotations

import math

from physics.constants import B_EARTH
from physics.utils import require_positive

DEFAULT_INCLINATION_DEG = 57.0  # Türkiye için yaklaşık eğim açısı


def horizontal_component(b_total: float = B_EARTH, inclination_deg: float = DEFAULT_INCLINATION_DEG) -> float:
    """Yatay bileşen: B_h = B cos(I)."""
    require_positive("Toplam alan", b_total)
    return b_total * math.cos(math.radians(inclination_deg))


def vertical_component(b_total: float = B_EARTH, inclination_deg: float = DEFAULT_INCLINATION_DEG) -> float:
    """Düşey bileşen: B_z = B sin(I)."""
    require_positive("Toplam alan", b_total)
    return b_total * math.sin(math.radians(inclination_deg))


def compass_deflection_deg(b_wire: float, b_horizontal: float | None = None) -> float:
    """Kuzey–güney doğrultusuna dik tel alanının pusula sapması: tan θ = B_tel / B_h."""
    if b_horizontal is None:
        b_horizontal = horizontal_component()
    require_positive("Yatay bileşen", b_horizontal)
    return math.degrees(math.atan2(abs(b_wire), b_horizontal))


def equilibrium_angle_deg(b_wire: float, b_horizontal: float | None = None) -> float:
    """Denge sapması θ_eq = atan(B_tel/B_yatay) (derece)."""
    return compass_deflection_deg(b_wire, b_horizontal)


def compass_angular_frequency(f_earth_hz: float, b_wire: float, b_horizontal: float | None = None) -> float:
    """Tel akımı varken iğnenin doğal açısal frekansı: ω = 2π f_Dünya √(B_bileşke/B_yatay) (ω² ∝ B)."""
    import math
    if b_horizontal is None:
        b_horizontal = horizontal_component()
    require_positive("Dünya frekansı", f_earth_hz)
    require_positive("Yatay bileşen", b_horizontal)
    return 2 * math.pi * f_earth_hz * math.sqrt(math.hypot(b_wire, b_horizontal) / b_horizontal)


def compass_response(t, b_wire: float, b_horizontal: float | None, f_earth_hz: float, zeta: float):
    """Akım açıldığında (t = 0, iğne kuzeyde ve durgun) sönümlü iğne salınımı θ(t) (derece) ve θ_eq.

    θ = θ_eq [1 − e^{−ζωt}(cos ω_d t + (ζω/ω_d) sin ω_d t)],  0 < ζ < 1.
    """
    import numpy as np
    if not 0.0 < zeta < 1.0:
        raise ValueError("Sönüm oranı 0 ile 1 arasında olmalıdır (salınımlı hareket).")
    theta_eq = equilibrium_angle_deg(b_wire, b_horizontal)
    w = compass_angular_frequency(f_earth_hz, b_wire, b_horizontal)
    wd = w * float(np.sqrt(1 - zeta**2))
    t = np.asarray(t, dtype=float)
    theta = theta_eq * (1 - np.exp(-zeta * w * t) * (np.cos(wd * t) + zeta * w / wd * np.sin(wd * t)))
    return theta, theta_eq
