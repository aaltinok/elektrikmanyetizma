"""Hall etkisi — 11.2.4.3"""
from __future__ import annotations

from physics.utils import require_nonzero, require_positive


def drift_speed(current_a: float, density: float, q: float, width: float, thickness: float) -> float:
    """v_d = I/(n|q| w t) (m/s)."""
    require_positive("Taşıyıcı yoğunluğu", density)
    require_positive("Genişlik", width)
    require_positive("Kalınlık", thickness)
    return abs(current_a) / (density * abs(q) * width * thickness)


def hall_voltage(current_a: float, b: float, density: float, q: float, thickness: float) -> float:
    """V_H = V(+y kenarı) − V(−y kenarı) = I B/(n q t) (V); q işaretlidir (elektron < 0 ⇒ V_H < 0)."""
    require_positive("Taşıyıcı yoğunluğu", density)
    require_positive("Kalınlık", thickness)
    require_nonzero("Yük", q)
    return current_a * b / (density * q * thickness)


def hall_field(current_a: float, b: float, density: float, q: float, width: float, thickness: float) -> float:
    """E_H = v_d B (V/m); kuvvet dengesi: q E_H = q v_d B."""
    return drift_speed(current_a, density, q, width, thickness) * abs(b)


def carrier_density(current_a: float, b: float, v_hall: float, q: float, thickness: float) -> float:
    """Ölçülen V_H'den taşıyıcı yoğunluğu: n = I B/(q V_H t) (m⁻³)."""
    require_nonzero("Hall gerilimi", v_hall)
    require_positive("Kalınlık", thickness)
    return abs(current_a * b / (q * v_hall * thickness))


def carrier_type(v_hall: float) -> str:
    """V_H işaretinden taşıyıcı türü (akım +x, B sayfaya doğru, V_H = V(+y) − V(−y))."""
    return "elektron (n tipi)" if v_hall < 0 else "boşluk (p tipi)"
