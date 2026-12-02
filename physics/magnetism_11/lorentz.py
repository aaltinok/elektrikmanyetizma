"""Yüklü parçacığın alanlarda hareketi, Lorentz kuvveti — 11.2.4.5, 11.2.4.10"""
from __future__ import annotations

import numpy as np

from physics.utils import require_nonzero, require_positive


def cyclotron_radius(mass: float, v: float, q: float, b: float) -> float:
    """r = m v / (|q| B) (m)."""
    require_positive("Kütle", mass)
    require_nonzero("Yük", q)
    require_nonzero("Manyetik alan", b)
    return mass * abs(v) / (abs(q) * abs(b))


def cyclotron_period(mass: float, q: float, b: float) -> float:
    """T = 2π m / (|q| B) (s); hızdan bağımsızdır."""
    require_positive("Kütle", mass)
    require_nonzero("Yük", q)
    require_nonzero("Manyetik alan", b)
    return 2 * np.pi * mass / (abs(q) * abs(b))


def velocity_selector_speed(e: float, b: float) -> float:
    """Doğrusal gidiş için v = E / B (m/s)."""
    require_nonzero("Manyetik alan", b)
    return abs(e) / abs(b)


def boris_trajectory(q: float, mass: float, r0, v0, e_field, b_field, dt: float, steps: int):
    """Düzgün E ve B alanında Boris integratörü ile yörünge.

    Enerji korunumu bakımından kararlıdır. Döndürür: (konumlar, hızlar), her biri (steps+1, 3).
    """
    require_positive("Kütle", mass)
    require_positive("Zaman adımı", dt)
    r = np.array(r0, dtype=float)
    v = np.array(v0, dtype=float)
    e = np.asarray(e_field, dtype=float)
    b = np.asarray(b_field, dtype=float)
    qm = q / mass * dt / 2.0
    pos = np.empty((steps + 1, 3))
    vel = np.empty((steps + 1, 3))
    pos[0], vel[0] = r, v
    t_vec = qm * b
    s_vec = 2.0 * t_vec / (1.0 + float(t_vec @ t_vec))
    for i in range(steps):
        v_minus = v + qm * e
        v_prime = v_minus + np.cross(v_minus, t_vec)
        v_plus = v_minus + np.cross(v_prime, s_vec)
        v = v_plus + qm * e
        r = r + v * dt
        pos[i + 1], vel[i + 1] = r, v
    return pos, vel


def helix_pitch(mass: float, q: float, b: float, v_parallel: float) -> float:
    """Sarmal yörüngenin adımı: B boyunca hız bileşeni v∥ ile bir devirde alınan yol, p = v∥ T (m)."""
    return v_parallel * cyclotron_period(mass, q, b)


def mass_spectrometer_radius(mass: float, q: float, accel_voltage: float, b: float) -> float:
    """Durgun halden V ile hızlandırılıp B'ye dik giren iyonun yarıçapı: r = (1/B)·√(2mV/q) (m)."""
    require_positive("Kütle", mass)
    require_positive("Hızlandırma gerilimi", accel_voltage)
    require_nonzero("Yük", q)
    require_nonzero("Manyetik alan", b)
    return float(np.sqrt(2 * mass * accel_voltage / abs(q)) / abs(b))
