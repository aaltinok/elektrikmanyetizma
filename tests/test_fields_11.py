import numpy as np
import pytest

from physics.constants import E_CHARGE, K, M_ELECTRON, M_PROTON
from physics.fields import (capacitance, capacitor, charged_particles, electric_field,
                            electric_force, potential, uniform_field)


def test_coulomb():
    assert electric_force.coulomb_force(1e-6, 1e-6, 0.1) == pytest.approx(K * 1e-12 / 0.01)
    assert electric_force.coulomb_force(1e-6, -1e-6, 0.1) < 0
    f4 = electric_force.coulomb_force(1e-6, 1e-6, 0.2)
    assert f4 == pytest.approx(electric_force.coulomb_force(1e-6, 1e-6, 0.1) / 4)
    assert electric_force.force_nature(1, -1) == "çekme"
    with pytest.raises(ValueError):
        electric_force.coulomb_force(1, 1, 0)


def test_net_force_superposition():
    charges = [(1e-6, -1, 0), (1e-6, 1, 0)]
    fx, fy = electric_force.net_force_on(1e-6, (0, 0), charges)
    assert fx == pytest.approx(0, abs=1e-12) and fy == pytest.approx(0, abs=1e-12)
    fx, fy = electric_force.net_force_on(1e-6, (2, 0), [(1e-6, 0, 0)])
    assert fx > 0 and fy == pytest.approx(0)


def test_field_of_point_and_dipole():
    assert electric_field.point_charge_field(1e-9, 1.0) == pytest.approx(K * 1e-9)
    ex, ey = electric_field.field_vector(np.array([1.0]), np.array([0.0]), [(1e-9, 0, 0)])
    assert ex[0] == pytest.approx(K * 1e-9) and ey[0] == pytest.approx(0)
    # Eşit ve zıt yükler: orta noktada alanlar toplanır
    mag = electric_field.field_magnitude(np.array([0.0]), np.array([0.0]),
                                         [(1e-9, -1, 0), (-1e-9, 1, 0)])
    assert mag[0] == pytest.approx(2 * K * 1e-9)


def test_potential():
    assert potential.point_charge_potential(1e-9, 0.5) == pytest.approx(K * 2e-9)
    v = potential.potential_grid(np.array([0.0]), np.array([0.0]), [(1e-9, -1, 0), (-1e-9, 1, 0)])
    assert v[0] == pytest.approx(0, abs=1e-9)  # dipol orta noktası
    assert potential.potential_energy(1e-6, 1e-6, 0.1) == pytest.approx(K * 1e-12 / 0.1)
    assert potential.work_by_field(2e-6, 100, 40) == pytest.approx(1.2e-4)
    assert potential.external_work(2e-6, 100, 40) == pytest.approx(-1.2e-4)


def test_uniform_field():
    assert uniform_field.field_strength(100, 0.02) == pytest.approx(5000)
    assert uniform_field.potential_difference(5000, 0.02) == pytest.approx(100)
    assert uniform_field.potential_at(5000, 0.01, 100) == pytest.approx(50)
    assert uniform_field.work_in_uniform_field(1e-6, 5000, 0.02) == pytest.approx(1e-4)
    assert uniform_field.plate_field_from_charge_density(8.854e-12) == pytest.approx(1.0, rel=1e-3)


def test_charged_particle_motion():
    a = charged_particles.acceleration(E_CHARGE, 1e4, M_PROTON)
    assert a == pytest.approx(E_CHARGE * 1e4 / M_PROTON)
    v = charged_particles.speed_after_potential(E_CHARGE, M_ELECTRON, 100)
    assert v == pytest.approx(5.93e6, rel=1e-2)
    t, x, y = charged_particles.trajectory(E_CHARGE, M_ELECTRON, 1e3, 1e6, 0.05)
    assert x[-1] == pytest.approx(0.05) and y[-1] == pytest.approx(
        charged_particles.exit_deflection(E_CHARGE, M_ELECTRON, 1e3, 1e6, 0.05))
    with pytest.raises(ValueError):
        charged_particles.trajectory(E_CHARGE, M_ELECTRON, 1e3, 0, 0.05)


def test_capacitance():
    c = capacitance.capacitance(0.01, 1e-3)
    assert c == pytest.approx(8.854e-11, rel=1e-3)
    assert capacitance.capacitance(0.01, 1e-3, 5) == pytest.approx(5 * c)
    assert capacitance.capacitance(0.01, 2e-3) == pytest.approx(c / 2)
    assert capacitance.charge(2e-6, 10) == pytest.approx(2e-5)
    assert capacitance.stored_energy(2e-6, 10) == pytest.approx(1e-4)
    assert capacitance.series_capacitance([2, 2]) == pytest.approx(1)
    assert capacitance.parallel_capacitance([2, 3]) == 5


def test_rc_curves():
    tau = capacitor.time_constant(1e3, 1e-3)
    assert tau == pytest.approx(1.0)
    assert capacitor.charging_voltage(10, 1e3, 1e-3, tau) == pytest.approx(10 * (1 - np.exp(-1)))
    assert capacitor.discharging_voltage(10, 1e3, 1e-3, tau) == pytest.approx(10 * np.exp(-1))
    assert capacitor.charging_current(10, 1e3, 1e-3, 0) == pytest.approx(0.01)
