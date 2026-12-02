import numpy as np
import pytest

from physics.ac import ac_basics as ac
from physics.ac import rlc_ac, transformer


def test_basics():
    assert ac.angular_frequency(50) == pytest.approx(100 * np.pi)
    assert ac.period(50) == pytest.approx(0.02)
    assert ac.rms(311.127) == pytest.approx(220, rel=1e-3)
    assert ac.peak_from_rms(220) == pytest.approx(311.13, rel=1e-3)
    assert ac.sinusoid(10, 50, 0.005) == pytest.approx(10.0)
    assert ac.mean_power_resistive(220, 100) == pytest.approx(484)


def test_rms_numerically():
    t = np.linspace(0, 0.02, 20001)
    v = ac.sinusoid(10, 50, t)
    assert np.sqrt(np.mean(v**2)) == pytest.approx(ac.rms(10), rel=1e-3)


def test_dc_equivalent_heating():
    t, v_ac, v_dc = ac.dc_equivalent_waveforms(10, 50)
    assert np.mean(v_ac**2) == pytest.approx(np.mean(v_dc**2), rel=1e-2)


def test_reactances_and_impedance():
    assert rlc_ac.inductive_reactance(50, 0.1) == pytest.approx(2 * np.pi * 5)
    assert rlc_ac.capacitive_reactance(50, 1e-4) == pytest.approx(1 / (2 * np.pi * 50 * 1e-4))
    assert rlc_ac.impedance(3, 8, 4) == pytest.approx(5)
    assert rlc_ac.phase_angle_deg(3, 8, 4) == pytest.approx(np.degrees(np.arctan2(4, 3)))


def test_resonance():
    f0 = rlc_ac.resonance_frequency(0.1, 1e-6)
    assert f0 == pytest.approx(1 / (2 * np.pi * np.sqrt(1e-7)))
    s = rlc_ac.series_rlc(10, 0.1, 1e-6, 10, f0)
    assert s["z"] == pytest.approx(10, rel=1e-9)         # rezonansta Z = R
    assert s["phase_deg"] == pytest.approx(0, abs=1e-6)
    assert s["power_factor"] == pytest.approx(1.0)


def test_sweep_peak_at_resonance():
    f0 = rlc_ac.resonance_frequency(0.1, 1e-6)
    f, z, i_rel = rlc_ac.sweep(10, 0.1, 1e-6, 100, 1000, 2000)
    assert f[np.argmax(i_rel)] == pytest.approx(f0, rel=2e-3)
    assert z.min() == pytest.approx(10, rel=1e-3)


def test_transformer():
    assert transformer.secondary_voltage(220, 1000, 100) == pytest.approx(22)
    assert transformer.secondary_current_ideal(0.5, 1000, 100) == pytest.approx(5.0)
    assert transformer.efficiency(90, 100) == pytest.approx(0.9)
    assert transformer.primary_current(90, 220, 0.9) == pytest.approx(90 / (0.9 * 220))
    assert transformer.transformer_kind(100, 1000) == "yükseltici"
    assert transformer.transformer_kind(1000, 100) == "alçaltıcı"
    assert transformer.transformer_kind(100, 100).startswith("1:1")
    with pytest.raises(ValueError):
        transformer.turns_ratio(10, 0)
