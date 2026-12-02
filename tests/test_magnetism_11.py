import numpy as np
import pytest

from physics.constants import E_CHARGE, M_PROTON, MU_0
from physics.magnetism_11 import lorentz, magnetic_flux, magnetic_force, torque, wire_loop_solenoid as wls


def test_sources():
    assert wls.wire_field(10, 0.05) == pytest.approx(4e-5, rel=1e-6)
    assert wls.loop_center_field(2, 0.1, 10) == pytest.approx(MU_0 * 10 * 2 / 0.2)
    assert wls.loop_axis_field(2, 0.1, 0.0, 10) == pytest.approx(wls.loop_center_field(2, 0.1, 10))
    assert wls.loop_axis_field(2, 0.1, 0.3) < wls.loop_axis_field(2, 0.1, 0.1)
    n = wls.turns_per_meter(500, 0.25)
    assert n == 2000
    assert wls.solenoid_field(2, n) == pytest.approx(MU_0 * 4000)


def test_magnetic_force():
    assert magnetic_force.force_on_wire(0.5, 2, 0.4, 90) == pytest.approx(0.4)
    assert magnetic_force.force_on_wire(0.5, 2, 0.4, 0) == pytest.approx(0, abs=1e-12)
    assert magnetic_force.force_on_charge(E_CHARGE, 1e6, 0.1, 90) == pytest.approx(E_CHARGE * 1e5)
    f = magnetic_force.force_vector(1.0, [1, 0, 0], [0, 0, 1])
    assert np.allclose(f, [0, -1, 0])
    assert magnetic_force.force_between_parallel_wires(10, 10, 0.1, 1) == pytest.approx(2e-4, rel=1e-6)
    assert magnetic_force.wires_interaction(1, 1) == "birbirini çeker"
    assert magnetic_force.wires_interaction(1, -1) == "birbirini iter"


def test_torque():
    assert torque.magnetic_moment(10, 2, 0.01) == pytest.approx(0.2)
    assert torque.loop_torque(10, 0.5, 2, 0.01, 90) == pytest.approx(0.1)
    assert torque.loop_torque(10, 0.5, 2, 0.01, 0) == pytest.approx(0, abs=1e-12)
    th, tau = torque.torque_curve(10, 0.5, 2, 0.01)
    assert th[0] == 0 and th[-1] == 360 and tau.max() == pytest.approx(0.1)


def test_flux():
    assert magnetic_flux.magnetic_flux(0.2, 0.5, 0) == pytest.approx(0.1)
    assert magnetic_flux.magnetic_flux(0.2, 0.5, 90) == pytest.approx(0, abs=1e-12)
    th, phi = magnetic_flux.flux_vs_angle(0.2, 0.5)
    assert phi.max() == pytest.approx(0.1) and phi.min() == pytest.approx(-0.1)
    assert magnetic_flux.rotating_loop_flux(1, 1, 2.0, 0.0) == pytest.approx(1.0)


def test_cyclotron_relations():
    r = lorentz.cyclotron_radius(M_PROTON, 1e6, E_CHARGE, 0.1)
    assert r == pytest.approx(M_PROTON * 1e6 / (E_CHARGE * 0.1))
    assert lorentz.cyclotron_radius(M_PROTON, 2e6, E_CHARGE, 0.1) == pytest.approx(2 * r)
    t1 = lorentz.cyclotron_period(M_PROTON, E_CHARGE, 0.1)
    assert t1 == pytest.approx(2 * np.pi * M_PROTON / (E_CHARGE * 0.1))
    assert lorentz.velocity_selector_speed(1e4, 0.1) == pytest.approx(1e5)
    with pytest.raises(ValueError):
        lorentz.cyclotron_radius(M_PROTON, 1e6, 0, 0.1)


def test_boris_circular_motion_conserves_speed_and_radius():
    v0 = 1e5
    r_th = lorentz.cyclotron_radius(M_PROTON, v0, E_CHARGE, 0.1)
    t_c = lorentz.cyclotron_period(M_PROTON, E_CHARGE, 0.1)
    steps = 400
    pos, vel = lorentz.boris_trajectory(E_CHARGE, M_PROTON, [0, 0, 0], [v0, 0, 0], [0, 0, 0],
                                        [0, 0, 0.1], t_c / steps, steps)
    speeds = np.linalg.norm(vel, axis=1)
    assert np.allclose(speeds, v0, rtol=1e-9)
    # Tam bir turdan sonra başlangıç noktasına dönülür
    assert np.linalg.norm(pos[-1] - pos[0]) < 0.02 * r_th
    # Yörünge çemberdir: merkez, tam turun ortalama konumudur ve yarıçap r'dir
    center = pos[:-1].mean(axis=0)
    assert np.allclose(np.linalg.norm(pos - center, axis=1), r_th, rtol=5e-3)
    assert center[1] < 0  # q>0, v=+x, B=+z -> kuvvet -y, merkez aşağıda


def test_boris_velocity_selector_goes_straight():
    e, b = 1e4, 0.1
    v = e / b
    pos, vel = lorentz.boris_trajectory(E_CHARGE, M_PROTON, [0, 0, 0], [v, 0, 0], [0, 1e4, 0],
                                        [0, 0, 0.1], 1e-9, 500)
    # v×B = (v,0,0)×(0,0,B) = (0, -vB, 0); qE = +y -> birbirini götürür
    assert np.allclose(pos[:, 1], 0, atol=1e-6)
