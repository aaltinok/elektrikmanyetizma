"""Yeni animasyonların fizik modülleri: korunum yasaları, sınır durumları, bağımsız türetmelerle çapraz denetim."""
import math

import numpy as np
import pytest

from physics.ac import lc_circuit as lc
from physics.circuits import safety, series_parallel as sp
from physics.constants import E_CHARGE, M_ELECTRON, M_PROTON
from physics.fields import capacitance as cap
from physics.fields import charged_particles, crt
from physics.induction import eddy, self_induction as si
from physics.magnetism_10 import earth_field, magnets
from physics.magnetism_11 import cyclotron, hall, motor

L, C = 0.1, 100e-6


# ---------------- LC ----------------
def test_lc_initial_conditions_and_period():
    q0 = 1e-4
    assert lc.charge(0.0, q0, L, C) == pytest.approx(q0)
    assert lc.current(0.0, q0, L, C) == pytest.approx(0.0, abs=1e-12)
    period = 2 * math.pi * math.sqrt(L * C)
    assert lc.charge(period, q0, L, C) == pytest.approx(q0, rel=1e-9)
    assert lc.charge(period / 4, q0, L, C) == pytest.approx(0.0, abs=1e-12)     # çeyrek periyotta sığaç boş


def test_lc_energy_conserved_without_resistance_and_decays_with_it():
    t = np.linspace(0, 0.1, 500)
    uc, ul = lc.energies(t, 1e-4, L, C)
    assert np.allclose(uc + ul, uc[0], rtol=1e-9)
    assert uc[0] == pytest.approx(1e-8 / (2 * C))
    uc_r, ul_r = lc.energies(t, 1e-4, L, C, resistance=5.0)
    total = uc_r + ul_r
    assert np.all(np.diff(total) <= 1e-15) and total[-1] < 0.5 * total[0]       # R > 0: enerji azalır


def test_lc_current_is_minus_dq_dt():
    t = np.linspace(0, 0.05, 20001)
    q = lc.charge(t, 1e-4, L, C, 4.0)
    assert np.allclose(lc.current(t, 1e-4, L, C, 4.0)[10:-10], -np.gradient(q, t)[10:-10], rtol=1e-3, atol=1e-6)


def test_lc_overdamped_rejected_and_critical_value():
    rc = lc.critical_resistance(L, C)
    assert rc == pytest.approx(2 * math.sqrt(L / C))
    with pytest.raises(ValueError):
        lc.charge(0.01, 1e-4, L, C, rc)
    assert lc.damped_angular_frequency(1.0, L, C) < lc.natural_angular_frequency(L, C)


# ---------------- motor ----------------
def test_commutator_keeps_torque_positive_and_average_matches():
    phi = np.linspace(-math.pi, math.pi, 4001)
    n, b, i, a = 50, 0.3, 2.0, 0.01
    assert motor.plain_torque(n, b, i, a, phi).min() < 0 < motor.plain_torque(n, b, i, a, phi).max()
    com = motor.commutated_torque(n, b, i, a, phi)
    assert com.min() >= 0 and com.max() == pytest.approx(n * b * i * a)
    trap = getattr(np, "trapezoid", None) or np.trapz
    assert trap(com, phi) / (2 * math.pi) == pytest.approx(motor.average_commutated_torque(n, b, i, a), rel=1e-3)


def test_loop_current_flips_at_neutral_plane():
    assert motor.loop_current_sign(0.0) == 1 and motor.loop_current_sign(math.pi) == -1
    assert motor.loop_current_sign(math.pi / 2 - 0.01) == 1 and motor.loop_current_sign(math.pi / 2 + 0.01) == -1
    assert np.all(motor.loop_current_sign(np.linspace(0, 6, 7), commutated=False) == 1)


def test_motor_steady_speed_matches_average_torque_for_heavy_rotor():
    """Ağır rotorda ω neredeyse sabittir; zaman ortalaması = açı ortalaması ⇒ ω_ss = <τ>/b."""
    args = dict(turns=50, b=0.3, current_a=2.0, area=0.01, inertia=0.2, friction=0.02, t_end=60.0, n=300)
    t, phi, omega = motor.spin_up(**args)
    steady = motor.average_commutated_torque(50, 0.3, 2.0, 0.01) / 0.02
    assert omega[-1] == pytest.approx(steady, rel=0.03)
    assert np.all(np.diff(phi) > 0)                                          # hep aynı yönde döner


def test_light_rotor_dwells_at_low_torque_angles_and_plain_loop_does_not_rotate():
    args = dict(turns=50, b=0.3, current_a=2.0, area=0.01, inertia=1e-3, friction=0.02, t_end=3.0, n=300)
    _, _, omega = motor.spin_up(**args)
    steady = motor.average_commutated_torque(50, 0.3, 2.0, 0.01) / 0.02
    assert 0.5 * steady < omega[-1] < steady                                  # torkun az olduğu açılarda oyalanır
    _, _, om_plain = motor.spin_up(**args, commutated=False)
    assert abs(om_plain[-1]) < 0.01 * omega[-1]                               # komütatörsüz: salınır ve durur
    with pytest.raises(ValueError):
        motor.spin_up(50, 0.3, 2.0, 0.01, 0.0, 0.02, 1.0)


# ---------------- siklotron ----------------
def test_cyclotron_radius_sqrt_k_and_constant_half_period():
    q, m, b, v = E_CHARGE, M_PROTON, 1.0, 2000.0
    r = [cyclotron.radius_after(k, q, m, b, v) for k in (1, 4, 9)]
    assert r[1] / r[0] == pytest.approx(2.0) and r[2] / r[0] == pytest.approx(3.0)
    for k in (1, 5, 20):                                                    # yarım dönüş süresi π r/v = π m/(qB)
        half = math.pi * cyclotron.radius_after(k, q, m, b, v) / cyclotron.speed_after(k, q, m, v)
        assert half == pytest.approx(math.pi * m / (q * b), rel=1e-12)
    assert cyclotron.cyclotron_frequency(q, m, b) == pytest.approx(1 / (2 * math.pi * m / (q * b)), rel=1e-12)


def test_cyclotron_energy_and_crossings():
    q, m, b, v, R = E_CHARGE, M_PROTON, 1.0, 5000.0, 0.5
    emax = cyclotron.max_kinetic_energy(q, m, b, R)
    assert emax == pytest.approx(0.5 * m * (q * b * R / m) ** 2)
    n = cyclotron.crossings_to_reach(R, q, m, b, v)
    assert cyclotron.kinetic_energy_after(n, q, v) >= emax > cyclotron.kinetic_energy_after(n - 1, q, v)
    assert cyclotron.radius_after(n, q, m, b, v) >= R * (1 - 1e-9)


def test_cyclotron_path_is_continuous_and_alternates_dees():
    x, y, idx = cyclotron.path(6, E_CHARGE, M_PROTON, 1.0, 2000.0, points=80)
    for k in range(1, 6):
        end, start = np.where(idx == k)[0][-1], np.where(idx == k + 1)[0][0]
        assert math.hypot(x[end] - x[start], y[end] - y[start]) < 1e-9        # yarım çemberler uç uca
        assert abs(x[start]) < 1e-9                                           # aralık çizgisi x = 0'da geçilir
    assert x[idx == 1].min() >= -1e-12 and x[idx == 2].max() <= 1e-12         # tek: sağ dee, çift: sol dee
    with pytest.raises(ValueError):
        cyclotron.path(3, -E_CHARGE, M_PROTON, 1.0, 2000.0)


# ---------------- Hall ----------------
def test_hall_voltage_sign_formula_and_force_balance():
    i, b, n, t, w = 0.01, 0.1, 1e22, 5e-4, 5e-3
    ve = hall.hall_voltage(i, b, n, -E_CHARGE, t)
    vh = hall.hall_voltage(i, b, n, +E_CHARGE, t)
    assert ve == pytest.approx(-vh) and vh == pytest.approx(i * b / (n * E_CHARGE * t))
    assert hall.carrier_type(ve).startswith("elektron") and hall.carrier_type(vh).startswith("boşluk")
    assert hall.hall_field(i, b, n, E_CHARGE, w, t) * w == pytest.approx(abs(vh), rel=1e-12)   # kuvvet dengesi
    assert hall.carrier_density(i, b, vh, E_CHARGE, t) == pytest.approx(n, rel=1e-12)          # geri çıkarım
    assert abs(hall.hall_voltage(i, b, 8.5e28, -E_CHARGE, t)) < 1e-3                           # metallerde çok küçük
    with pytest.raises(ValueError):
        hall.hall_voltage(i, b, 0.0, E_CHARGE, t)


# ---------------- CRT ----------------
def test_crt_deflection_matches_independent_kinematics():
    vp, plate, d, big_l, vacc = 40.0, 0.04, 0.01, 0.20, 1000.0
    v0 = crt.beam_speed(vacc)
    e_field = vp / d
    a = E_CHARGE * e_field / M_ELECTRON
    t = plate / v0
    y1 = 0.5 * a * t**2
    vy = a * t
    expected = y1 + vy * big_l / v0                                          # çıkıştan sonra doğrusal yol
    assert crt.screen_deflection(vp, plate, d, big_l, vacc) == pytest.approx(expected, rel=1e-9)
    assert y1 == pytest.approx(charged_particles.exit_deflection(E_CHARGE, M_ELECTRON, e_field, v0, plate), rel=1e-9)
    assert crt.screen_deflection(2 * vp, plate, d, big_l, vacc) == pytest.approx(2 * expected)   # doğrusal
    assert crt.sensitivity(plate, d, big_l, vacc) * vp == pytest.approx(expected)


def test_lissajous_shapes_and_sawtooth():
    t = np.linspace(0, 1, 2001)
    x, y = crt.lissajous(t, 1, 1, 0.0)
    assert np.allclose(x, y)                                                 # 1:1, faz 0 → doğru
    x, y = crt.lissajous(t, 1, 1, 90.0)
    assert np.allclose(x**2 + y**2, 1.0)                                     # 1:1, faz 90° → çember
    x, y = crt.lissajous(t, 1, 2, 0.0)
    assert np.allclose(y, 2 * x * np.sqrt(1 - x**2) * np.sign(np.cos(2 * np.pi * t)), atol=1e-9)   # 1:2 → sekiz
    s = crt.sawtooth(np.linspace(0, 1, 1001), 2.0)
    assert s.min() >= -1 - 1e-9 and s.max() <= 1 + 1e-9 and s[0] == pytest.approx(-1.0)     # soldan başlar
    one_period = crt.sawtooth(np.linspace(0, 0.4999, 50), 2.0)
    assert np.all(np.diff(one_period) > 0) and one_period[-1] == pytest.approx(1.0, abs=0.01)   # yükselir, sağ uca varır
    with pytest.raises(ValueError):
        crt.beam_speed(0)


# ---------------- dielektrik ----------------
def test_slab_capacitance_limits_and_states():
    a, d = 0.01, 1e-3
    c0 = cap.capacitance(a, d)
    assert cap.slab_capacitance(a, d, 4.0, 0.0) == pytest.approx(c0)
    assert cap.slab_capacitance(a, d, 4.0, 1.0) == pytest.approx(4 * c0)
    assert cap.slab_capacitance(a, d, 4.0, 0.5) == pytest.approx(2.5 * c0)
    bat = cap.slab_states(a, d, 4.0, 1.0, 10.0, battery_connected=True)
    assert bat["V"] == 10.0 and bat["Q"] == pytest.approx(4 * c0 * 10) and bat["U"] == pytest.approx(4 * 0.5 * c0 * 100)
    iso = cap.slab_states(a, d, 4.0, 1.0, 10.0, battery_connected=False)
    assert iso["Q"] == pytest.approx(c0 * 10) and iso["V"] == pytest.approx(10 / 4) and iso["U"] == pytest.approx(0.5 * c0 * 100 / 4)
    with pytest.raises(ValueError):
        cap.slab_capacitance(a, d, 4.0, 1.2)


# ---------------- sigorta ----------------
def test_fuse_melt_time_is_consistent_with_temperature_model():
    i_n, tau = 10.0, 2.0
    for i in (11.0, 15.0, 40.0):
        tm = safety.fuse_melt_time(i, i_n, tau)
        assert safety.fuse_temperature_ratio(tm, i, i_n, tau) == pytest.approx(1.0, rel=1e-9)
    assert safety.fuse_melt_time(10.0, i_n, tau) == math.inf and safety.fuse_melt_time(5.0, i_n, tau) == math.inf
    times = [safety.fuse_melt_time(i, i_n, tau) for i in (11, 15, 30, 100)]
    assert times == sorted(times, reverse=True)                              # akım arttıkça daha çabuk erir
    assert safety.fuse_temperature_ratio(1e6, 5.0, i_n, tau) == pytest.approx(0.25)   # sınır değer (I/I_n)²
    with pytest.raises(ValueError):
        safety.fuse_melt_time(20.0, 0.0, tau)


# ---------------- pil / yük ----------------
def test_maximum_power_transfer_at_matched_load():
    emf, r = 12.0, 2.0
    rs = np.linspace(0.1, 20, 4000)
    p = np.array([sp.load_power(emf, r, x) for x in rs])
    assert rs[np.argmax(p)] == pytest.approx(sp.max_power_load(r), abs=0.01)
    assert p.max() == pytest.approx(emf**2 / (4 * r), rel=1e-4)
    assert sp.source_efficiency(r, r) == pytest.approx(0.5) and sp.source_efficiency(r, 100 * r) > 0.99


# ---------------- RL / girdap diski ----------------
def test_rl_decay_and_brightness():
    tau = si.rl_time_constant(0.5, 10.0)
    assert si.rl_decay_current(2.0, 10.0, 0.5, tau) == pytest.approx(2.0 / math.e)
    grow, decay = si.rl_growth_current(10, 5, 0.5, 0.03), si.rl_decay_current(2.0, 5.0, 0.5, 0.03)
    assert grow + decay == pytest.approx(2.0, rel=1e-9)                      # V/R = 2 A: büyüme + sönüm = sabit
    assert si.bulb_brightness(1.0, 2.0) == pytest.approx(0.25)


def test_disk_spindown_model():
    t = np.linspace(0, 5, 20001)
    w = eddy.disk_spindown_omega(t, 20.0, 0.01, 0.05)
    assert np.allclose(0.01 * np.gradient(w, t)[5:-5], -0.05 * w[5:-5], rtol=1e-3)         # J dω/dt = −kω
    theta = eddy.disk_angle(t, 20.0, 0.01, 0.05)
    trap = getattr(np, "trapezoid", None) or np.trapz
    assert theta[-1] == pytest.approx(trap(w, t), rel=1e-5)
    assert eddy.disk_angle(1e4, 20.0, 0.01, 0.05) == pytest.approx(20.0 * 0.01 / 0.05)    # sınır açı
    slot = eddy.slotted_damping(0.05, 0.3)
    assert slot == pytest.approx(0.015) and eddy.disk_spindown_omega(2.0, 20, 0.01, slot) > eddy.disk_spindown_omega(2.0, 20, 0.01, 0.05)
    with pytest.raises(ValueError):
        eddy.slotted_damping(0.05, 1.5)


# ---------------- pusula ve demir tozu ----------------
def test_compass_oscillation():
    b_h = 27e-6
    t = np.linspace(0, 6, 6001)
    theta, eq = earth_field.compass_response(t, 10e-6, b_h, 1.0, 0.1)
    assert eq == pytest.approx(math.degrees(math.atan(10 / 27)))
    assert theta[0] == pytest.approx(0.0, abs=1e-9) and theta.max() > 1.2 * eq       # aşma
    assert theta[-1] == pytest.approx(eq, rel=0.02)
    assert theta[1] < 1e-3                                                            # başlangıçta durgun: θ ≈ ½θ̈t² çok küçük
    assert earth_field.compass_angular_frequency(1.0, 20e-6, b_h) > earth_field.compass_angular_frequency(1.0, 5e-6, b_h)
    theta_crit, _ = earth_field.compass_response(t, 10e-6, b_h, 1.0, 0.95)
    assert theta_crit.max() < theta.max()                                             # güçlü sönüm aşmayı azaltır
    with pytest.raises(ValueError):
        earth_field.compass_response(t, 10e-6, b_h, 1.0, 1.0)


def test_two_dipole_field_attract_adds_repel_cancels_at_midpoint():
    mid = np.array([0.0])
    bx_a, by_a = magnets.two_dipole_field(mid, mid, 2.0, attract=True)
    bx_r, by_r = magnets.two_dipole_field(mid, mid, 2.0, attract=False)
    assert bx_a[0] > 0 and abs(by_a[0]) < 1e-12
    assert abs(bx_r[0]) < 1e-12 and abs(by_r[0]) < 1e-12
