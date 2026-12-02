"""11. sınıf — Potansiyel enerji, potansiyel ve iş (11.2.2.1, 11.2.2.2, 11.2.2.3)"""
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
from physics.fields import potential, uniform_field  # noqa: E402
from viz.plots_2d.equipotential import equipotential_figure, potential_profile_figure, potential_surface_figure  # noqa: E402
from viz.style import PALETTE, apply_layout  # noqa: E402

PAGE_ID, CODES = "potansiyel", ["11.2.2.1", "11.2.2.2", "11.2.2.3"]
UC = 1e-6
setup_page("Potansiyel", "📈")
header("Potansiyel enerji, potansiyel ve iş", CODES, "📈")
explore = standard_tabs(PAGE_ID, CODES)

with explore:
    tab_map, tab_work, tab_uni = st.tabs(["Eşpotansiyel harita", "İş ve potansiyel enerji", "Düzgün alanda potansiyel"])
    with tab_map:
        c1, c2 = st.columns([1, 1.5])
        with c1:
            p = slider_panel([Param("q1", "q₁ (x = −1 m)", -10.0, 10.0, 5.0, 0.5, "µC"),
                              Param("q2", "q₂ (x = +1 m)", -10.0, 10.0, -5.0, 0.5, "µC")], "pm")
            charges = [(p["q1"] * UC, -1.0, 0.0), (p["q2"] * UC, 1.0, 0.0)]
            view = st.radio("Görünüm", ["2B harita", "3B yüzey"], horizontal=True, key="pm_view")
            show_alan = st.toggle("Alan çizgilerini de göster", True, key="pm_field", disabled=view == "3B yüzey")
            show_plotly(potential_profile_figure(charges), key="pm_profile")
        with c2:
            if view == "3B yüzey":
                show_plotly(potential_surface_figure(charges), key="pm_surface")
                st.caption("Pozitif yük tepe, negatif yük çukur oluşturur. Pozitif deneme yükü yokuş aşağı, "
                           "yani yüksek potansiyelden alçağa doğru kayar.")
            else:
                show_mpl(equipotential_figure(charges, 2.0, show_field=show_alan))
        st.caption("Potansiyel skalerdir, yüklerin katkıları cebirsel toplanır; alan ise vektördür.")
    with tab_work:
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Noktasal yük potansiyeli**")
            p = slider_panel([Param("q", "Kaynak yük Q", -10.0, 10.0, 4.0, 0.5, "µC"),
                              Param("ra", "A noktası uzaklığı", 0.1, 3.0, 0.5, 0.05, "m"),
                              Param("rb", "B noktası uzaklığı", 0.1, 3.0, 1.5, 0.05, "m"),
                              Param("qt", "Taşınan yük q", -5.0, 5.0, 1.0, 0.5, "µC")], "pw")
            va = potential.point_charge_potential(p["q"] * UC, p["ra"])
            vb = potential.point_charge_potential(p["q"] * UC, p["rb"])
            m1, m2 = st.columns(2)
            m1.metric("V_A", f"{va / 1e3:.2f} kV")
            m2.metric("V_B", f"{vb / 1e3:.2f} kV")
            w_field = potential.work_by_field(p["qt"] * UC, va, vb)
            st.metric("A→B alanın yaptığı iş", f"{w_field * 1e3:.2f} mJ")
            st.caption("W_alan = q (V_A − V_B). İş pozitifse alan yükü kendiliğinden hareket ettirir.")
        with c2:
            r = np.linspace(0.1, 3.0, 300)
            v = potential.point_charge_potential(p["q"] * UC, r) / 1e3
            fig = go.Figure(go.Scatter(x=r, y=v, mode="lines", line=dict(color=PALETTE["elektrik"], width=3)))
            fig.add_scatter(x=[p["ra"], p["rb"]], y=[va / 1e3, vb / 1e3], mode="markers+text", text=["A", "B"],
                            textposition="top center", marker=dict(size=12, color=PALETTE["pozitif"]), showlegend=False)
            show_plotly(apply_layout(fig, "V – r grafiği", "r (m)", "V (kV)", height=360), key="pw_plot")
    with tab_uni:
        c1, c2 = st.columns(2)
        with c1:
            p = slider_panel([Param("v", "Levhalar arası gerilim", 10.0, 500.0, 100.0, 10.0, "V"),
                              Param("d", "Levha aralığı", 1.0, 10.0, 4.0, 0.5, "cm"),
                              Param("x", "Konum (pozitif levhadan)", 0.0, 10.0, 2.0, 0.5, "cm")], "pu")
            d_m = p["d"] / 100
            e = uniform_field.field_strength(p["v"], d_m)
            x = min(p["x"], p["d"]) / 100
            st.metric("E = V / d", f"{e:.0f} V/m")
            st.metric("x konumundaki potansiyel", f"{float(uniform_field.potential_at(e, x, p['v'])):.1f} V")
        with c2:
            xs = np.linspace(0, d_m, 100)
            fig = go.Figure(go.Scatter(x=xs * 100, y=uniform_field.potential_at(e, xs, p["v"]), mode="lines",
                                       line=dict(color=PALETTE["elektrik"], width=3)))
            fig.add_scatter(x=[x * 100], y=[float(uniform_field.potential_at(e, x, p["v"]))], mode="markers",
                            marker=dict(size=12, color=PALETTE["pozitif"]), showlegend=False)
            show_plotly(apply_layout(fig, "Potansiyel doğrusal azalır", "x (cm)", "V (volt)", height=340), key="pu_plot")
footer()
