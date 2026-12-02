"""DC motor: komütatörlü döner halka — 11.2.4.4"""
from __future__ import annotations

import numpy as np

from physics.utils import require_positive


def plain_torque(turns: int, b: float, current_a: float, area: float, phi_rad):
    """Komütatörsüz (sabit akım yönlü) halka: τ = N B I A cosφ; φ, halka DÜZLEMİ ile B arasındaki açıdır."""
    return turns * b * current_a * area * np.cos(np.asarray(phi_rad, dtype=float))


def commutated_torque(turns: int, b: float, current_a: float, area: float, phi_rad):
    """Komütatörlü: halka düzlemi B'ye dik geçerken akım yönü değişir ⇒ τ = N B I A |cosφ| ≥ 0."""
    return np.abs(plain_torque(turns, b, current_a, area, phi_rad))


def loop_current_sign(phi_rad, commutated: bool = True):
    """Halka içindeki akımın işareti (+1/−1): komütatörlüde sign(cosφ), komütatörsüzde hep +1."""
    if not commutated:
        return np.ones_like(np.asarray(phi_rad, dtype=float))
    s = np.sign(np.cos(np.asarray(phi_rad, dtype=float)))
    return np.where(s == 0, 1.0, s)


def average_commutated_torque(turns: int, b: float, current_a: float, area: float) -> float:
    """Bir yarım dönüşte ortalama tork: (2/π)·N B I A."""
    return 2.0 / np.pi * turns * b * current_a * area


def spin_up(turns: int, b: float, current_a: float, area: float, inertia: float, friction: float,
            t_end: float, n: int = 400, commutated: bool = True, phi0: float = 0.1):
    """Durgun halden kalkış: J dω/dt = τ(φ) − b ω. Döndürür (t, φ, ω); RK4, adım sayısı sabittir."""
    require_positive("Eylemsizlik momenti", inertia)
    require_positive("Süre", t_end)
    torque = commutated_torque if commutated else plain_torque

    def deriv(phi, omega):
        return omega, (float(torque(turns, b, current_a, area, phi)) - friction * omega) / inertia

    sub = 20
    dt = t_end / (n * sub)
    t = np.linspace(0.0, t_end, n + 1)
    phi_out, om_out = np.empty(n + 1), np.empty(n + 1)
    phi, omega = phi0, 0.0
    phi_out[0], om_out[0] = phi, omega
    for k in range(n):
        for _ in range(sub):
            k1 = deriv(phi, omega)
            k2 = deriv(phi + dt / 2 * k1[0], omega + dt / 2 * k1[1])
            k3 = deriv(phi + dt / 2 * k2[0], omega + dt / 2 * k2[1])
            k4 = deriv(phi + dt * k3[0], omega + dt * k3[1])
            phi += dt / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
            omega += dt / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
        phi_out[k + 1], om_out[k + 1] = phi, omega
    return t, phi_out, om_out
