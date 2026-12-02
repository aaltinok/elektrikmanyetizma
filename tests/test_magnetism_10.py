import numpy as np
import pytest

from physics.magnetism_10 import earth_field, magnets, wire_field


def test_wire_field_value():
    # 10 A, 5 cm -> 4e-5 T
    assert wire_field.field_magnitude(10, 0.05) == pytest.approx(4e-5, rel=1e-6)


def test_wire_field_circulates_counterclockwise():
    bx, by = wire_field.field_grid(np.array([1.0]), np.array([0.0]), [(0, 0, 5.0)])
    assert abs(bx[0]) < 1e-15 and by[0] > 0          # +x konumunda alan +y
    bx, by = wire_field.field_grid(np.array([1.0]), np.array([0.0]), [(0, 0, -5.0)])
    assert by[0] < 0


def test_opposite_wires_cancel_midpoint_not():
    wires = [(-1, 0, 5.0), (1, 0, -5.0)]
    bx, by = wire_field.field_grid(np.array([0.0]), np.array([0.0]), wires)
    assert by[0] != 0  # zıt akımlar arada alanı toplar
    wires = [(-1, 0, 5.0), (1, 0, 5.0)]
    bx, by = wire_field.field_grid(np.array([0.0]), np.array([0.0]), wires)
    assert abs(by[0]) < 1e-15  # aynı yönlü akımlar tam ortada sıfırlar


def test_dipole_axis_direction():
    bx, by = magnets.dipole_field(np.array([2.0]), np.array([0.0]))
    assert bx[0] > 0  # eksen üzerinde m ile aynı yön
    bx, by = magnets.dipole_field(np.array([0.0]), np.array([2.0]))
    assert bx[0] < 0  # ekvatorda ters yön


def test_pole_force_ratio():
    assert magnets.pole_force_ratio(2.0) == pytest.approx(0.25)
    with pytest.raises(ValueError):
        magnets.pole_force_ratio(0)


def test_earth_components():
    bh = earth_field.horizontal_component(5e-5, 60)
    bz = earth_field.vertical_component(5e-5, 60)
    assert bh == pytest.approx(2.5e-5)
    assert np.hypot(bh, bz) == pytest.approx(5e-5)


def test_compass_deflection():
    assert earth_field.compass_deflection_deg(2.5e-5, 2.5e-5) == pytest.approx(45.0)
    assert earth_field.compass_deflection_deg(0.0, 2.5e-5) == 0.0
