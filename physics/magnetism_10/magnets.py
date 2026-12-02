"""Mıknatısların manyetik alanı — 10.1.3.1"""
from __future__ import annotations

import numpy as np


def dipole_field(x, y, moment_angle_deg: float = 0.0, softening: float = 0.15):
    """Çubuk mıknatısın 2B dipol modeli (birimsiz, yön ve şekil için).

    B = (3 (m·r̂) r̂ − m) / r³; merkeze çok yakın bölgede ``softening`` ile
    sayısal taşma önlenir. Döndürülen (Bx, By) normalleştirilmiş değildir.
    """
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    th = np.radians(moment_angle_deg)
    mx, my = np.cos(th), np.sin(th)
    r2 = x**2 + y**2 + softening**2
    r = np.sqrt(r2)
    m_dot_r = (mx * x + my * y) / r
    bx = (3 * m_dot_r * x / r - mx) / r**3
    by = (3 * m_dot_r * y / r - my) / r**3
    return bx, by


def compass_angles_deg(bx, by):
    """Pusula iğnelerinin yönü (derece, x ekseninden saat yönünün tersi)."""
    return np.degrees(np.arctan2(by, bx))


def pole_force_ratio(distance: float, reference: float = 1.0) -> float:
    """Kutuplar arası kuvvetin mesafe ile azalması (ters kare, nitel model)."""
    if distance <= 0 or reference <= 0:
        raise ValueError("Mesafeler pozitif olmalıdır.")
    return (reference / distance) ** 2


def two_dipole_field(x, y, separation: float, attract: bool, softening: float = 0.15):
    """Aralarında ``separation`` olan iki çubuk mıknatısın (x ekseninde) toplam 2B dipol alanı.

    attract=True: karşı karşıya zıt kutuplar (çekim); False: aynı kutuplar (itme).
    """
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    bx1, by1 = dipole_field(x + separation / 2, y, 0.0, softening)
    bx2, by2 = dipole_field(x - separation / 2, y, 0.0 if attract else 180.0, softening)
    return bx1 + bx2, by1 + by2
