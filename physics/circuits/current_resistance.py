"""Elektrik akımı, potansiyel farkı ve iletken direnci — 10.1.1.1, 10.1.1.2"""
from __future__ import annotations

import math

from physics.constants import E_CHARGE
from physics.utils import require_nonzero, require_positive

# Oda sıcaklığında özdirençler (Ω·m)
RESISTIVITY: dict[str, float] = {
    "Gümüş": 1.59e-8,
    "Bakır": 1.68e-8,
    "Altın": 2.44e-8,
    "Alüminyum": 2.65e-8,
    "Tungsten": 5.60e-8,
    "Demir": 9.71e-8,
    "Nikrom": 1.10e-6,
    "Karbon": 3.50e-5,
}

COPPER_FREE_ELECTRON_DENSITY = 8.5e28  # elektron/m³


def current(charge: float, time: float) -> float:
    """I = q / t (A)."""
    require_nonzero("Zaman", time)
    return charge / time


def charge_passed(current_a: float, time: float) -> float:
    """q = I · t (C)."""
    return current_a * time


def electron_count(charge: float) -> float:
    """Toplam yükün kaç elektron taşıdığı."""
    return abs(charge) / E_CHARGE


def potential_difference(work: float, charge: float) -> float:
    """V = W / q (V)."""
    require_nonzero("Yük", charge)
    return work / charge


def area_from_diameter(diameter: float) -> float:
    """Dairesel kesit alanı (m²)."""
    require_positive("Çap", diameter)
    return math.pi * diameter**2 / 4


def wire_resistance(resistivity: float, length: float, area: float) -> float:
    """R = ρ · ℓ / A (Ω)."""
    require_positive("Özdirenç", resistivity)
    require_positive("Uzunluk", length)
    require_positive("Kesit alanı", area)
    return resistivity * length / area


def drift_velocity(current_a: float, density: float, area: float) -> float:
    """v_d = I / (n · e · A) (m/s)."""
    require_positive("Elektron yoğunluğu", density)
    require_positive("Kesit alanı", area)
    return current_a / (density * E_CHARGE * area)
