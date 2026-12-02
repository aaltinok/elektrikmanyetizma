"""Faraday Yasası — 11.2.4.7, 11.2.4.8"""
from __future__ import annotations

import numpy as np

from physics.constants import MU_0
from physics.magnetism_11.magnetic_flux import magnetic_flux  # noqa: F401  (yeniden dışa aktarım)
from physics.utils import require_nonzero, require_positive


def induced_emf(n_turns: int, flux_change: float, dt: float) -> float:
    """ε = −N · ΔΦ/Δt"""
    require_nonzero("Zaman aralığı", dt, "Zaman aralığı sıfır olamaz.")
    return -n_turns * (flux_change / dt)


def emf_from_flux_series(n_turns: int, t, flux) -> np.ndarray:
    """Φ(t) örneklerinden ε(t) = −N dΦ/dt (sayısal türev)."""
    return -n_turns * np.gradient(np.asarray(flux, dtype=float), np.asarray(t, dtype=float))


def induced_current(emf: float, resistance: float) -> float:
    """I = ε / R."""
    require_positive("Direnç", resistance)
    return emf / resistance


def dipole_flux_through_loop(moment: float, loop_radius: float, z):
    """Eksen üzerindeki manyetik dipolün dairesel halkadan geçen akısı.

    Φ = μ₀ m a² / (2 (a² + z²)^{3/2})  (Wb)
    """
    require_positive("Halka yarıçapı", loop_radius)
    z = np.asarray(z, dtype=float)
    return MU_0 * moment * loop_radius**2 / (2.0 * (loop_radius**2 + z**2) ** 1.5)


def magnet_pass_signals(moment: float, loop_radius: float, turns: int, speed: float,
                        z_start: float, duration: float, n: int = 400):
    """Mıknatıs sabit hızla halkadan geçerken (t, z, Φ, ε) dizileri; z = z_start − v t."""
    require_positive("Hız", speed)
    require_positive("Süre", duration)
    t = np.linspace(0.0, duration, n)
    z = z_start - speed * t
    phi = dipole_flux_through_loop(moment, loop_radius, z)
    return t, z, phi, emf_from_flux_series(turns, t, phi)
