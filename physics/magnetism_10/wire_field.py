"""Akım geçen düz telin manyetik alanı — 10.1.4.1"""
from __future__ import annotations

from collections.abc import Sequence

import numpy as np

from physics.constants import MU_0
from physics.utils import require_positive


def field_magnitude(current_a: float, distance: float) -> float:
    """B = μ₀ I / (2π r) (T)."""
    require_positive("Uzaklık", distance)
    return MU_0 * abs(current_a) / (2 * np.pi * distance)


def field_grid(x, y, wires: Sequence[tuple[float, float, float]], min_r: float = 0.02):
    """Sayfaya dik düz tellerin (x0, y0, I) toplam alanı (Bx, By) (T).

    I > 0 akımı sayfadan dışarı doğrudur; alan saat yönünün tersine döner
    (sağ el kuralı). Tel üzerindeki tekillik ``min_r`` ile engellenir.
    """
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    bx = np.zeros_like(x)
    by = np.zeros_like(y)
    for x0, y0, cur in wires:
        dx, dy = x - x0, y - y0
        r2 = np.maximum(dx**2 + dy**2, min_r**2)
        scale = MU_0 * cur / (2 * np.pi * r2)
        bx += -scale * dy
        by += scale * dx
    return bx, by


def field_direction(current_out_of_page: bool) -> str:
    """Telin çevresindeki alanın dönüş yönü."""
    return "saat yönünün tersi" if current_out_of_page else "saat yönü"
