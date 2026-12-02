"""Manyetik akı — 11.2.4.6"""
from __future__ import annotations

import numpy as np


def magnetic_flux(b: float, area: float, theta_deg: float) -> float:
    """Φ = B A cosθ (Wb); θ, yüzey normali ile B arasındaki açı."""
    return float(b * area * np.cos(np.radians(theta_deg)))


def flux_vs_angle(b: float, area: float, n: int = 361):
    """θ = 0…360° için (θ, Φ) dizileri."""
    theta = np.linspace(0.0, 360.0, n)
    return theta, b * area * np.cos(np.radians(theta))


def rotating_loop_flux(b: float, area: float, omega: float, t):
    """Düzgün dönen çerçevede Φ(t) = B A cos(ωt)."""
    return b * area * np.cos(omega * np.asarray(t, dtype=float))
