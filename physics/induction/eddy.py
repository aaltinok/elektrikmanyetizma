"""Girdap akımı freni (basit viskoz model) — 11.2.4.7

İletken tüp içinde düşen mıknatıs, Lenz yasası gereği girdap akımları nedeniyle hızıyla
orantılı bir frenleme kuvveti (F = k·v) yaşar. Bu, eğitim amaçlı basitleştirilmiş bir modeldir:
gerçek k, tüpün iletkenliğine, kalınlığına ve mıknatısın alanına bağlıdır.
"""
from __future__ import annotations

import numpy as np

from physics.constants import G
from physics.utils import require_positive


def terminal_velocity(mass: float, damping: float) -> float:
    """Sınır hız: m g = k v ⇒ v_s = m g / k (m/s)."""
    require_positive("Kütle", mass)
    require_positive("Sönüm katsayısı", damping)
    return mass * G / damping


def fall_velocity(t, mass: float, damping: float, v0: float = 0.0):
    """v(t) = v_s + (v₀ − v_s) e^{−kt/m}."""
    vs = terminal_velocity(mass, damping)
    return vs + (v0 - vs) * np.exp(-damping * np.asarray(t, dtype=float) / mass)


def fall_distance(t, mass: float, damping: float, v0: float = 0.0):
    """Alınan yol: x(t) = v_s t + (v₀ − v_s)(m/k)(1 − e^{−kt/m})."""
    vs = terminal_velocity(mass, damping)
    t = np.asarray(t, dtype=float)
    return vs * t + (v0 - vs) * (mass / damping) * (1.0 - np.exp(-damping * t / mass))


def free_fall_distance(t, v0: float = 0.0):
    """Frensiz serbest düşme: x = v₀ t + ½ g t²."""
    t = np.asarray(t, dtype=float)
    return v0 * t + 0.5 * G * t**2


def disk_spindown_omega(t, omega0: float, inertia: float, damping: float):
    """Mıknatıs alanından geçen dönen disk: J dω/dt = −k ω ⇒ ω = ω₀ e^{−kt/J}."""
    require_positive("Eylemsizlik momenti", inertia)
    require_positive("Sönüm katsayısı", damping)
    return omega0 * np.exp(-damping * np.asarray(t, dtype=float) / inertia)


def disk_angle(t, omega0: float, inertia: float, damping: float):
    """Dönme açısı θ(t) = ω₀ (J/k)(1 − e^{−kt/J}) (rad)."""
    require_positive("Eylemsizlik momenti", inertia)
    require_positive("Sönüm katsayısı", damping)
    return omega0 * inertia / damping * (1.0 - np.exp(-damping * np.asarray(t, dtype=float) / inertia))


def slotted_damping(damping: float, slot_factor: float = 0.3) -> float:
    """Yarıklı disk: girdap akımı yolları kesildiği için frenleme katsayısı azalır (0 < faktör < 1)."""
    if not 0.0 < slot_factor < 1.0:
        raise ValueError("Yarık faktörü 0 ile 1 arasında olmalıdır.")
    require_positive("Sönüm katsayısı", damping)
    return damping * slot_factor
