"""10. sınıf — Mıknatıs, akım geçen tel ve Dünya'nın manyetik alanı (10.1.3.1, 10.1.4.1, 10.1.4.2)"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import streamlit as st  # noqa: E402

from app.components.page import footer, header, setup_page, standard_tabs  # noqa: E402
from app.components.plot_viewer import show_mpl  # noqa: E402
from physics.constants import B_EARTH  # noqa: E402
from physics.magnetism_10 import earth_field, wire_field  # noqa: E402
from app.components.plot_viewer import show_plotly  # noqa: E402
from app.components.slider_panel import Param, slider_panel  # noqa: E402
from viz.animations.fields_extra import compass_figure, filings_figure  # noqa: E402
from viz.plots_2d.magnetic_field_plot import bar_magnet_figure, compass_deflection_figure, wires_figure  # noqa: E402

PAGE_ID, CODES = "manyetizma", ["10.1.3.1", "10.1.4.1", "10.1.4.2"]
setup_page("Manyetizma (10. sınıf)", "🧲")
header("Mıknatıs, tel ve Dünya'nın manyetik alanı", CODES, "🧲")
explore = standard_tabs(PAGE_ID, CODES)

with explore:
    tab_m, tab_w, tab_e, tab_anim = st.tabs(["Çubuk mıknatıs", "Akım geçen tel", "Dünya'nın alanı", "🎬 Ek animasyonlar"])
    with tab_m:
        c1, c2 = st.columns([1, 1.6])
        with c1:
            ang = st.slider("Mıknatısın dönme açısı (°)", 0, 360, 0, 15, key="mg_ang")
            comp = st.toggle("Pusula iğnelerini göster", value=True, key="mg_comp")
            st.caption("Çizgiler N'den S'ye (dışarıda) gider ve mıknatısın içinden kapanır.")
        with c2:
            show_mpl(bar_magnet_figure(ang, comp))
    with tab_w:
        c1, c2 = st.columns([1, 1.6])
        with c1:
            n_wires = st.radio("Tel sayısı", [1, 2], horizontal=True, key="wr_n")
            i1 = st.slider("Akım I₁ (A) (+: dışarı, −: içeri)", -20, 20, 10, 1, key="wr_i1")
            wires = [(0.0, 0.0, float(i1))] if n_wires == 1 else []
            if n_wires == 2:
                i2 = st.slider("Akım I₂ (A)", -20, 20, -10, 1, key="wr_i2")
                gap = st.slider("Tel aralığı (cm)", 5, 30, 20, 1, key="wr_gap") / 100
                wires = [(-gap / 2, 0.0, float(i1)), (gap / 2, 0.0, float(i2))]
            r = st.slider("Ölçüm uzaklığı r (cm)", 1, 30, 5, 1, key="wr_r") / 100
            st.metric("Tek telin r uzaklığındaki alanı", f"{wire_field.field_magnitude(i1 or 1e-9, r) * 1e6:.1f} µT")
            if i1:
                st.caption(f"Alan yönü: {wire_field.field_direction(i1 > 0)} (sağ el kuralı)")
        with c2:
            show_mpl(wires_figure(wires))
    with tab_e:
        c1, c2 = st.columns([1, 1.2])
        with c1:
            incl = st.slider("Eğim açısı (°)", 0, 90, 57, 1, key="er_i",
                             help="Alan çizgisinin yatayla yaptığı açı; kutuplara yaklaştıkça artar.")
            cur = st.slider("Pusulanın üstündeki telde akım (A)", 0.0, 20.0, 5.0, 0.5, key="er_cur")
            dist = st.slider("Telin pusulaya uzaklığı (cm)", 1, 20, 3, 1, key="er_d") / 100
            b_h = earth_field.horizontal_component(B_EARTH, incl)
            b_w = wire_field.field_magnitude(cur, dist) if cur > 0 else 0.0
            theta = earth_field.compass_deflection_deg(b_w, b_h)
            m1, m2, m3 = st.columns(3)
            m1.metric("B_yatay", f"{b_h * 1e6:.1f} µT")
            m2.metric("B_tel", f"{b_w * 1e6:.1f} µT")
            m3.metric("Sapma", f"{theta:.1f}°")
            st.caption("tan θ = B_tel / B_yatay. Tel, pusulanın üstünde kuzey–güney doğrultusunda "
                       "kabul edilmiştir; alanı Dünya'nın yatay bileşenine diktir.")
        with c2:
            show_mpl(compass_deflection_figure(theta))
    with tab_anim:
        which = st.radio("Animasyon", ["Pusula iğnesinin sönümlü salınımı", "Demir tozu ile alan çizgileri"], horizontal=True, key="m_anim")
        if which.startswith("Pusula"):
            st.caption("Akım açıldığı anda iğne kuzeyde ve durgundur; eylemsizliği nedeniyle denge açısını aşıp sönümlü salınır.")
            c1, c2 = st.columns([1, 2.2])
            with c1:
                pc = slider_panel([Param("i", "Tel akımı", 1.0, 10.0, 5.0, 0.5, "A"), Param("d", "Tel–pusula uzaklığı", 1.0, 10.0, 3.0, 0.5, "cm"),
                                   Param("bh", "Dünya alanı yatay bileşeni", 10.0, 40.0, 27.2, 0.5, "µT"),
                                   Param("f", "İğnenin doğal frekansı (yalnız Dünya alanında)", 0.3, 2.0, 1.0, 0.1, "Hz"),
                                   Param("z", "Sönüm oranı ζ", 0.05, 0.9, 0.12, 0.01, "")], "cmp")
                bw = wire_field.field_magnitude(pc["i"], pc["d"] / 100)
                eq = earth_field.equilibrium_angle_deg(bw, pc["bh"] * 1e-6)
                st.metric("Denge sapması θ_denge", f"{eq:.1f}°")
                st.metric("Yeni salınım frekansı", f"{earth_field.compass_angular_frequency(pc['f'], bw, pc['bh'] * 1e-6) / (2 * 3.14159265):.2f} Hz")
            with c2:
                show_plotly(compass_figure(bw, pc["bh"] * 1e-6, pc["f"], pc["z"]), key="cmp_fig")
        else:
            labels = {"Çubuk mıknatıs": "magnet", "Zıt kutuplar karşı karşıya (çeker)": "attract",
                      "Aynı kutuplar karşı karşıya (iter)": "repel", "Akım geçen düz tel": "wire"}
            choice = st.radio("Düzen", list(labels), horizontal=True, key="fil_kind")
            show_plotly(filings_figure(labels[choice]), key="fil_fig")
            st.caption("Toz taneleri küçük mıknatıs gibi alan doğrultusuna döner; güçlü alanda daha çabuk dizilir. ▶ Oynat'a bas.")
footer()
