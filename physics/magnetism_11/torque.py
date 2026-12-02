"""Akım halkasına etkiyen tork — 11.2.4.4"""
from __future__ import annotations

import numpy as np


def magnetic_moment(turns: int, current_a: float, area: float) -> float:
    """μ = N I A (A·m²)."""
    return turns * current_a * area


def loop_torque(turns: int, b: float, current_a: float, area: float, theta_deg: float) -> float:
    """τ = N B I A sinθ (N·m); θ, halka normali ile B arasındaki açıdır."""
    return magnetic_moment(turns, current_a, area) * b * float(np.sin(np.radians(theta_deg)))


def torque_curve(turns: int, b: float, current_a: float, area: float, n: int = 361):
    """Bir tam dönüş boyunca (θ, τ) dizileri."""
    theta = np.linspace(0.0, 360.0, n)
    tau = magnetic_moment(turns, current_a, area) * b * np.sin(np.radians(theta))
    return theta, tau
