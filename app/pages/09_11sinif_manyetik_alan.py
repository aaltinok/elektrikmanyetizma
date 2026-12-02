"""11. sınıf — Tel, halka ve bobinin manyetik alanı (11.2.4.1, 11.2.4.2)"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np  # noqa: E402
import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402

from app.components.page import footer, header, setup_page, standard_tabs  # noqa: E402
from app.components.plot_viewer import show_mpl, show_plotly  # noqa: E402
from app.components.slider_panel import Param, slider_panel  # noqa: E402
from physics.magnetism_11 import wire_loop_solenoid as wls  # noqa: E402
from viz.animations.field_flow import magnetic_flow_figure  # noqa: E402
from viz.plots_2d.magnetic_field_plot import wires_figure  # noqa: E402
from viz.style import PALETTE, apply_layout  # noqa: E402

PAGE_ID, CODES = "manyetik_alan", ["11.2.4.1", "11.2.4.2"]
setup_page("Manyetik alan kaynakları", "🌀")
header("Tel, halka ve bobinin manyetik alanı", CODES, "🌀")
explore = standard_tabs(PAGE_ID, CODES)

with explore:
    tab_w, tab_l, tab_s = st.tabs(["Düz tel", "Dairesel halka", "Solenoid"])
    with tab_w:
        c1, c2 = st.columns([1, 1.4])
        with c1:
            p = slider_panel([Param("i", "Akım", 1.0, 50.0, 10.0, 1.0, "A"),
                              Param("r", "Uzaklık", 1.0, 30.0, 5.0, 1.0, "cm")], "w")
            b = wls.wire_field(p["i"], p["r"] / 100)
            st.metric("B = μ₀I / (2πr)", f"{b * 1e6:.1f} µT")
            r = np.linspace(1, 30, 200)
            fig = go.Figure(go.Scatter(x=r, y=wls.wire_field(p["i"], r / 100) * 1e6, mode="lines",
                                       line=dict(color=PALETTE["manyetik"], width=3)))
            fig.add_scatter(x=[p["r"]], y=[b * 1e6], mode="markers", marker=dict(size=12, color=PALETTE["pozitif"]),
                            showlegend=False)
            show_plotly(apply_layout(fig, "B – r (ters orantı)", "r (cm)", "B (µT)", height=300), key="w_plot")
        with c2:
            show_mpl(wires_figure([(0.0, 0.0, p["i"])], 0.3))
        with st.expander("🎬 Alan akışını animasyonla gör"):
            show_plotly(magnetic_flow_figure([(0.0, 0.0, p["i"])], 0.3), key="w_flow")
            st.caption("Parçacıklar tel çevresinde kapalı çemberler çizer: manyetik alan çizgilerinin başı sonu yoktur.")
    with tab_l:
        c1, c2 = st.columns([1, 1.4])
        with c1:
            p = slider_panel([Param("i", "Akım", 0.5, 20.0, 5.0, 0.5, "A"),
                              Param("R", "Yarıçap", 1.0, 20.0, 5.0, 0.5, "cm"),
                              Param("N", "Sarım sayısı", 1, 200, 10, 1, "")], "l")
            r_m = p["R"] / 100
            st.metric("Merkezde B = μ₀NI / 2R", f"{wls.loop_center_field(p['i'], r_m, p['N']) * 1e3:.3f} mT")
        with c2:
            z = np.linspace(-3 * r_m, 3 * r_m, 300)
            fig = go.Figure(go.Scatter(x=z * 100, y=wls.loop_axis_field(p["i"], r_m, z, p["N"]) * 1e3, mode="lines",
                                       line=dict(color=PALETTE["manyetik"], width=3)))
            show_plotly(apply_layout(fig, "Halka ekseni boyunca alan", "z (cm)", "B (mT)", height=340), key="l_plot")
    with tab_s:
        c1, c2 = st.columns([1, 1.4])
        with c1:
            p = slider_panel([Param("i", "Akım", 0.5, 10.0, 2.0, 0.5, "A"),
                              Param("N", "Toplam sarım", 50, 2000, 500, 50, ""),
                              Param("L", "Bobin boyu", 5.0, 50.0, 25.0, 1.0, "cm")], "s")
            n = wls.turns_per_meter(p["N"], p["L"] / 100)
            st.metric("Sarım yoğunluğu n", f"{n:.0f} sarım/m")
            st.metric("İç alan B = μ₀nI", f"{wls.solenoid_field(p['i'], n) * 1e3:.3f} mT")
            st.caption("İç alan bobinin çapına değil, sarım yoğunluğuna ve akıma bağlıdır.")
        with c2:
            i_vals = np.linspace(0.1, 10, 100)
            fig = go.Figure(go.Scatter(x=i_vals, y=[wls.solenoid_field(i, n) * 1e3 for i in i_vals], mode="lines",
                                       line=dict(color=PALETTE["manyetik"], width=3)))
            fig.add_scatter(x=[p["i"]], y=[wls.solenoid_field(p["i"], n) * 1e3], mode="markers",
                            marker=dict(size=12, color=PALETTE["pozitif"]), showlegend=False)
            show_plotly(apply_layout(fig, "B – I (doğru orantı)", "I (A)", "B (mT)", height=340), key="s_plot")
footer()
