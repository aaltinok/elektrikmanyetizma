"""Görselleştirme katmanı duman testleri."""
import numpy as np
import plotly.graph_objects as go
import pytest
from matplotlib.figure import Figure

from physics.constants import E_CHARGE, M_ELECTRON, M_PROTON
from physics.induction.faraday import magnet_pass_signals
from physics.magnetism_11.lorentz import boris_trajectory
from viz.animations.electron_flow import electron_flow_figure
from viz.animations.field_animation import particle_in_plates_figure
from viz.animations.induction_animation import magnet_through_loop_figure
from viz.animations.lorentz_animation import lorentz_figure
from viz.plots_2d import ac_wave_plot as acw
from viz.plots_2d.circuit_plot import circuit_figure
from viz.plots_2d.emf_plot import emf_time_figure
from viz.plots_2d.equipotential import equipotential_figure, potential_profile_figure
from viz.plots_2d.field_lines import field_lines_figure
from viz.plots_2d.flux_plot import flux_angle_figure, flux_emf_figure
from viz.plots_2d.magnetic_field_plot import bar_magnet_figure, compass_deflection_figure, wires_figure
from viz.plots_2d.vi_plot import vi_figure

DIPOLE = [(1e-6, -1.0, 0.0), (-1e-6, 1.0, 0.0)]


def test_plotly_figures():
    t, z, phi, emf = magnet_pass_signals(1.0, 0.02, 100, 1.0, 0.1, 0.2)
    tt = np.linspace(0, 0.04, 100)
    figs = [vi_figure({"R": 5.0}, 10.0, (5.0, 1.0)), circuit_figure("seri", 12, [1, 2], [1.0]),
            circuit_figure("paralel", 12, [1, 2, 3], [3, 2, 1]), potential_profile_figure(DIPOLE),
            emf_time_figure(t, emf), flux_emf_figure(t, z, phi, emf, 0.1),
            flux_angle_figure(np.linspace(0, 360, 10), np.cos(np.linspace(0, 6, 10)), 30),
            acw.waves_figure(tt, {"a": (np.sin(tt), "red")}), acw.dual_waves_figure(tt, np.sin(tt), np.cos(tt)),
            acw.phasor_figure(10, 1, 30), acw.impedance_figure(tt, tt, 0.02), acw.ac_dc_figure(tt, tt, tt, 1.0)]
    assert all(isinstance(f, go.Figure) and len(f.data) > 0 for f in figs)


def test_matplotlib_figures():
    figs = [field_lines_figure(DIPOLE, test_point=(0, 1), test_force=(1, 1)), equipotential_figure(DIPOLE),
            bar_magnet_figure(30), wires_figure([(-0.1, 0, 5), (0.1, 0, -5)]), compass_deflection_figure(20)]
    assert all(isinstance(f, Figure) for f in figs)


def test_field_lines_with_zero_charges_does_not_crash():
    assert isinstance(field_lines_figure([(0.0, -1, 0), (0.0, 1, 0)]), Figure)
    assert isinstance(equipotential_figure([(0.0, 0, 0)]), Figure)


def test_circuit_figure_rejects_bad_kind():
    with pytest.raises(ValueError):
        circuit_figure("karma", 12, [1])


def test_animations_have_frames():
    t, z, phi, emf = magnet_pass_signals(1.0, 0.02, 100, 1.0, 0.1, 0.2)
    pos, _ = boris_trajectory(E_CHARGE, M_PROTON, [0, 0, 0], [1e5, 0, 0], [0, 0, 0], [0, 0, 0.1], 1e-9, 300)
    figs = [electron_flow_figure(0.5), particle_in_plates_figure(E_CHARGE, M_ELECTRON, 1e3, 1e6, 0.05, 0.02),
            magnet_through_loop_figure(t, z, phi, emf, 0.02), lorentz_figure(pos, 1)]
    for f in figs:
        assert len(f.frames) > 10
        assert f.layout.updatemenus  # oynat/durdur düğmeleri


def test_electron_flow_static_when_no_current():
    fig = electron_flow_figure(0.0)
    xs = {tuple(np.round(fr.data[0].x, 6)) for fr in fig.frames}
    assert len(xs) == 1


def test_new_visualizations():
    from viz.animations.lorentz_animation import helix_3d_figure
    from viz.animations.rotating_loop import rotating_loop_figure
    from viz.plots_2d.equipotential import potential_surface_figure
    from viz.plots_2d.extras_plot import coupling_figure, eddy_brake_figure, line_loss_figure
    from viz.plots_2d.spectrometer_plot import spectrometer_figure

    t = np.linspace(0.0, 1.0, 40)
    pos, _ = boris_trajectory(E_CHARGE, M_PROTON, [0, 0, 0], [1e5, 0, 3e4], [0, 0, 0], [0, 0, 0.1], 1e-9, 300)
    surface = potential_surface_figure(DIPOLE)
    assert surface.data[0].type == "surface" and np.isfinite(np.asarray(surface.data[0].z)).all()
    assert helix_3d_figure(pos, 1).data[0].type == "scatter3d"
    rot = rotating_loop_figure(100, 0.2, 0.01, 5.0)
    assert len(rot.frames) > 30 and rot.layout.updatemenus
    assert len(spectrometer_figure({"C-12": 0.045, "C-14": 0.048}).data) >= 5
    for fig in (eddy_brake_figure(t, t, t, t, t), coupling_figure(t, t, t, 0.3),
                line_loss_figure(["a", "b"], [160.0, 1.6], [8.0, 0.08])):
        assert isinstance(fig, go.Figure) and len(fig.data) > 0


def test_rotating_loop_markers_follow_flux_and_emf():
    from viz.animations.rotating_loop import rotating_loop_figure
    fig = rotating_loop_figure(50, 0.5, 0.01, 2.0, n_frames=40, periods=1.0)
    first, quarter = fig.frames[0], fig.frames[10]  # periyodun başı ve çeyreği
    assert first.data[2].y[0] == pytest.approx(0.5 * 0.01 * 1e3)           # Φ maksimum (mWb)
    assert abs(first.data[3].y[0]) < 1e-9                                  # ε ≈ 0
    assert abs(quarter.data[2].y[0]) < 0.05 * 0.5 * 0.01 * 1e3             # Φ ≈ 0
    assert quarter.data[3].y[0] == pytest.approx(50 * 0.5 * 0.01 * 2 * np.pi * 2.0, rel=0.03)  # ε ≈ maksimum
