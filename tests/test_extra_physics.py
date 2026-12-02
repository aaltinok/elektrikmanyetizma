import numpy as np
import pytest

from physics.ac import transformer
from physics.constants import AMU, E_CHARGE, G
from physics.induction import eddy, mutual_induction as mi
from physics.magnetism_11 import lorentz


def test_eddy_terminal_velocity_and_limits():
    assert eddy.terminal_velocity(0.05, 0.5) == pytest.approx(0.05 * G / 0.5)
    t = np.array([0.0, 100.0])
    v = eddy.fall_velocity(t, 0.05, 0.5)
    assert v[0] == 0 and v[1] == pytest.approx(eddy.terminal_velocity(0.05, 0.5))
    # küçük t için serbest düşmeye yaklaşır; frenli düşme her zaman daha yavaştır
    ts = np.linspace(0.001, 1.0, 50)
    assert np.all(eddy.fall_distance(ts, 0.05, 0.5) < eddy.free_fall_distance(ts))
    assert eddy.fall_distance(1e-4, 0.05, 0.5) == pytest.approx(eddy.free_fall_distance(1e-4), rel=1e-3)
    with pytest.raises(ValueError):
        eddy.terminal_velocity(0.05, 0)


def test_eddy_distance_is_integral_of_velocity():
    t = np.linspace(0, 2, 4001)
    v = eddy.fall_velocity(t, 0.05, 0.8, v0=0.3)
    x = eddy.fall_distance(t, 0.05, 0.8, v0=0.3)
    trap = getattr(np, "trapezoid", None) or np.trapz
    assert trap(v, t) == pytest.approx(x[-1], rel=1e-4)


def test_mutual_induction():
    assert mi.coupling_coefficient(0.0, 0.03) == pytest.approx(1.0)
    d = np.linspace(0, 0.1, 20)
    k = mi.coupling_coefficient(d, 0.03)
    assert np.all(np.diff(k) < 0) and k.min() > 0
    assert mi.mutual_inductance(0.5, 4e-6, 9e-6) == pytest.approx(0.5 * 6e-6)
    assert mi.secondary_emf(2e-6, 1.0, 10e-6) == pytest.approx(-0.2)
    with pytest.raises(ValueError):
        mi.coupling_coefficient(-1, 0.03)


def test_mass_spectrometer_and_helix():
    m12, m14 = 12 * AMU, 14 * AMU
    r12 = lorentz.mass_spectrometer_radius(m12, E_CHARGE, 2000, 0.5)
    r14 = lorentz.mass_spectrometer_radius(m14, E_CHARGE, 2000, 0.5)
    assert r14 / r12 == pytest.approx(np.sqrt(14 / 12))
    # Enerji korunumu ile tutarlılık: r = m v/(qB), v = √(2qV/m)
    v = np.sqrt(2 * E_CHARGE * 2000 / m12)
    assert r12 == pytest.approx(lorentz.cyclotron_radius(m12, v, E_CHARGE, 0.5))
    assert lorentz.helix_pitch(m12, E_CHARGE, 0.5, 1e4) == pytest.approx(
        1e4 * lorentz.cyclotron_period(m12, E_CHARGE, 0.5))


def test_helix_trajectory_has_constant_axial_speed():
    t_c = lorentz.cyclotron_period(1.67e-27, E_CHARGE, 0.1)
    pos, vel = lorentz.boris_trajectory(E_CHARGE, 1.67e-27, [0, 0, 0], [1e5, 0, 3e4], [0, 0, 0], [0, 0, 0.1],
                                        t_c / 200, 400)
    assert np.allclose(vel[:, 2], 3e4)
    assert pos[-1, 2] == pytest.approx(3e4 * 2 * t_c, rel=1e-2)


def test_line_loss_falls_with_voltage_squared():
    i1, l1 = transformer.line_loss(2e6, 1e4, 4.0)
    i2, l2 = transformer.line_loss(2e6, 1e5, 4.0)
    assert i1 == pytest.approx(200) and l1 == pytest.approx(160e3)
    assert l1 / l2 == pytest.approx(100)
    with pytest.raises(ValueError):
        transformer.line_loss(0, 1e4, 4.0)
