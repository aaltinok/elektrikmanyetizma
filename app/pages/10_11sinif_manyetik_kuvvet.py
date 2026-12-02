"""11. sınıf — Manyetik kuvvet ve akım halkasına etkiyen tork (11.2.4.3, 11.2.4.4)"""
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
from physics.constants import E_CHARGE  # noqa: E402
from physics.magnetism_11 import magnetic_force as mf  # noqa: E402
from physics.magnetism_11 import torque  # noqa: E402
from physics.magnetism_11 import hall, motor  # noqa: E402
from viz.animations.motion_extra import hall_figure, motor_figure  # noqa: E402
from viz.style import PALETTE, apply_layout  # noqa: E402

PAGE_ID, CODES = "manyetik_kuvvet", ["11.2.4.3", "11.2.4.4"]
setup_page("Manyetik kuvvet ve tork", "🧲")
header("Manyetik kuvvet ve tork", CODES, "🧲")
explore = standard_tabs(PAGE_ID, CODES)

with explore:
    tab_f, tab_p, tab_t, tab_anim = st.tabs(["Tel ve yük üzerindeki kuvvet", "Paralel teller", "Akım halkasında tork", "🎬 Ek animasyonlar"])
    with tab_f:
        c1, c2 = st.columns([1, 1.4])
        with c1:
            p = slider_panel([Param("b", "Manyetik alan B", 0.05, 2.0, 0.5, 0.05, "T"),
                              Param("i", "Akım I", 0.5, 20.0, 2.0, 0.5, "A"),
                              Param("L", "Tel boyu ℓ", 0.05, 1.0, 0.4, 0.05, "m"),
                              Param("th", "Tel–B açısı θ", 0, 180, 90, 5, "°")], "mf")
            f_w = mf.force_on_wire(p["b"], p["i"], p["L"], p["th"])
            st.metric("Tele etkiyen kuvvet  F = BIℓ sinθ", f"{f_w:.3f} N")
            v = st.slider("Yüklü parçacık hızı (×10⁶ m/s)", 0.1, 10.0, 1.0, 0.1, key="mf_v")
            f_q = mf.force_on_charge(E_CHARGE, v * 1e6, p["b"], p["th"])
            st.metric("Proton için  F = qvB sinθ", f"{f_q:.3e} N")
        with c2:
            th = np.linspace(0, 180, 181)
            fig = go.Figure(go.Scatter(x=th, y=[mf.force_on_wire(p["b"], p["i"], p["L"], a) for a in th], mode="lines",
                                       line=dict(color=PALETTE["manyetik"], width=3)))
            fig.add_scatter(x=[p["th"]], y=[f_w], mode="markers", marker=dict(size=12, color=PALETTE["pozitif"]),
                            showlegend=False)
            fig.update_xaxes(tickvals=[0, 45, 90, 135, 180])
            show_plotly(apply_layout(fig, "F – θ (sinüs bağımlılığı)", "θ (°)", "F (N)", height=340), key="mf_plot")
    with tab_p:
        c1, c2 = st.columns([1, 1.4])
        with c1:
            p = slider_panel([Param("i1", "I₁ (+: yukarı)", -20.0, 20.0, 10.0, 1.0, "A"),
                              Param("i2", "I₂ (+: yukarı)", -20.0, 20.0, 10.0, 1.0, "A"),
                              Param("d", "Tel aralığı d", 1.0, 30.0, 10.0, 1.0, "cm")], "pw")
            f_l = mf.force_between_parallel_wires(p["i1"], p["i2"], p["d"] / 100)
            st.metric("Birim uzunluk başına kuvvet F/ℓ", f"{f_l * 1e3:.3f} mN/m")
            if p["i1"] * p["i2"]:
                st.info(f"Teller **{mf.wires_interaction(p['i1'], p['i2'])}**.")
        with c2:
            d = np.linspace(1, 30, 200)
            fig = go.Figure(go.Scatter(x=d, y=[mf.force_between_parallel_wires(p["i1"], p["i2"], x / 100) * 1e3
                                               for x in d], mode="lines", line=dict(color=PALETTE["manyetik"], width=3)))
            show_plotly(apply_layout(fig, "F/ℓ – d (ters orantı)", "d (cm)", "F/ℓ (mN/m)", height=340), key="pw_plot")
    with tab_t:
        c1, c2 = st.columns([1, 1.4])
        with c1:
            p = slider_panel([Param("N", "Sarım sayısı", 1, 200, 50, 1, ""),
                              Param("b", "B", 0.05, 1.0, 0.3, 0.05, "T"),
                              Param("i", "Akım", 0.1, 5.0, 1.0, 0.1, "A"),
                              Param("A", "Halka alanı", 1.0, 100.0, 20.0, 1.0, "cm²"),
                              Param("th", "Normal–B açısı θ", 0, 360, 90, 5, "°")], "tq")
            area = p["A"] * 1e-4
            tau = torque.loop_torque(p["N"], p["b"], p["i"], area, p["th"])
            st.metric("Tork  τ = NBIA sinθ", f"{tau * 1e3:.2f} mN·m")
            st.metric("Manyetik moment μ = NIA", f"{torque.magnetic_moment(p['N'], p['i'], area):.4f} A·m²")
        with c2:
            ang, tq = torque.torque_curve(p["N"], p["b"], p["i"], area)
            fig = go.Figure(go.Scatter(x=ang, y=tq * 1e3, mode="lines", line=dict(color=PALETTE["manyetik"], width=3)))
            fig.add_scatter(x=[p["th"]], y=[tau * 1e3], mode="markers", marker=dict(size=12, color=PALETTE["pozitif"]),
                            showlegend=False)
            fig.add_hline(y=0, line=dict(color=PALETTE["notr"], width=1))
            fig.update_xaxes(tickvals=[0, 90, 180, 270, 360])
            show_plotly(apply_layout(fig, "Tork – açı: motorun ilkesi", "θ (°)", "τ (mN·m)", height=340), key="tq_plot")
    with tab_anim:
        which = st.radio("Animasyon", ["DC motor ve komütatör", "Hall etkisi"], horizontal=True, key="mk_anim")
        if which.startswith("DC"):
            st.caption("Halka düzlemi B'ye dik geçerken komütatör akım yönünü çevirir; tork hep aynı yönde kalır ve motor hızlanır.")
            c1, c2 = st.columns([1, 2.4])
            with c1:
                pm = slider_panel([Param("N", "Sarım sayısı", 10, 200, 50, 10, ""), Param("b", "B", 0.1, 1.0, 0.3, 0.05, "T"),
                                   Param("i", "Akım", 0.5, 5.0, 2.0, 0.5, "A"), Param("A", "Halka alanı", 20.0, 200.0, 100.0, 10.0, "cm²"),
                                   Param("J", "Eylemsizlik momenti", 0.05, 0.5, 0.2, 0.05, "kg·m²"), Param("fr", "Sürtünme katsayısı", 0.005, 0.05, 0.02, 0.005, "N·m·s")], "mot")
                avg = motor.average_commutated_torque(int(pm["N"]), pm["b"], pm["i"], pm["A"] * 1e-4)
                st.metric("Ortalama tork (2/π)·NBIA", f"{avg * 1e3:.1f} mN·m")
                st.metric("Kararlı hız ≈ <τ>/b (ağır rotor)", f"{avg / pm['fr']:.1f} rad/s")
            with c2:
                show_plotly(motor_figure(int(pm["N"]), pm["b"], pm["i"], pm["A"] * 1e-4, pm["J"], pm["fr"], t_end=max(3.0, 5 * pm["J"] / pm["fr"] / 2)), key="mot_fig")
        else:
            st.caption("Akım şeridinden geçerken taşıyıcılar B'nin Lorentz kuvvetiyle bir kenara saptırılır; birikim, Hall alanı kuvveti dengeleyene kadar sürer.")
            c1, c2 = st.columns([1, 2.4])
            with c1:
                carrier = st.radio("Taşıyıcı", ["n tipi (elektron)", "p tipi (boşluk)"], horizontal=True, key="hall_car")
                electrons = carrier.startswith("n")
                ph = slider_panel([Param("i", "Akım", 1.0, 50.0, 10.0, 1.0, "mA"), Param("b", "B", 20.0, 500.0, 100.0, 10.0, "mT"),
                                   Param("n", "Taşıyıcı yoğunluğu", 1.0, 100.0, 10.0, 1.0, "×10²¹ m⁻³"), Param("t", "Kalınlık", 0.1, 2.0, 0.5, 0.1, "mm")], "hall")
                q_sign = -E_CHARGE if electrons else E_CHARGE
                vh = hall.hall_voltage(ph["i"] * 1e-3, ph["b"] * 1e-3, ph["n"] * 1e21, q_sign, ph["t"] * 1e-3)
                st.metric("Hall gerilimi V_H", f"{vh * 1e3:+.2f} mV")
                st.info(f"İşaretten taşıyıcı türü: **{hall.carrier_type(vh)}**")
            with c2:
                show_plotly(hall_figure(ph["i"] * 1e-3, ph["b"] * 1e-3, ph["n"] * 1e21, ph["t"] * 1e-3, 5e-3, electrons), key="hall_fig")
footer()
