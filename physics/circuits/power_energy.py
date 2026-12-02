"""Elektriksel enerji ve güç — 10.1.2.3"""
from __future__ import annotations

from physics.utils import require_non_negative, require_positive


def electric_power(voltage: float, current: float) -> float:
    """P = V · I (W)"""
    return voltage * current


def power_from_current(current: float, resistance: float) -> float:
    """P = I² · R (W)"""
    require_non_negative("Direnç", resistance)
    return current**2 * resistance


def power_from_voltage(voltage: float, resistance: float) -> float:
    """P = V² / R (W)"""
    require_positive("Direnç", resistance)
    return voltage**2 / resistance


def energy(power: float, time: float) -> float:
    """E = P · t (J)"""
    require_non_negative("Zaman", time)
    return power * time


def joule_heat(current: float, resistance: float, time: float) -> float:
    """Joule ısısı: Q = I² · R · t (J)"""
    return energy(power_from_current(current, resistance), time)


def kilowatt_hours(power_w: float, hours: float) -> float:
    """Enerji (kWh)."""
    require_non_negative("Süre", hours)
    return power_w / 1000.0 * hours


def energy_cost(kwh: float, unit_price: float) -> float:
    """Elektrik bedeli = kWh × birim fiyat."""
    require_non_negative("Birim fiyat", unit_price)
    return kwh * unit_price
