"""Direnç ve üreteç bağlama — 10.1.2.2"""
from __future__ import annotations

from collections.abc import Sequence

from physics.utils import require_non_negative, require_positive


def series_resistance(resistors: Sequence[float]) -> float:
    """Seri eşdeğer direnç: R = R1 + R2 + ..."""
    if not resistors:
        raise ValueError("En az bir direnç gerekir.")
    for r in resistors:
        require_non_negative("Direnç", r)
    return float(sum(resistors))


def parallel_resistance(resistors: Sequence[float]) -> float:
    """Paralel eşdeğer direnç: 1/R = 1/R1 + 1/R2 + ..."""
    if not resistors:
        raise ValueError("En az bir direnç gerekir.")
    for r in resistors:
        require_positive("Direnç", r)
    return 1.0 / sum(1.0 / r for r in resistors)


def series_cells(emf: float, r_internal: float, n: int) -> tuple[float, float]:
    """n özdeş üretecin seri bağlanması: (ε_toplam, r_toplam)."""
    require_positive("Üreteç sayısı", n)
    return n * emf, n * r_internal


def parallel_cells(emf: float, r_internal: float, n: int) -> tuple[float, float]:
    """n özdeş üretecin paralel bağlanması: (ε, r/n)."""
    require_positive("Üreteç sayısı", n)
    return emf, r_internal / n


def circuit_current(emf: float, r_internal: float, r_external: float) -> float:
    """I = ε / (R + r)"""
    require_non_negative("İç direnç", r_internal)
    require_non_negative("Dış direnç", r_external)
    total = r_external + r_internal
    if total == 0:
        raise ValueError("Toplam direnç sıfır olamaz.")
    return emf / total


def terminal_voltage(emf: float, r_internal: float, current_a: float) -> float:
    """Uç gerilimi: V = ε − I·r"""
    return emf - current_a * r_internal


def series_circuit(emf: float, r_internal: float, resistors: Sequence[float]) -> dict:
    """Seri devre: ortak akım ve her direncin gerilim düşümü."""
    r_eq = series_resistance(resistors)
    i = circuit_current(emf, r_internal, r_eq)
    return {
        "r_eq": r_eq,
        "current": i,
        "drops": [i * r for r in resistors],
        "terminal_voltage": terminal_voltage(emf, r_internal, i),
    }


def parallel_circuit(emf: float, r_internal: float, resistors: Sequence[float]) -> dict:
    """Paralel devre: ortak gerilim ve kol akımları."""
    r_eq = parallel_resistance(resistors)
    i = circuit_current(emf, r_internal, r_eq)
    v = terminal_voltage(emf, r_internal, i)
    return {
        "r_eq": r_eq,
        "current": i,
        "branch_currents": [v / r for r in resistors],
        "terminal_voltage": v,
    }


def load_power(emf: float, r_internal: float, r_load: float) -> float:
    """Yüke aktarılan güç P = ε² R/(R + r)² (W)."""
    require_non_negative("İç direnç", r_internal)
    require_positive("Yük direnci", r_load)
    return emf**2 * r_load / (r_load + r_internal) ** 2


def max_power_load(r_internal: float) -> float:
    """Yüke en büyük gücü veren direnç R = r (uyumlu yük); bu durumda verim %50'dir."""
    require_positive("İç direnç", r_internal)
    return r_internal


def source_efficiency(r_internal: float, r_load: float) -> float:
    """Verim = R/(R + r) (0–1)."""
    require_positive("Yük direnci", r_load)
    return r_load / (r_load + r_internal)
