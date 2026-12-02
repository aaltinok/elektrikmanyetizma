"""10. sınıf — Elektriksel güç, enerji ve elektrik güvenliği (10.1.2.3, 10.1.2.4)"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402

from app.components.page import footer, header, setup_page, standard_tabs  # noqa: E402
from app.components.plot_viewer import show_plotly  # noqa: E402
from app.components.slider_panel import Param, slider_panel  # noqa: E402
from physics.circuits import power_energy as pe  # noqa: E402
from physics.circuits import safety  # noqa: E402
from viz.animations.circuits_extra import fuse_figure  # noqa: E402
from viz.style import PALETTE, apply_layout  # noqa: E402

PAGE_ID, CODES = "guc_guvenlik", ["10.1.2.3", "10.1.2.4"]
DEVICES = {"Ütü": 2000, "Su ısıtıcı": 1800, "Fırın": 2200, "Saç kurutma": 1600, "Çamaşır makinesi": 500,
           "Buzdolabı": 150, "LED aydınlatma": 40, "Bilgisayar": 250}
setup_page("Güç ve güvenlik", "💡")
header("Elektriksel güç, enerji ve güvenlik", CODES, "💡")
explore = standard_tabs(PAGE_ID, CODES)

with explore:
    tab_power, tab_fuse, tab_body, tab_anim = st.tabs(["Güç ve fatura", "Prizde aşırı yük", "Vücuttan geçen akım",
                                                         "🎬 Sigorta atması"])
    with tab_power:
        p = slider_panel([Param("v", "Gerilim", 12.0, 240.0, 220.0, 1.0, "V"),
                          Param("r", "Direnç", 10.0, 500.0, 25.0, 1.0, "Ω"),
                          Param("h", "Günlük kullanım", 0.5, 12.0, 3.0, 0.5, "saat"),
                          Param("price", "Birim fiyat", 0.5, 10.0, 3.0, 0.1, "₺/kWh")], "pw", columns=2)
        power = pe.power_from_voltage(p["v"], p["r"])
        kwh_month = pe.kilowatt_hours(power, p["h"] * 30)
        c1, c2, c3 = st.columns(3)
        c1.metric("Akım", f"{p['v'] / p['r']:.2f} A")
        c2.metric("Güç  P = V²/R", f"{power:.0f} W")
        c3.metric("Aylık enerji", f"{kwh_month:.1f} kWh")
        st.metric("Aylık tutar", f"{pe.energy_cost(kwh_month, p['price']):.2f} ₺")
        st.caption("Güç (W) bir hızdır; enerji (kWh) güç × süredir ve faturaya esas olan büyüklüktür.")
    with tab_fuse:
        chosen = st.multiselect("Aynı prize bağlı cihazlar", list(DEVICES), default=["Ütü", "Buzdolabı"], key="fz_dev")
        fuse = st.select_slider("Sigorta değeri (A)", options=[6, 10, 16, 20, 25], value=16, key="fz_fuse")
        total = safety.total_current([DEVICES[d] for d in chosen])
        trips = safety.fuse_trips(total, fuse)
        fig = go.Figure(go.Bar(x=chosen or ["—"], y=[DEVICES[d] / 220 for d in chosen] or [0],
                               marker_color=PALETTE["elektrik"]))
        fig.add_hline(y=fuse, line=dict(color=PALETTE["pozitif"], dash="dash"), annotation_text="Sigorta")
        apply_layout(fig, "Cihaz akımları", "", "Akım (A)", height=300)
        show_plotly(fig, key="fz_bar")
        st.metric("Toplam akım", f"{total:.1f} A")
        (st.error if trips else st.success)("⚠️ Sigorta atar!" if trips else "✅ Sigorta dayanır.")
    with tab_body:
        v = st.select_slider("Dokunulan gerilim (V)", options=[6, 12, 24, 50, 110, 220, 380], value=220, key="bd_v")
        r_body = st.slider("Vücut direnci (Ω)", 500, 100_000, 1000, 500, key="bd_r",
                           help="Kuru deri çok daha yüksek, ıslak deri çok daha düşük dirençlidir.")
        i = safety.body_current(v, r_body)
        st.metric("Vücuttan geçen akım", f"{i * 1000:.1f} mA")
        st.info(f"Etki (yaklaşık, eğitim amaçlı): **{safety.risk_level(i)}**")
        st.caption("Islak eller direnci düşürür; aynı gerilimde akım ve tehlike artar. Gerçek yaralanma "
                   "akımın süresine ve yoluna da bağlıdır.")
    with tab_anim:
        st.caption("Isıl denge modeli: tel I²R ile ısınır; sıcaklık erime sıcaklığına ulaşınca sigorta atar. "
                   "t = τ ln(I²/(I² − I_n²)); I ≤ I_n ise hiç atmaz.")
        c1, c2 = st.columns([1, 2.2])
        with c1:
            rated = st.select_slider("Anma akımı I_n (A)", options=[6, 10, 16, 20, 25], value=10, key="fz2_rated")
            pf = slider_panel([Param("i", "Geçen akım", 4.0, 80.0, 25.0, 1.0, "A"), Param("tau", "Isıl zaman sabiti τ", 0.5, 5.0, 2.0, 0.5, "s")], "fz2")
            melt = safety.fuse_melt_time(pf["i"], rated, pf["tau"])
            st.metric("Atma süresi", f"{melt:.2f} s" if melt != float("inf") else "Atmaz (I ≤ I_n)")
            st.metric("I / I_n", f"{pf['i'] / rated:.2f}")
        with c2:
            show_plotly(fuse_figure(pf["i"], rated, pf["tau"]), key="fz2_fig")
footer()
