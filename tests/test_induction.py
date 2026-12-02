import numpy as np
import pytest

from physics.induction import emf, faraday, lenz, self_induction as si

_trapezoid = getattr(np, "trapezoid", None) or np.trapz  # numpy 1.x ve 2.x uyumu


def test_faraday_emf():
    assert faraday.induced_emf(100, 0.02, 0.1) == pytest.approx(-20.0)
    with pytest.raises(ValueError):
        faraday.induced_emf(100, 0.02, 0)
    assert faraday.induced_current(-20, 10) == pytest.approx(-2)


def test_flux_reexport():
    assert faraday.magnetic_flux(0.5, 0.2, 0) == pytest.approx(0.1)


def test_numeric_derivative_matches_analytic():
    t = np.linspace(0, 1, 2001)
    phi = 0.3 * np.sin(2 * np.pi * t)
    e = faraday.emf_from_flux_series(10, t, phi)
    analytic = -10 * 0.3 * 2 * np.pi * np.cos(2 * np.pi * t)
    assert np.allclose(e[5:-5], analytic[5:-5], rtol=1e-2, atol=1e-2)


def test_magnet_pass_signals_properties():
    t, z, phi, e = faraday.magnet_pass_signals(1.0, 0.02, 100, 1.0, 0.1, 0.2)
    assert phi.max() > 0 and z[0] > 0 > z[-1]
    # Akı z=0'da (halkanın içinde) en büyüktür
    assert abs(z[np.argmax(phi)]) < 0.01
    # EMK çift fazlı: işaret değiştirir; toplam ∫ε dt ≈ −N(Φ_son − Φ_ilk)
    assert e.max() > 0 > e.min()
    integral = _trapezoid(e, t)
    assert integral == pytest.approx(-100 * (phi[-1] - phi[0]), rel=1e-2, abs=1e-6)


def test_lenz_directions():
    assert lenz.induced_current_sense(lenz.DISARI, lenz.ARTIYOR) == lenz.SAAT_YONU
    assert lenz.induced_current_sense(lenz.DISARI, lenz.AZALIYOR) == lenz.SAAT_TERSI
    assert lenz.induced_current_sense(lenz.ICERI, lenz.ARTIYOR) == lenz.SAAT_TERSI
    assert lenz.induced_current_sense(lenz.ICERI, lenz.AZALIYOR) == lenz.SAAT_YONU
    assert lenz.induced_field_direction(lenz.DISARI, lenz.ARTIYOR) == lenz.ICERI
    with pytest.raises(ValueError):
        lenz.induced_field_direction("yukarı", lenz.ARTIYOR)


def test_self_induction():
    assert si.self_induced_emf(2.0, 3.0, 0.5) == pytest.approx(-12.0)
    l_h = si.solenoid_inductance(1000, 1e-4, 0.1)
    assert l_h == pytest.approx(4e-7 * np.pi * 1e6 * 1e-4 / 0.1)
    assert si.stored_energy(2.0, 3.0) == pytest.approx(9.0)
    assert si.rl_time_constant(0.5, 10) == pytest.approx(0.05)
    assert si.rl_growth_current(10, 5, 0.5, 100) == pytest.approx(2.0, rel=1e-6)
    assert si.rl_growth_current(10, 5, 0.5, 0) == pytest.approx(0.0)


def test_motional_and_generator_emf():
    assert emf.motional_emf(0.5, 0.4, 5) == pytest.approx(1.0)
    assert emf.motional_emf(0.5, 0.4, 5, 0) == pytest.approx(0, abs=1e-12)
    rod = emf.rod_on_rails(0.5, 0.4, 5, 2.0)
    assert rod["emf"] == pytest.approx(1.0) and rod["current"] == pytest.approx(0.5)
    assert rod["power"] == pytest.approx(rod["force"] * 5)  # mekanik güç = elektriksel güç
    assert emf.generator_peak_emf(100, 0.2, 0.01, 100) == pytest.approx(20.0)
    t = np.linspace(0, 0.1, 5)
    assert emf.generator_emf(100, 0.2, 0.01, 100, t)[0] == pytest.approx(0)
