"""Yeni animasyonlar, erişilebilirlik katmanı ve karşılaştırma grafikleri."""
import numpy as np
import plotly.graph_objects as go
import pytest

from physics.ac import rlc_ac
from physics.circuits import series_parallel as sp
from physics.constants import E_CHARGE, M_PROTON
from physics.induction.faraday import magnet_pass_signals
from physics.magnetism_11.lorentz import boris_trajectory, cyclotron_period
from viz.accessibility import COLORBLIND_MAP, apply_colorblind, describe_figure, describe_mpl_figure, strip_motion
from viz.animations._common import SPEEDS
from viz.animations.electron_flow import electron_flow_compare_figure
from viz.animations.field_flow import electric_flow_figure, magnetic_flow_figure, simulate_flow
from viz.animations.lorentz_animation import lorentz_compare_figure
from viz.animations.phasor_animation import phasor_wave_figure, resonance_sweep_figure
from viz.animations.transformer_animation import transformer_figure
from viz.plots_2d.circuit_plot import circuit_flow_figure, flow_segments
from viz.plots_2d.extras_plot import emf_speed_compare_figure
from viz.plots_2d.field_lines import field_lines_figure
from viz.style import PALETTE

R = [10.0, 20.0, 30.0]


def labels(fig):
    return [b["label"] for m in fig.layout.updatemenus for b in m["buttons"]]


# ---------- ortak denetimler ----------
def test_controls_include_speed_and_rewind():
    fig = electron_flow_compare_figure(0.3, 0.9)
    names = labels(fig)
    assert "⏮ Başa" in names and "⏸ Durdur" in names and "▶ Oynat" in names
    assert [f"Hız {label}" for _, label in SPEEDS] == [n for n in names if n.startswith("Hız")]
    speeds = [b["args"][1]["frame"]["duration"] for b in fig.layout.updatemenus[1]["buttons"]]
    assert speeds == sorted(speeds, reverse=True) and speeds[2] == pytest.approx(60)  # 1× = taban süre


def test_slider_present_when_requested():
    ph = phasor_wave_figure(10, 1, 30, 50)
    assert ph.layout.sliders and len(ph.layout.sliders[0].steps) == len(ph.frames)
    assert ph.layout.margin.b >= 150


# ---------- canlı devre akımı ----------
def test_flow_segments_obey_kirchhoff():
    res = sp.parallel_circuit(12, 0, R)
    segs = flow_segments("paralel", R, res["branch_currents"])
    total = res["current"]
    assert segs[0][2] == pytest.approx(total)                       # akü kolu toplam akımı taşır
    top_rails = [s[2] for k, s in enumerate(segs[1:]) if k % 3 == 0]
    assert top_rails[0] == pytest.approx(total)
    assert top_rails == sorted(top_rails, reverse=True)             # her düğümden sonra akım azalır
    assert top_rails[-1] == pytest.approx(res["branch_currents"][-1])  # son ray = son kolun akımı


def test_circuit_flow_speed_proportional_and_seamless():
    res = sp.parallel_circuit(12, 0, R)
    fig = circuit_flow_figure("paralel", 12, R, res["branch_currents"], n_frames=30)
    assert len(fig.frames) == 30 and fig.layout.updatemenus
    dots = fig.data[-1]
    first, mid = np.array([fig.frames[0].data[0].x, fig.frames[0].data[0].y]), np.array(
        [fig.frames[15].data[0].x, fig.frames[15].data[0].y])
    assert np.abs(first - mid).max() > 0                           # noktalar hareket eder
    assert len(dots.x) == len(fig.frames[0].data[0].x)
    # direnç renkleri ısınmaya göre: en büyük I²R en koyu (YlOrRd'de sondaki) renk
    resistor_traces = [t for t in fig.data if t.line and t.line.width == 4]
    assert len(resistor_traces) == 3 and len({t.line.color for t in resistor_traces}) == 3


def test_circuit_flow_zero_current_is_static():
    fig = circuit_flow_figure("seri", 0.0, R, [0.0], n_frames=10)
    xs = {tuple(np.round(f.data[0].x, 9)) for f in fig.frames}
    assert len(xs) == 1


def test_circuit_flow_rejects_bad_kind():
    with pytest.raises(ValueError):
        circuit_flow_figure("karma", 12, R, [1.0])


# ---------- alan akışı ----------
def test_electric_flow_particles_stay_in_domain_and_leave_positive_charge():
    fig = electric_flow_figure([(4e-6, -1.0, 0.0), (-4e-6, 1.0, 0.0)], extent=2.0, n_frames=30)
    allxy = np.array([[f.data[0].x, f.data[0].y] for f in fig.frames])
    assert np.abs(allxy).max() <= 2.0 + 1e-9
    # ilk karede parçacıklar pozitif yüke (x=-1) yakın, sonra yüke doğru (x>-1) ilerler
    assert np.abs(allxy[0, 0] + 1.0).max() < 0.5
    assert allxy[:, 0].mean() > allxy[0, 0].mean()
    with pytest.raises(ValueError):
        electric_flow_figure([(0.0, 0, 0)])


def test_magnetic_flow_circulates_counterclockwise_for_positive_current():
    fig = magnetic_flow_figure([(0.0, 0.0, 5.0)], extent=0.3, n_frames=20)
    pts = np.array([[f.data[0].x, f.data[0].y] for f in fig.frames])        # (kare, 2, N)
    x0, y0, x1, y1 = pts[0, 0], pts[0, 1], pts[5, 0], pts[5, 1]
    cross = x0 * y1 - y0 * x1                                              # z bileşeni > 0 → saat yönünün tersi
    assert np.all(cross > 0)
    r0, r5 = np.hypot(x0, y0), np.hypot(x1, y1)
    assert np.allclose(r0, r5, rtol=2e-2)                                   # çember: yarıçap korunur


def test_simulate_flow_respawns_at_seed():
    field = lambda x, y: (np.ones_like(x), np.zeros_like(y))  # noqa: E731
    seeds = np.array([[0.0, 0.0]])
    out = simulate_flow(field, seeds, extent=0.5, n_frames=40, steps_per_frame=2, step=0.05)
    assert np.abs(out).max() <= 0.5 + 1e-9 and (out[:, 0, 0] == 0).sum() > 1   # taşınca başa döner


# ---------- fazör / rezonans / transformatör ----------
def test_phasor_geometry_and_lag():
    fig = phasor_wave_figure(10, 2, 30, 50, n_frames=72, periods=2)
    f0 = fig.frames[0]
    assert f0.data[0].x[1] == pytest.approx(1.0) and f0.data[0].y[1] == pytest.approx(0.0, abs=1e-9)   # V: +x
    i_angle = np.degrees(np.arctan2(f0.data[1].y[1], f0.data[1].x[1]))
    assert i_angle == pytest.approx(-30.0, abs=1e-6)                                                   # I: φ kadar geride
    # çeyrek periyotta v(t) = tepe değeri
    assert max(f.data[2].y[0] for f in fig.frames) == pytest.approx(10, rel=0.02)


def test_resonance_sweep_peak_at_f0():
    R_, L, C = 50.0, 0.1, 100e-6
    fig = resonance_sweep_figure(R_, L, C, 10.0, 10.0, 300.0, n_frames=100)
    f0 = rlc_ac.resonance_frequency(L, C)
    marks = [(f.data[0].x[0], f.data[0].y[0]) for f in fig.frames]
    f_peak = max(marks, key=lambda m: m[1])[0]
    assert f_peak == pytest.approx(f0, abs=4.0)
    lengths = [np.hypot(f.data[1].x[1], f.data[1].y[1]) for f in fig.frames]
    assert max(lengths) == pytest.approx(1.0, abs=0.02)


def test_transformer_flux_leads_90_degrees_and_ratio():
    fig = transformer_figure(311.0, 1000, 100, 50.0, n_frames=72, periods=2)
    assert fig.frames[0].data[0].marker.size[0] == pytest.approx(36.0)      # t=0: |Φ| maksimum (v_p = 0)
    assert abs(fig.frames[0].data[1].y[0]) < 1e-9
    peak_vs = np.max(fig.data[5].y)
    assert peak_vs == pytest.approx(31.1, rel=1e-3)                          # v_s = v_p · N_s/N_p


# ---------- karşılaştırmalar ----------
def test_lorentz_compare_all_particles_return_together():
    t_c = cyclotron_period(M_PROTON, E_CHARGE, 0.1)
    paths = [boris_trajectory(E_CHARGE, M_PROTON, [0, 0, 0], [v, 0, 0], [0, 0, 0], [0, 0, 0.1], t_c / 400, 400)[0]
             for v in (1e5, 2e5, 3e5)]
    fig = lorentz_compare_figure(paths, ["a", "b", "c"], ["red", "blue", "green"], unit_scale=100.0)
    last = fig.frames[-1]
    for k, p in enumerate(paths):
        end = np.array([last.data[2 * k + 1].x[0], last.data[2 * k + 1].y[0]])
        assert np.linalg.norm(end - p[0, :2] * 100) < 0.03 * np.ptp(p[:, 0]) * 100  # tam tur → başlangıca dönüş
    with pytest.raises(ValueError):
        lorentz_compare_figure([paths[0], paths[1][:100]], ["a", "b"], ["r", "b"])


def test_emf_speed_compare_lobe_area_invariant_and_peak_scales():
    series = []
    for v in (1.0, 2.0, 3.0):
        t, _, _, e = magnet_pass_signals(1.0, 0.02, 100, v, 0.15, 0.3 / v, 3000)
        series.append((f"{v}", t, e))
    fig, areas = emf_speed_compare_figure(series)
    assert areas[1] == pytest.approx(areas[0], rel=2e-3) and areas[2] == pytest.approx(areas[0], rel=2e-3)
    peaks = [np.max(np.asarray(tr.y)) for tr in fig.data]
    assert peaks[1] / peaks[0] == pytest.approx(2.0, rel=0.02) and peaks[2] / peaks[0] == pytest.approx(3.0, rel=0.02)


def test_electron_compare_speeds_differ():
    fig = electron_flow_compare_figure(0.2, 1.0)
    d = lambda i: np.abs(np.array(fig.frames[10].data[i].x) - np.array(fig.frames[0].data[i].x)).max()  # noqa: E731
    assert d(1) < d(0) and fig.frames[0].traces == (1, 3) or list(fig.frames[0].traces) == [1, 3]


# ---------- erişilebilirlik ----------
def test_colorblind_replaces_palette_colors_everywhere():
    fig = go.Figure(go.Scatter(x=[1, 2], y=[1, 2], line=dict(color=PALETTE["pozitif"])))
    fig.frames = [go.Frame(data=[go.Scatter(x=[1], y=[1], marker=dict(color=PALETTE["negatif"]))])]
    out = apply_colorblind(fig)
    assert out.data[0].line.color == COLORBLIND_MAP["#d62728"]
    assert out.frames[0].data[0].marker.color == COLORBLIND_MAP["#1f77b4"]
    assert fig.data[0].line.color == PALETTE["pozitif"]                       # orijinal değişmez
    assert len(set(COLORBLIND_MAP.values())) == len(COLORBLIND_MAP)           # eşleme birebir


def test_strip_motion_removes_animation_but_keeps_data():
    fig = electron_flow_compare_figure(0.5, 0.5)
    static = strip_motion(fig)
    assert not static.frames and not static.layout.updatemenus and not static.layout.sliders
    assert len(static.data) == len(fig.data) and len(fig.frames) > 0


def test_describe_figure_mentions_title_axes_series_and_animation():
    from viz.plots_2d.vi_plot import vi_figure
    text = describe_figure(vi_figure({"R": 5.0}, 10.0, (5.0, 1.0)))
    assert "Gerilim–akım" in text and "Gerilim V" in text and "R = 5 Ω" in text and "nokta" in text
    anim = describe_figure(phasor_wave_figure(10, 1, 20, 50))
    assert "Animasyon" in anim and "kare" in anim


def test_describe_mpl_figure():
    text = describe_mpl_figure(field_lines_figure([(1e-6, -1.0, 0.0), (-1e-6, 1.0, 0.0)]))
    assert "Elektrik alan çizgileri" in text and "x (m)" in text
