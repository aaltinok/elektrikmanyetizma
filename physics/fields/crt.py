"""Katot ışınlı tüp (osiloskop) ve Lissajous şekilleri — 11.2.3.3"""
from __future__ import annotations

import numpy as np

from physics.constants import E_CHARGE, M_ELECTRON
from physics.utils import require_positive


def beam_speed(accel_voltage: float) -> float:
    """Durgun halden V_h ile hızlanan elektronun hızı: v = √(2eV_h/m)."""
    require_positive("Hızlandırma gerilimi", accel_voltage)
    return float(np.sqrt(2 * E_CHARGE * accel_voltage / M_ELECTRON))


def screen_deflection(plate_voltage, plate_length: float, gap: float, screen_distance: float, accel_voltage: float):
    """Ekrandaki sapma (m): y = V ℓ (ℓ/2 + L) / (2 d V_h). Levha gerilimiyle DOĞRU orantılıdır."""
    require_positive("Levha boyu", plate_length)
    require_positive("Levha aralığı", gap)
    require_positive("Ekran uzaklığı", screen_distance)
    require_positive("Hızlandırma gerilimi", accel_voltage)
    v = np.asarray(plate_voltage, dtype=float)
    return v * plate_length * (plate_length / 2 + screen_distance) / (2 * gap * accel_voltage)


def sensitivity(plate_length: float, gap: float, screen_distance: float, accel_voltage: float) -> float:
    """Sapma duyarlılığı (m/V)."""
    return float(screen_deflection(1.0, plate_length, gap, screen_distance, accel_voltage))


def sawtooth(t, frequency: float):
    """Her periyotta −1'den +1'e doğrusal yükselen, ani geri dönen testere dişi (osiloskop zaman tabanı:
    ışık noktası ekranın solundan sağına tarar)."""
    require_positive("Frekans", frequency)
    u = np.asarray(t, dtype=float) * frequency
    return 2.0 * (u - np.floor(u)) - 1.0


def lissajous(t, fx: float, fy: float, phase_deg: float = 0.0, ax: float = 1.0, ay: float = 1.0):
    """XY kipi: x = ax sin(2π fx t), y = ay sin(2π fy t + φ)."""
    t = np.asarray(t, dtype=float)
    return ax * np.sin(2 * np.pi * fx * t), ay * np.sin(2 * np.pi * fy * t + np.radians(phase_deg))
