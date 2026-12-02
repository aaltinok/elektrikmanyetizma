"""11. sınıf — Düzgün alan, yüklü parçacık ve sığaç (11.2.3.1 – 11.2.3.6)"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np  # noqa: E402
import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402

from app.components.page import footer, header, setup_page, standard_tabs  # noqa: E402
from app.components.plot_viewer import show_plotly  # noqa: E402
from app.components.slider_panel import Param, slider_panel  # noqa: E402
from physics.constants import E_CHARGE, M_ELECTRON, M_PROTON  # noqa: E402
from physics.fields import capacitance, capacitor, charged_particles, uniform_field  # noqa: E402
from viz.animations.field_animation import particle_in_plates_figure  # noqa: E402
from viz.animations.fields_extra import crt_figure, dielectric_figure  # noqa: E402
from viz.style import PALETTE, apply_layout  # noqa: E402

PAGE_ID, CODES = "duzgun_alan_siga", [f"11.2.3.{k}" for k in range(1, 7)]
PARTICLES = {"Proton (+)": (E_CHARGE, M_PROTON), "Elektron (−)": (-E_CHARGE, M_ELECTRON)}
setup_page("Düzgün alan ve sığa", "🔋")
header("Düzgün alan, yüklü parçacık ve sığaç", CODES, "🔋")
explore = standard_tabs(PAGE_ID, CODES)

with explore:
    tab_p, tab_c, tab_rc, tab_anim = st.tabs(["Levhalar arası parçacık", "Sığaç", "RC: yükleme ve boşalma", "🎬 Ek animasyonlar"])
    with tab_p:
        c1, c2 = st.columns([1, 1.7])
        with c1:
            who = st.radio("Parçacık", list(PARTICLES), horizontal=True, key="pp_who")
            q, m = PARTICLES[who]
            p = slider_panel([Param("v", "Levha gerilimi", 10.0, 1000.0, 200.0, 10.0, "V"),
                              Param("d", "Levha aralığı", 1.0, 10.0, 4.0, 0.5, "cm"),
                              Param("v0", "Giriş hızı", 1.0, 50.0, 10.0, 1.0, "×10⁶ m/s"),
                              Param("L", "Levha boyu", 2.0, 15.0, 6.0, 0.5, "cm")], "pp")
            d, length, v0 = p["d"] / 100, p["L"] / 100, p["v0"] * 1e6
            e = uniform_field.field_strength(p["v"], d)
            a = abs(charged_particles.acceleration(q, e, m))
            y = abs(charged_particles.exit_deflection(q, m, e, v0, length))
            st.metric("Alan E = V/d", f"{e:.0f} V/m")
            st.metric("İvme a = |q|E/m", f"{a:.3g} m/s²")
            st.metric("Çıkıştaki sapma", f"{y * 1e3:.2f} mm")
            if y >= d / 2:
                st.warning("Parçacık levhaya çarpıyor. Hızı artır veya gerilimi azalt.")
        with c2:
            show_plotly(particle_in_plates_figure(q, m, e, v0, length, d), key="pp_anim")
    with tab_c:
        c1, c2 = st.columns([1, 1.3])
        with c1:
            p = slider_panel([Param("A", "Levha alanı", 1.0, 400.0, 100.0, 1.0, "cm²"),
                              Param("d", "Levha aralığı", 0.1, 5.0, 1.0, 0.1, "mm"),
                              Param("er", "Yalıtkan ε_r", 1.0, 10.0, 1.0, 0.5, ""),
                              Param("v", "Gerilim", 1.0, 100.0, 12.0, 1.0, "V")], "cp")
            c = capacitance.capacitance(p["A"] * 1e-4, p["d"] * 1e-3, p["er"])
            q_c = capacitance.charge(c, p["v"])
            m1, m2, m3 = st.columns(3)
            m1.metric("Sığa C", f"{c * 1e12:.1f} pF")
            m2.metric("Yük Q = CV", f"{q_c * 1e9:.2f} nC")
            m3.metric("Enerji ½CV²", f"{capacitance.stored_energy(c, p['v']) * 1e9:.2f} nJ")
            st.caption("Gerilimi değiştir: Q değişir ama C değişmez — sığa geometriye bağlıdır.")
        with c2:
            d_vals = np.linspace(0.1, 5.0, 100)
            c_vals = np.array([capacitance.capacitance(p["A"] * 1e-4, dd * 1e-3, p["er"]) for dd in d_vals]) * 1e12
            fig = go.Figure(go.Scatter(x=d_vals, y=c_vals, mode="lines", line=dict(color=PALETTE["manyetik"], width=3)))
            fig.add_scatter(x=[p["d"]], y=[c * 1e12], mode="markers", marker=dict(size=12, color=PALETTE["pozitif"]),
                            showlegend=False)
            show_plotly(apply_layout(fig, "C – d grafiği (ters orantı)", "d (mm)", "C (pF)", height=340), key="cp_plot")
        st.markdown("**Bağlama:** iki sığaç için")
        c_a, c_b = st.columns(2)
        ca = c_a.number_input("C₁ (µF)", 0.1, 1000.0, 10.0, 0.5, key="cp_c1")
        cb = c_b.number_input("C₂ (µF)", 0.1, 1000.0, 20.0, 0.5, key="cp_c2")
        s1, s2 = st.columns(2)
        s1.metric("Seri eşdeğer", f"{capacitance.series_capacitance([ca, cb]):.2f} µF")
        s2.metric("Paralel eşdeğer", f"{capacitance.parallel_capacitance([ca, cb]):.2f} µF")
    with tab_rc:
        c1, c2 = st.columns([1, 1.6])
        with c1:
            p = slider_panel([Param("v", "Kaynak gerilimi", 1.0, 24.0, 12.0, 1.0, "V"),
                              Param("r", "Direnç", 1.0, 100.0, 10.0, 1.0, "kΩ"),
                              Param("c", "Sığa", 1.0, 1000.0, 100.0, 1.0, "µF")], "rc")
            tau = capacitor.time_constant(p["r"] * 1e3, p["c"] * 1e-6)
            st.metric("Zaman sabiti τ = RC", f"{tau:.2f} s")
            st.caption("Yaklaşık 5τ sonunda sığaç tamamen dolmuş sayılır.")
        with c2:
            t = np.linspace(0, 5 * tau, 300)
            fig = go.Figure()
            fig.add_scatter(x=t, y=capacitor.charging_voltage(p["v"], p["r"] * 1e3, p["c"] * 1e-6, t),
                            name="Yükleme V_C", line=dict(color=PALETTE["elektrik"], width=3))
            fig.add_scatter(x=t, y=capacitor.discharging_voltage(p["v"], p["r"] * 1e3, p["c"] * 1e-6, t),
                            name="Boşalma V_C", line=dict(color=PALETTE["negatif"], width=3, dash="dash"))
            fig.add_vline(x=tau, line=dict(color=PALETTE["notr"], dash="dot"), annotation_text="τ")
            show_plotly(apply_layout(fig, "Sığaç gerilimi", "t (s)", "V_C (V)", height=360), key="rc_plot")
    with tab_anim:
        which = st.radio("Animasyon", ["Osiloskop / katot ışınlı tüp", "Dielektrik levha kayması"], horizontal=True, key="d_anim")
        if which.startswith("Osiloskop"):
            st.caption("Elektron demeti düşey ve yatay levhalarda saptırılır; sapma levha gerilimiyle doğru orantılıdır. "
                       "XY kipinde iki sinyal Lissajous şekli çizer; zaman tabanında testere dişi noktayı soldan sağa süpürür.")
            c1, c2 = st.columns([1, 2.4])
            with c1:
                crt_mode = st.radio("Kip", ["XY (Lissajous)", "Zaman tabanı"], horizontal=True, key="crt_mode")
                pc = slider_panel([Param("nx", "Yatay frekans oranı n_x", 1, 5, 3, 1, ""), Param("ny", "Düşey frekans oranı n_y", 1, 5, 2, 1, ""),
                                   Param("ph", "Faz farkı", 0, 180, 90, 15, "°"), Param("vx", "V_x tepe", 10.0, 80.0, 40.0, 5.0, "V"),
                                   Param("vy", "V_y tepe", 10.0, 80.0, 40.0, 5.0, "V"), Param("va", "Hızlandırma gerilimi", 1000.0, 3000.0, 1500.0, 100.0, "V")], "crt")
                from physics.fields import crt as crt_phys
                st.metric("Duyarlılık", f"{crt_phys.sensitivity(0.03, 0.008, 0.18, pc['va']) * 1e3:.2f} mm/V")
                st.metric("Elektron hızı", f"{crt_phys.beam_speed(pc['va']) / 1e6:.1f} ×10⁶ m/s")
            with c2:
                mode_key = "xy" if crt_mode.startswith("XY") else "zaman"
                show_plotly(crt_figure(mode_key, int(pc["nx"]), int(pc["ny"]), pc["ph"], pc["vx"], pc["vy"], pc["va"]), key="crt_fig")
        else:
            st.caption("Dielektrik girerken sığa artar. Pil bağlıysa V sabit kalır (Q ve U artar); pil çıkarılmışsa Q sabit kalır (V ve U azalır).")
            c1, c2 = st.columns([1, 2.4])
            with c1:
                pd_ = slider_panel([Param("er", "Dielektrik ε_r", 1.5, 10.0, 4.0, 0.5, ""), Param("v0", "Başlangıç gerilimi", 5.0, 50.0, 10.0, 5.0, "V")], "dil")
                battery = st.radio("Pil", ["Bağlı", "Çıkarılmış"], horizontal=True, key="dil_bat") == "Bağlı"
                s_end = capacitance.slab_states(0.01, 1e-3, pd_["er"], 1.0, pd_["v0"], battery)
                s_beg = capacitance.slab_states(0.01, 1e-3, pd_["er"], 0.0, pd_["v0"], battery)
                st.metric("Son/başlangıç gerilimi", f"{s_end['V'] / s_beg['V']:.2f}")
                st.metric("Son/başlangıç enerjisi", f"{s_end['U'] / s_beg['U']:.2f}")
            with c2:
                show_plotly(dielectric_figure(0.01, 1e-3, pd_["er"], pd_["v0"], battery), key="dil_fig")
footer()
