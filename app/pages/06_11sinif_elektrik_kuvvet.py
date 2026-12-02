"""11. sınıf — Elektriksel kuvvet ve elektrik alan (11.2.1.1, 11.2.1.2)"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np  # noqa: E402
import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402

from app.components.page import footer, header, setup_page, standard_tabs  # noqa: E402
from app.components.js_labs import show_charge_lab  # noqa: E402
from app.components.plot_viewer import show_mpl, show_plotly  # noqa: E402
from app.components.slider_panel import Param, slider_panel  # noqa: E402
from physics.fields import electric_field, electric_force  # noqa: E402
from viz.animations.field_flow import electric_flow_figure  # noqa: E402
from viz.plots_2d.field_lines import field_lines_figure  # noqa: E402
from viz.style import PALETTE, apply_layout  # noqa: E402

PAGE_ID, CODES = "elektrik_kuvvet", ["11.2.1.1", "11.2.1.2"]
UC = 1e-6
setup_page("Elektriksel kuvvet ve alan", "⚛️")
header("Elektriksel kuvvet ve elektrik alan", CODES, "⚛️")
explore = standard_tabs(PAGE_ID, CODES)

with explore:
    tab_c, tab_f, tab_flow, tab_lab = st.tabs(["Coulomb kuvveti", "Alan çizgileri ve deneme yükü", "🎬 Alan akışı (animasyon)",
                                              "🖱️ Sürükle-bırak yük laboratuvarı"])
    with tab_c:
        c1, c2 = st.columns([1, 1.5])
        with c1:
            p = slider_panel([Param("q1", "q₁", -10.0, 10.0, 3.0, 0.5, "µC"),
                              Param("q2", "q₂", -10.0, 10.0, -2.0, 0.5, "µC"),
                              Param("r", "Uzaklık r", 0.1, 3.0, 1.0, 0.05, "m")], "cb")
            if p["q1"] == 0 or p["q2"] == 0:
                st.info("Yüklerden biri sıfır olduğunda kuvvet yoktur.")
                force = 0.0
            else:
                force = electric_force.coulomb_force(p["q1"] * UC, p["q2"] * UC, p["r"])
            st.metric("Kuvvet büyüklüğü |F|", f"{abs(force) * 1e3:.2f} mN")
            if force:
                st.write(f"Kuvvetin türü: **{electric_force.force_nature(p['q1'], p['q2'])}**")
        with c2:
            r = np.linspace(0.1, 3.0, 200)
            f = np.abs(electric_force.coulomb_force(p["q1"] * UC, p["q2"] * UC, r)) * 1e3
            fig = go.Figure(go.Scatter(x=r, y=f, mode="lines", line=dict(color=PALETTE["elektrik"], width=3)))
            fig.add_scatter(x=[p["r"]], y=[abs(force) * 1e3], mode="markers",
                            marker=dict(size=13, color=PALETTE["pozitif"]), showlegend=False)
            show_plotly(apply_layout(fig, "F – r grafiği (ters kare yasası)", "r (m)", "|F| (mN)", height=340), key="cb_plot")
    with tab_f:
        c1, c2 = st.columns([1, 1.5])
        with c1:
            p = slider_panel([Param("q1", "q₁ (x = −1 m)", -10.0, 10.0, 5.0, 0.5, "µC"),
                              Param("q2", "q₂ (x = +1 m)", -10.0, 10.0, -5.0, 0.5, "µC"),
                              Param("tx", "Deneme yükü x", -1.8, 1.8, 0.0, 0.1, "m"),
                              Param("ty", "Deneme yükü y", -1.8, 1.8, 1.0, 0.1, "m"),
                              Param("qt", "Deneme yükü", -2.0, 2.0, 1.0, 0.5, "µC")], "ef")
            charges = [(p["q1"] * UC, -1.0, 0.0), (p["q2"] * UC, 1.0, 0.0)]
            near = min(np.hypot(p["tx"] + 1, p["ty"]), np.hypot(p["tx"] - 1, p["ty"]))
            if near < 0.15:
                st.warning("Deneme yükünü yüklerden biraz uzağa al.")
                ex = ey = fx = fy = 0.0
            else:
                ex, ey = (float(v[0]) for v in electric_field.field_vector(
                    np.array([p["tx"]]), np.array([p["ty"]]), charges))
                fx, fy = electric_field.force_on_test_charge(p["qt"] * UC, (ex, ey))
            st.metric("|E| (deneme yükünün yerinde)", f"{np.hypot(ex, ey):.3g} N/C")
            st.metric("|F| = |q|E", f"{np.hypot(fx, fy) * 1e3:.3g} mN")
        with c2:
            show_mpl(field_lines_figure(charges, 2.0, (p["tx"], p["ty"]), (fx, fy)))
    with tab_flow:
        c1, c2 = st.columns([1, 2])
        with c1:
            pf = slider_panel([Param("q1", "q₁ (x = −1 m)", -10.0, 10.0, 4.0, 0.5, "µC"),
                               Param("q2", "q₂ (x = +1 m)", -10.0, 10.0, -4.0, 0.5, "µC")], "efl")
            st.caption("Parçacıklar pozitif yükten çıkıp negatif yüke akar; yönleri alan yönünü, yoğunlukları şiddeti gösterir.")
        with c2:
            if pf["q1"] == 0 and pf["q2"] == 0:
                st.info("En az bir yük sıfırdan farklı olmalı.")
            else:
                show_plotly(electric_flow_figure([(pf["q1"] * UC, -1.0, 0.0), (pf["q2"] * UC, 1.0, 0.0)]), key="efl_fig")
    with tab_lab:
        st.caption("Tarayıcıda çalışan canlı laboratuvar: yükleri sürükle, işaretlerini değiştir, V ve E'yi anında gör.")
        show_charge_lab([(3.0, -0.9, 0.0), (-3.0, 0.9, 0.0)])
footer()
