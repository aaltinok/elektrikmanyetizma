import math

import pytest

from physics.circuits import current_resistance as cr
from physics.circuits import ohm, power_energy, safety, series_parallel as sp


def test_current_basic():
    assert ohm.current(10, 5) == 2.0


def test_zero_resistance():
    with pytest.raises(ValueError):
        ohm.current(10, 0)


def test_voltage_and_resistance():
    assert ohm.voltage(2, 5) == 10
    assert ohm.resistance(10, 2) == 5
    with pytest.raises(ValueError):
        ohm.resistance(10, 0)


def test_vi_curve_is_linear():
    v, i = ohm.vi_curve(4.0, 12.0, n=5)
    assert v[-1] == 12.0 and i[-1] == pytest.approx(3.0)
    assert i[2] == pytest.approx(v[2] / 4.0)


def test_current_and_charge():
    assert cr.current(10, 5) == 2
    assert cr.charge_passed(2, 5) == 10
    assert cr.electron_count(1.602176634e-19) == pytest.approx(1.0)
    assert cr.potential_difference(12, 4) == 3


def test_wire_resistance_scaling():
    r1 = cr.wire_resistance(1.68e-8, 1.0, cr.area_from_diameter(1e-3))
    r_long = cr.wire_resistance(1.68e-8, 2.0, cr.area_from_diameter(1e-3))
    r_thick = cr.wire_resistance(1.68e-8, 1.0, cr.area_from_diameter(2e-3))
    assert r_long == pytest.approx(2 * r1)
    assert r_thick == pytest.approx(r1 / 4)


def test_drift_velocity_is_tiny():
    v = cr.drift_velocity(1.0, cr.COPPER_FREE_ELECTRON_DENSITY, cr.area_from_diameter(1e-3))
    assert 1e-6 < v < 1e-3


def test_series_parallel():
    assert sp.series_resistance([2, 3, 5]) == 10
    assert sp.parallel_resistance([6, 3]) == pytest.approx(2.0)
    assert sp.parallel_resistance([4, 4, 4, 4]) == pytest.approx(1.0)
    with pytest.raises(ValueError):
        sp.parallel_resistance([0, 2])
    with pytest.raises(ValueError):
        sp.series_resistance([])


def test_cells():
    assert sp.series_cells(1.5, 0.2, 3) == (4.5, pytest.approx(0.6))
    assert sp.parallel_cells(1.5, 0.2, 4) == (1.5, pytest.approx(0.05))


def test_circuits_energy_conservation():
    s = sp.series_circuit(12, 1, [3, 4, 4])
    assert s["current"] == pytest.approx(1.0)
    assert sum(s["drops"]) + s["current"] * 1 == pytest.approx(12)
    p = sp.parallel_circuit(10, 0, [5, 20])
    assert p["branch_currents"] == pytest.approx([2.0, 0.5])
    assert sum(p["branch_currents"]) == pytest.approx(p["current"])


def test_terminal_voltage_drops_with_load():
    assert sp.terminal_voltage(12, 0.5, 2) == pytest.approx(11.0)


def test_power_energy():
    assert power_energy.electric_power(220, 5) == 1100
    assert power_energy.power_from_current(2, 10) == 40
    assert power_energy.power_from_voltage(10, 5) == 20
    assert power_energy.joule_heat(2, 10, 3) == 120
    assert power_energy.kilowatt_hours(2000, 3) == pytest.approx(6.0)
    assert power_energy.energy_cost(6.0, 2.5) == pytest.approx(15.0)


def test_safety():
    assert safety.total_current([1100, 2200]) == pytest.approx(15.0)
    assert safety.fuse_trips(15.0, 10.0)
    assert not safety.fuse_trips(8.0, 10.0)
    assert safety.body_current(220, 1000) == pytest.approx(0.22)
    assert safety.risk_level(0.0001) == "Algılanmaz"
    assert "Hayati" in safety.risk_level(0.22)
    assert math.isclose(safety.body_current(12, 1000), 0.012)
