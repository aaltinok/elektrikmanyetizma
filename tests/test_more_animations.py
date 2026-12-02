"""12 yeni animasyonun kare düzeyinde fiziksel doğrulaması (kareler fizik motoruyla tutarlı mı?)."""
import numpy as np
import pytest

from physics.ac import lc_circuit as lc
from physics.circuits import safety
from physics.constants import E_CHARGE, M_PROTON
from physics.induction import eddy
from physics.magnetism_10 import earth_field
from physics.magnetism_11 import cyclotron, hall
from viz.animations.circuits_extra import battery_load_figure, fuse_figure, lc_oscillation_figure, rl_bulb_figure
from viz.animations.fields_extra import FILINGS_KINDS, compass_figure, crt_figure, dielectric_figure, eddy_disk_figure, filings_figure
from viz.animations.motion_extra import cyclotron_figure, hall_figure, motor_figure


def has_controls(fig):
    names = [b["label"] for m in fig.layout.updatemenus for b in m["buttons"]]
    return "⏮ Başa" in names and "▶ Oynat" in names and len(fig.frames) > 10 and fig.layout.sliders


# ---------- LC ----------
def test_lc_frames_follow_energy_exchange():
    q0, L, C = 1e-4, 0.1, 100e-6
    fig = lc_oscillation_figure(q0, L, C, 0.0, n_frames=100, periods=2.0)
    assert has_controls(fig)
    uc = np.array([f.data[3].y[0] for f in fig.frames])      # U_C işaretçisi
    ul = np.array([f.data[4].y[0] for f in fig.frames])
    assert np.allclose(uc + ul, uc[0], rtol=1e-3)            # toplam enerji sabit
    assert uc[0] == pytest.approx(uc.max()) and ul[0] == pytest.approx(0.0, abs=1e-9)
    assert fig.data[3 + 1].text[0] == fig.frames[0].data[1].text[0]                         # durağan görünüm = 0. kare
    plates_sizes = [f.data[0].marker.size[0] for f in fig.frames]
    assert plates_sizes[0] == pytest.approx(32.0) and min(plates_sizes) < 9      # sığaç boşalınca işaretler küçülür


def test_lc_damped_total_energy_decreases():
    fig = lc_oscillation_figure(1e-4, 0.1, 100e-6, 5.0, n_frames=100, periods=3.0)
    total = [f.data[3].y[0] + f.data[4].y[0] for f in fig.frames]
    assert total[-1] < 0.6 * total[0]
    with pytest.raises(ValueError):
        lc_oscillation_figure(1e-4, 0.1, 100e-6, lc.critical_resistance(0.1, 100e-6))


# ---------- RL ampul ----------
def test_rl_bulb_coil_lags_plain_bulb():
    fig = rl_bulb_figure(12.0, 20.0, 2.0, n_frames=60)
    assert has_controls(fig)
    colors = [f.data[0].marker.color for f in fig.frames]
    assert colors[0] == (0.0, 0.0) and colors[1][0] == 1.0 and colors[1][1] < 0.1      # A anında, B gecikir
    b = [c[1] for c in colors]
    assert b == sorted(b) and b[-1] > 0.95                                              # B tek yönlü artar, sonunda tam parlak


# ---------- sigorta ----------
def test_fuse_blows_exactly_at_melt_time():
    i, i_n, tau = 25.0, 10.0, 2.0
    fig = fuse_figure(i, i_n, tau, n_frames=100)
    melt = safety.fuse_melt_time(i, i_n, tau)
    t_marks = [f.data[2].x[0] for f in fig.frames]
    blown_frames = [k for k, f in enumerate(fig.frames) if len(f.data[0].x) > 2]          # tel ikiye ayrılmış (boşluk var)
    assert blown_frames and t_marks[blown_frames[0]] >= melt - 1e-9
    assert t_marks[blown_frames[0] - 1] < melt
    assert fig.frames[blown_frames[0]].data[1].marker.size > 0 and fig.frames[0].data[1].marker.size == 0   # kıvılcım
    ratios = [f.data[2].y[0] for f in fig.frames[: blown_frames[0]]]
    assert ratios == sorted(ratios) and ratios[-1] < 1.0 + 1e-9


def test_fuse_below_rating_never_blows():
    fig = fuse_figure(8.0, 10.0, 2.0)
    assert all(len(f.data[0].x) == 2 for f in fig.frames)                                  # tel hiç kopmaz
    assert max(f.data[2].y[0] for f in fig.frames) < 1.0


# ---------- pil yükü ----------
def test_battery_sweep_peak_power_at_internal_resistance():
    fig = battery_load_figure(12.0, 2.0, 0.1, 100.0, n_frames=200)
    assert has_controls(fig)
    p = [f.data[1].y[0] for f in fig.frames]
    r = [f.data[1].x[0] for f in fig.frames]
    assert r[int(np.argmax(p))] == pytest.approx(2.0, rel=0.1)
    assert max(p) == pytest.approx(12.0**2 / 8, rel=1e-2)
    v = [f.data[0].y[0] for f in fig.frames]
    assert v == sorted(v, reverse=True)                                                 # R azalınca uç gerilimi düşer


# ---------- DC motor ----------
def test_motor_frames_commutate_and_spin_one_way():
    fig = motor_figure(50, 0.3, 2.0, 0.01, 0.2, 0.02, t_end=20.0, n_frames=120)
    assert has_controls(fig)
    omega = [f.data[4].y[0] for f in fig.frames]
    assert omega[0] == 0 and omega[-1] > omega[10] > 0                                    # hızlanır
    tau = [f.data[3].y[0] for f in fig.frames]
    assert min(tau) >= 0 and max(tau) <= 50 * 0.3 * 2.0 * 0.01 + 1e-9                    # komütatörlü tork hiç negatif değil
    labels = {tuple(f.data[0].text) for f in fig.frames}
    assert ("•", "×") in labels and ("×", "•") in labels                                  # akım yönü değişir
    colors = {f.data[1].line.color for f in fig.frames}
    assert len(colors) == 2                                                               # yarım halkaların rengi yer değiştirir


# ---------- siklotron ----------
def test_cyclotron_frames_match_path_and_energy():
    n = 10
    fig = cyclotron_figure(E_CHARGE, M_PROTON, 1.0, 2000.0, n_half_turns=n, frames_per_half=8)
    assert has_controls(fig) and len(fig.frames) == n * 8
    xs, ys, idx = cyclotron.path(n, E_CHARGE, M_PROTON, 1.0, 2000.0, points=60)
    last = fig.frames[-1]
    assert last.data[1].x[0] == pytest.approx(xs[-1] * 1e3, rel=1e-6) and last.data[1].y[0] == pytest.approx(ys[-1] * 1e3, rel=1e-6)
    assert last.data[3].y[0] == pytest.approx(cyclotron.kinetic_energy_after(n, E_CHARGE, 2000.0) / E_CHARGE / 1e3)   # keV
    texts = {f.data[2].text[0] for f in fig.frames}
    assert texts == {"← E", "E →"}                                                         # alan yönü her yarım dönüşte döner


# ---------- Hall ----------
@pytest.mark.parametrize("electrons, sign", [(True, -1), (False, +1)])
def test_hall_voltage_sign_and_saturation(electrons, sign):
    fig = hall_figure(0.01, 0.1, 1e22, 5e-4, 5e-3, electrons=electrons)
    v = [f.data[3].y[0] for f in fig.frames]
    expected = hall.hall_voltage(0.01, 0.1, 1e22, (-E_CHARGE if electrons else E_CHARGE), 5e-4) * 1e3
    assert v[0] == pytest.approx(0.0, abs=1e-12)
    assert np.sign(v[-1]) == sign and abs(v[-1]) == pytest.approx(abs(expected), rel=0.1)
    assert abs(v[-1] - v[-2]) < abs(v[1] - v[0])                                          # doyuma: artış yavaşlar
    top = fig.frames[-1].data[1].textfont.size
    assert top > fig.frames[0].data[1].textfont.size                                      # kenar yükü birikir


def test_hall_carriers_deflect_toward_plus_y_and_stop_at_edge():
    fig = hall_figure(0.01, 0.1, 1e22, 5e-4, 5e-3, True)
    y0 = np.array(fig.frames[0].data[0].y)
    y_end = np.array(fig.frames[-1].data[0].y)
    assert y_end.mean() > y0.mean() and y_end.max() <= 1.85 + 1e-9


# ---------- osiloskop ----------
def test_crt_xy_closes_curve_and_scales_linearly():
    fig = crt_figure("xy", 1, 1, 0.0, 40.0, 40.0)
    assert has_controls(fig)
    last = fig.frames[-1]
    xs, ys = np.array(last.data[0].x), np.array(last.data[0].y)
    assert np.allclose(xs, ys, atol=1e-9)                                                  # 1:1, faz 0 → x = y doğrusu
    fig2 = crt_figure("xy", 1, 1, 0.0, 80.0, 80.0)
    assert np.abs(fig2.frames[-1].data[0].x).max() == pytest.approx(2 * np.abs(xs).max(), rel=1e-6)   # gerilim ×2 → sapma ×2
    circle = crt_figure("xy", 1, 1, 90.0, 40.0, 40.0).frames[-1]
    assert np.allclose(np.hypot(circle.data[0].x, circle.data[0].y), np.hypot(circle.data[0].x, circle.data[0].y)[0], rtol=1e-6)
    with pytest.raises(ValueError):
        crt_figure("karma", 1, 1, 0.0, 1.0, 1.0)


def test_crt_time_base_sweeps_left_to_right():
    fig = crt_figure("zaman", 1, 3, 0.0, 40.0, 40.0)
    x = np.array(fig.frames[-1].data[0].x)
    assert x[0] < x[len(x) // 2] < x[-1] and np.sum(np.diff(x) < -0.1) <= 1                # testere: soldan sağa, tek geri dönüş


# ---------- dielektrik ----------
@pytest.mark.parametrize("battery", [True, False])
def test_dielectric_bars_follow_states(battery):
    fig = dielectric_figure(0.01, 1e-3, 4.0, 10.0, battery)
    assert has_controls(fig)
    first, last = fig.frames[0].data[3].y, fig.frames[-1].data[3].y
    assert tuple(first) == (1.0, 1.0, 1.0, 1.0) and last[0] == pytest.approx(4.0)         # C ×ε_r
    if battery:
        assert last[2] == pytest.approx(1.0) and last[1] == pytest.approx(4.0) and last[3] == pytest.approx(4.0)
    else:
        assert last[1] == pytest.approx(1.0) and last[2] == pytest.approx(0.25) and last[3] == pytest.approx(0.25)
    assert fig.frames[-1].data[0].x[0] == pytest.approx(0.5)                               # dielektrik tamamen içeride
    assert fig.frames[-1].data[0].x[1] == pytest.approx(6.0) and fig.frames[0].data[0].x[0] == pytest.approx(5.5)   # sağ kenar sabit


# ---------- demir tozu ----------
@pytest.mark.parametrize("kind", FILINGS_KINDS)
def test_filings_align_with_field_over_time(kind):
    from viz.animations.fields_extra import _filings_field
    fig = filings_figure(kind, n_grid=16)
    assert has_controls(fig)

    def alignment(frame):
        xs, ys = np.array(frame.data[0].x, float).reshape(-1, 3), np.array(frame.data[0].y, float).reshape(-1, 3)
        seg = np.stack([xs[:, 1] - xs[:, 0], ys[:, 1] - ys[:, 0]], axis=1)
        bx, by = _filings_field(kind, (xs[:, 0] + xs[:, 1]) / 2, (ys[:, 0] + ys[:, 1]) / 2)
        cos = np.abs(seg[:, 0] * bx + seg[:, 1] * by) / (np.hypot(seg[:, 0], seg[:, 1]) * np.hypot(bx, by))
        return cos.mean()

    start, end = alignment(fig.frames[0]), alignment(fig.frames[-1])
    assert end > 0.9 and end > start + 0.2                                                 # rastgele → büyük ölçüde hizalı
    with pytest.raises(ValueError):
        filings_figure("karma")


# ---------- pusula salınımı ----------
def test_compass_frames_overshoot_and_settle():
    b_h = 27e-6
    fig = compass_figure(10e-6, b_h, 1.0, 0.12, n_frames=120)
    assert has_controls(fig)
    theta = np.array([f.data[2].y[0] for f in fig.frames])
    eq = earth_field.equilibrium_angle_deg(10e-6, b_h)
    assert theta[0] == pytest.approx(0.0, abs=1e-6) and theta.max() > 1.2 * eq and theta[-1] == pytest.approx(eq, rel=0.06)
    tip = (fig.frames[-1].data[0].x[1], fig.frames[-1].data[0].y[1])
    assert np.degrees(np.arctan2(tip[0], tip[1])) == pytest.approx(theta[-1], abs=1e-6)  # iğne çizimi θ ile tutarlı


# ---------- girdap diski ----------
def test_eddy_disk_slotted_spins_longer():
    fig = eddy_disk_figure(20.0, 0.01, 0.05, 0.3, n_frames=72)
    assert has_controls(fig)
    w_full = np.array([f.data[6].y[0] for f in fig.frames])
    w_slot = np.array([f.data[7].y[0] for f in fig.frames])
    assert w_full[0] == pytest.approx(20.0) and w_slot[0] == pytest.approx(20.0)
    assert np.all(w_slot[1:] > w_full[1:]) and w_full[-1] < w_slot[-1]
    assert eddy.disk_spindown_omega(0.0, 20.0, 0.01, 0.05) == pytest.approx(20.0)
    loop_widths = [f.data[2].line.width for f in fig.frames]                              # girdap akımı ω ile azalır
    assert loop_widths[0] > loop_widths[-1]


# ---------- durağan görünüm = 0. kare (ilk çizim ile animasyonun başı aynı olmalı) ----------
def _all_new_figures():
    return {
        "lc": lc_oscillation_figure(1e-4, 0.1, 100e-6), "lc_r": lc_oscillation_figure(1e-4, 0.1, 100e-6, 5.0),
        "rl": rl_bulb_figure(12.0, 20.0, 2.0), "fuse": fuse_figure(25.0, 10.0, 2.0), "bat": battery_load_figure(12.0, 2.0, 0.1, 100.0),
        "motor": motor_figure(50, 0.3, 2.0, 0.01, 0.2, 0.02, t_end=10.0), "cyc": cyclotron_figure(E_CHARGE, M_PROTON, 1.0, 2000.0),
        "hall": hall_figure(0.01, 0.1, 1e22, 5e-4, 5e-3, True), "crt": crt_figure("xy", 3, 2, 90.0, 40.0, 40.0),
        "diel": dielectric_figure(0.01, 1e-3, 4.0, 10.0, True), "fil": filings_figure("repel"),
        "comp": compass_figure(10e-6, 27e-6, 1.0, 0.12), "eddy": eddy_disk_figure(20.0, 0.01, 0.05),
    }


@pytest.mark.parametrize("name", list(_all_new_figures()))
def test_initial_view_matches_first_frame_positions(name):
    fig = _all_new_figures()[name]
    frame0 = fig.frames[0]
    for idx, upd in zip(frame0.traces, frame0.data):
        base = fig.data[idx]
        for attr in ("x", "y"):
            a, b = getattr(upd, attr, None), getattr(base, attr, None)
            if a is None or b is None or len(a) != len(b) or len(a) == 0:
                continue
            try:
                assert np.allclose(np.asarray(a, dtype=float), np.asarray(b, dtype=float), equal_nan=True, atol=1e-9), (name, idx, attr)
            except (TypeError, ValueError):
                pass                                                                # sayısal olmayan (None içeren) yollar atlanır
