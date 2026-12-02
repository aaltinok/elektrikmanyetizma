"""Siklotron: yarım çemberlerde hızlanan parçacık — 11.2.4.5"""
from __future__ import annotations

import numpy as np

from physics.utils import require_positive


def cyclotron_frequency(q: float, mass: float, b: float) -> float:
    """f = |q|B/(2π m) (Hz); hızdan ve yarıçaptan bağımsızdır (relativistik olmayan sınır)."""
    require_positive("Kütle", mass)
    require_positive("Manyetik alan", b)
    return abs(q) * b / (2 * np.pi * mass)


def speed_after(k: int, q: float, mass: float, voltage: float) -> float:
    """k. aralık geçişinden sonraki hız: ½mv² = k|q|V."""
    require_positive("Kütle", mass)
    require_positive("Gerilim", voltage)
    return float(np.sqrt(2.0 * k * abs(q) * voltage / mass))


def radius_after(k: int, q: float, mass: float, b: float, voltage: float) -> float:
    """k. yarım çemberin yarıçapı r_k = m v_k/(|q|B) ∝ √k."""
    require_positive("Manyetik alan", b)
    return mass * speed_after(k, q, mass, voltage) / (abs(q) * b)


def kinetic_energy_after(k: int, q: float, voltage: float) -> float:
    """k geçişte kazanılan kinetik enerji = k|q|V (J)."""
    return k * abs(q) * voltage


def max_kinetic_energy(q: float, mass: float, b: float, dee_radius: float) -> float:
    """Dee yarıçapı R'de çıkış enerjisi: (qBR)²/(2m) (J)."""
    require_positive("Dee yarıçapı", dee_radius)
    return (abs(q) * b * dee_radius) ** 2 / (2 * mass)


def crossings_to_reach(dee_radius: float, q: float, mass: float, b: float, voltage: float) -> int:
    """Dee yarıçapına ulaşmak için gereken aralık geçiş sayısı."""
    energy = max_kinetic_energy(q, mass, b, dee_radius)
    return int(np.ceil(energy / (abs(q) * voltage)))


def path(n_half_turns: int, q: float, mass: float, b: float, voltage: float, points: int = 60):
    """Pozitif yük için yörünge (B sayfaya doğru, aralık x = 0 doğrusu). Döndürür (x, y, yarım_çember_indisi)."""
    if q <= 0:
        raise ValueError("Yörünge yalnızca pozitif yük için tanımlanmıştır.")
    xs, ys, idx = [], [], []
    y_start = 0.0
    for k in range(1, n_half_turns + 1):
        r = radius_after(k, q, mass, b, voltage)
        phi0 = -np.pi / 2 if k % 2 == 1 else np.pi / 2           # tek: sağ dee'ye giriş, çift: sol dee'ye giriş
        cy = y_start + r if k % 2 == 1 else y_start - r
        ang = phi0 + np.linspace(0.0, np.pi, points)              # hep saat yönünün tersi
        xs.append(r * np.cos(ang))
        ys.append(cy + r * np.sin(ang))
        idx.append(np.full(points, k))
        y_start = y_start + 2 * r if k % 2 == 1 else y_start - 2 * r
    return np.concatenate(xs), np.concatenate(ys), np.concatenate(idx)
