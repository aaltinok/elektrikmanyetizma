"""11. sınıf — Yüklü parçacığın elektrik ve manyetik alanda hareketi (11.2.4.5, 11.2.4.10)"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np  # noqa: E402
import streamlit as st  # noqa: E402

from app.components.page import footer, header, setup_page, standard_tabs  # noqa: E402
from app.components.plot_viewer import show_plotly  # noqa: E402
from app.components.slider_panel import Param, slider_panel  # noqa: E402
from physics.constants import AMU, E_CHARGE, M_ELECTRON, M_PROTON  # noqa: E402
from physics.magnetism_11 import cyclotron, lorentz  # noqa: E402
from viz.animations.motion_extra import cyclotron_figure  # noqa: E402
from viz.animations.lorentz_animation import helix_3d_figure, lorentz_compare_figure, lorentz_figure  # noqa: E402
from viz.plots_2d.spectrometer_plot import spectrometer_figure  # noqa: E402

PAGE_ID, CODES = "lorentz", ["11.2.4.5", "11.2.4.10"]
PARTICLES = {"Proton (+)": (E_CHARGE, M_PROTON), "Elektron (−)": (-E_CHARGE, M_ELECTRON),
             "Alfa (+2e)": (2 * E_CHARGE, 6.6446573e-27)}
ISOTOPES = {"C-12": 12, "C-13": 13, "C-14": 14, "Ne-20": 20, "Ne-22": 22, "Cl-35": 35, "Cl-37": 37}
setup_page("Lorentz kuvveti", "🌌")
header("Elektrik ve manyetik alanda parçacık hareketi", CODES, "🌌")
explore = standard_tabs(PAGE_ID, CODES)


def length_unit(extent: float) -> tuple[float, str]:
    """Gösterim için cm/m seçimi."""
    return (100.0, "cm") if extent < 1 else (1.0, "m")


with explore:
    tab_2d, tab_3d, tab_ms, tab_cmp, tab_cyc = st.tabs(["Yörünge (2B)", "Sarmal yörünge (3B)", "🧪 Kütle spektrometresi",
                                                        "🎬 Karşılaştır: periyot hıza bağlı mı?", "🎬 Siklotron"])
    with tab_2d:
        c1, c2 = st.columns([1, 1.8])
        with c1:
            who = st.radio("Parçacık", list(PARTICLES), horizontal=True, key="lz_who")
            q, m = PARTICLES[who]
            mode = st.radio("Alanlar", ["Yalnız B", "E ve B (hız seçici)"], horizontal=True, key="lz_mode")
            params = [Param("v", "Hız", 0.1, 10.0, 1.0, 0.1, "×10⁶ m/s"),
                      Param("b", "B (sayfaya dik)", 1.0, 100.0, 20.0, 1.0, "mT")]
            if mode.startswith("E"):
                params.append(Param("e", "E (y yönünde)", 0.0, 500.0, 10.0, 1.0, "kV/m"))
            p = slider_panel(params, "lz")
            v, b = p["v"] * 1e6, p["b"] * 1e-3
            e = p.get("e", 0.0) * 1e3
            r = lorentz.cyclotron_radius(m, v, q, b)
            t_c = lorentz.cyclotron_period(m, q, b)
            m1, m2 = st.columns(2)
            m1.metric("Yarıçap r = mv/|q|B", f"{r * 100:.2f} cm" if r < 1 else f"{r:.2f} m")
            m2.metric("Periyot T", f"{t_c * 1e9:.1f} ns")
            if e > 0:
                v_sel = lorentz.velocity_selector_speed(e, b)
                st.metric("Seçilen hız v = E/B", f"{v_sel / 1e6:.2f} ×10⁶ m/s")
                if abs(v - v_sel) / v_sel < 0.03:
                    st.success("Parçacık neredeyse sapmadan geçer (qE ≈ qvB).")
                elif v > v_sel:
                    st.info("v > E/B: manyetik kuvvet baskın, parçacık o yöne sapar.")
                else:
                    st.info("v < E/B: elektrik kuvvet baskın, parçacık o yöne sapar.")
        with c2:
            steps = 600
            n_periods = 2.0 if e == 0 else 3.0
            pos, vel = lorentz.boris_trajectory(q, m, [0, 0, 0], [v, 0, 0], [0, e, 0], [0, 0, b],
                                                n_periods * t_c / steps, steps)
            scale, unit = length_unit(float(np.ptp(pos[:, :2])))
            show_plotly(lorentz_figure(pos, q, unit_scale=scale, unit=unit), key="lz_anim")
            st.caption("Hız büyüklüğü (yalnız B'de) sabit kalır: manyetik kuvvet iş yapmaz. "
                       f"Sayısal çözüm: Boris yöntemi, {steps} adım.")
    with tab_3d:
        c1, c2 = st.columns([1, 1.8])
        with c1:
            who3 = st.radio("Parçacık", list(PARTICLES), horizontal=True, key="lz3_who")
            q3, m3 = PARTICLES[who3]
            p3 = slider_panel([Param("vp", "Alana dik hız v⊥", 0.1, 10.0, 0.3, 0.1, "×10⁶ m/s"),
                               Param("vl", "Alan boyunca hız v∥", 0.0, 10.0, 0.15, 0.05, "×10⁶ m/s"),
                               Param("b", "B (z yönünde)", 1.0, 100.0, 20.0, 1.0, "mT")], "lz3")
            v_perp, v_par, b3 = p3["vp"] * 1e6, p3["vl"] * 1e6, p3["b"] * 1e-3
            r3 = lorentz.cyclotron_radius(m3, v_perp, q3, b3)
            pitch = lorentz.helix_pitch(m3, q3, b3, v_par)
            st.metric("Yarıçap r (v⊥'den)", f"{r3 * 100:.2f} cm")
            st.metric("Adım p = v∥·T", f"{pitch * 100:.2f} cm")
            st.caption("v∥ alan kuvvetini etkilemez; yalnız v⊥ çember çizdirir. İkisinin birleşimi sarmal verir "
                       "(Dünya'nın alan çizgilerine sarılan parçacıklar gibi).")
        with c2:
            t3 = lorentz.cyclotron_period(m3, q3, b3)
            pos3, _ = lorentz.boris_trajectory(q3, m3, [0, 0, 0], [v_perp, 0, v_par], [0, 0, 0],
                                                            [0, 0, b3], 2 * t3 / 600, 600)
            show_plotly(helix_3d_figure(pos3, q3), key="lz3_fig")
    with tab_ms:
        st.caption("Aynı gerilimle hızlandırılan iyonlar B alanında kütleleriyle orantılı (√m) yarıçaplı yarım "
                   "çemberler çizer; dedektördeki çarpma noktaları farklıdır. Böylece izotoplar ayrılır.")
        c1, c2 = st.columns([1, 1.8])
        with c1:
            chosen = st.multiselect("İyonlar (+e yüklü)", list(ISOTOPES), default=["C-12", "C-14"], key="ms_ions")
            p = slider_panel([Param("V", "Hızlandırma gerilimi", 0.5, 10.0, 2.0, 0.5, "kV"),
                              Param("B", "B", 0.1, 2.0, 0.5, 0.05, "T")], "ms")
            radii = {name: lorentz.mass_spectrometer_radius(ISOTOPES[name] * AMU, E_CHARGE, p["V"] * 1e3, p["B"])
                     for name in chosen}
            for name, r in radii.items():
                st.write(f"**{name}:** r = {r * 100:.2f} cm → dedektörde {2 * r * 100:.2f} cm")
            if len(radii) >= 2:
                rs = sorted(radii.values())
                st.metric("En yakın iki iyon arası mesafe", f"{2 * (rs[1] - rs[0]) * 100:.2f} cm")
        with c2:
            if radii:
                show_plotly(spectrometer_figure(radii), key="ms_fig")
            else:
                st.info("Soldan en az bir iyon seç.")
    with tab_cmp:
        st.caption("Aynı parçacık, aynı B, farklı hızlar: yarıçaplar farklıdır ama hepsi AYNI anda bir tur tamamlar. "
                   "Çünkü T = 2πm/(|q|B) hızdan bağımsızdır.")
        c1, c2 = st.columns([1, 2])
        with c1:
            whoc = st.radio("Parçacık", list(PARTICLES), horizontal=True, key="lzc_who")
            qc, mc = PARTICLES[whoc]
            pc = slider_panel([Param("v1", "Hız 1", 0.1, 10.0, 1.0, 0.1, "×10⁶ m/s"),
                               Param("v2", "Hız 2", 0.1, 10.0, 2.0, 0.1, "×10⁶ m/s"),
                               Param("v3", "Hız 3", 0.1, 10.0, 3.0, 0.1, "×10⁶ m/s"),
                               Param("b", "B", 1.0, 100.0, 20.0, 1.0, "mT")], "lzc")
            bc = pc["b"] * 1e-3
            period = lorentz.cyclotron_period(mc, qc, bc)
            st.metric("Ortak periyot T", f"{period * 1e9:.1f} ns")
            for k in (1, 2, 3):
                rk = lorentz.cyclotron_radius(mc, pc[f"v{k}"] * 1e6, qc, bc)
                st.write(f"**Hız {k}:** r = {rk * 100:.2f} cm")
        with c2:
            steps = 400
            paths = [lorentz.boris_trajectory(qc, mc, [0, 0, 0], [pc[f"v{k}"] * 1e6, 0, 0], [0, 0, 0], [0, 0, bc],
                                              period / steps, steps)[0] for k in (1, 2, 3)]
            show_plotly(lorentz_compare_figure(paths, [f"v = {pc[f'v{k}']:g}×10⁶ m/s" for k in (1, 2, 3)],
                                               ["#d62728", "#1f77b4", "#2ca02c"]), key="lzc_fig")

    with tab_cyc:
        st.caption("İki D biçimli dee arasındaki aralıkta alan her yarım dönüşte yön değiştirir ve parçacık her geçişte q·V enerji kazanır. "
                   "Yarıçap √k ile büyür ama her yarım dönüş AYNI sürede tamamlanır.")
        c1, c2 = st.columns([1, 2.4])
        with c1:
            ion = st.radio("Parçacık", ["Proton (+)", "Alfa (+2e)"], horizontal=True, key="cyc_ion")
            qc, mc = PARTICLES[ion]
            pc = slider_panel([Param("b", "B", 0.5, 2.0, 1.0, 0.1, "T"), Param("v", "Aralık gerilimi", 1.0, 10.0, 2.0, 0.5, "kV"),
                               Param("n", "Yarım dönüş sayısı", 6, 20, 10, 1, "")], "cyc")
            st.metric("Siklotron frekansı", f"{cyclotron.cyclotron_frequency(qc, mc, pc['b']) / 1e6:.2f} MHz")
            st.metric("Son yarıçap", f"{cyclotron.radius_after(int(pc['n']), qc, mc, pc['b'], pc['v'] * 1e3) * 1e3:.1f} mm")
            st.metric("Kazanılan enerji", f"{cyclotron.kinetic_energy_after(int(pc['n']), qc, pc['v'] * 1e3) / E_CHARGE / 1e3:.1f} keV")
        with c2:
            show_plotly(cyclotron_figure(qc, mc, pc["b"], pc["v"] * 1e3, int(pc["n"])), key="cyc_fig")
footer()
