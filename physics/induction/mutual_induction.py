"""Karşılıklı indüksiyon ve kablosuz şarj (basit model) — 11.2.4.8, 11.2.4.9

İki eş eksenli, özdeş yarıçaplı (a) bobin için eksen üzerindeki alanın uzaklıkla azalmasından
türetilen yaklaşık eşleşme katsayısı kullanılır: k(d) = (1 + (d/a)²)^(−3/2).
"""
from __future__ import annotations

import numpy as np

from physics.utils import require_non_negative, require_nonzero, require_positive


def coupling_coefficient(distance, radius: float):
    """Eşleşme katsayısı 0 < k ≤ 1; d = 0'da k = 1."""
    require_positive("Bobin yarıçapı", radius)
    d = np.asarray(distance, dtype=float)
    require_non_negative("Uzaklık", d)
    return (1.0 + (d / radius) ** 2) ** -1.5


def mutual_inductance(k, l1: float, l2: float):
    """M = k √(L₁L₂) (H)."""
    require_positive("L₁", l1)
    require_positive("L₂", l2)
    return np.asarray(k) * np.sqrt(l1 * l2)


def secondary_emf(m, d_i: float, dt: float):
    """ε₂ = −M ΔI₁/Δt (V)."""
    require_nonzero("Zaman aralığı", dt)
    return -np.asarray(m) * d_i / dt
