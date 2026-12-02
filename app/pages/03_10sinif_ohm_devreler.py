"""10. sınıf — Ohm Yasası, seri/paralel devreler (10.1.2.1, 10.1.2.2)"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import streamlit as st  # noqa: E402

from app.components.circuit_canvas import render_circuit  # noqa: E402
from app.components.page import footer, header, setup_page, standard_tabs  # noqa: E402
from app.components.plot_viewer import show_plotly  # noqa: E402
from app.components.slider_panel import Param, slider_panel  # noqa: E402
from physics.circuits import ohm  # noqa: E402
from physics.circuits import series_parallel as sp  # noqa: E402
from viz.animations.circuits_extra import battery_load_figure  # noqa: E402
from viz.animations.electron_flow import electron_flow_compare_figure  # noqa: E402
from viz.plots_2d.circuit_plot import circuit_flow_figure  # noqa: E402
from viz.plots_2d.vi_plot import vi_figure  # noqa: E402

PAGE_ID, CODES = "ohm_devreler", ["10.1.2.1", "10.1.2.2"]
setup_page("Ohm Yasası ve devreler", "🔋")
header("Ohm Yasası ve devre bağlantıları", CODES, "🔋")
explore = standard_tabs(PAGE_ID, CODES)

with explore:
    mode = st.radio("Konu", ["Ohm Yasası (V–I)", "Seri / paralel devre", "🎬 Pil uç gerilimi (animasyon)"], horizontal=True,
                    key="ohm_mode")
    if mode.startswith("Ohm"):
        left, right = st.columns([1, 1.6])
        with left:
            p = slider_panel([Param("v", "Gerilim", 0.0, 24.0, 12.0, 0.5, "V"),
                              Param("r1", "R₁", 1.0, 100.0, 10.0, 1.0, "Ω"),
                              Param("r2", "R₂ (karşılaştırma)", 1.0, 100.0, 25.0, 1.0, "Ω")], "ohm")
            i1, i2 = ohm.current(p["v"], p["r1"]), ohm.current(p["v"], p["r2"])
            st.metric("R₁ için akım", f"{i1:.3f} A")
            st.metric("R₂ için akım", f"{i2:.3f} A")
            st.caption("Eğim 1/R'dir: direnç büyüdükçe doğru yatıklaşır.")
        with right:
            fig = vi_figure({"R₁": p["r1"], "R₂": p["r2"]}, 24.0, point=(p["v"], i1))
            show_plotly(fig, key="ohm_vi")
        with st.expander("🎬 İki direnci yan yana karşılaştır (elektron akışı)"):
            i_max = max(i1, i2, 1e-9)
            show_plotly(electron_flow_compare_figure(i1 / i_max, i2 / i_max, (f"R₁ = {p['r1']:g} Ω", f"R₂ = {p['r2']:g} Ω")),
                        key="ohm_flow_cmp")
            st.caption("Aynı gerilimde küçük direnç daha büyük akım geçirir: elektronlar daha hızlı akar.")
    elif mode.startswith("Seri"):
        left, right = st.columns([1, 1.6])
        with left:
            kind = st.radio("Bağlantı", ["seri", "paralel"], horizontal=True, key="sp_kind")
            n = st.slider("Direnç sayısı", 2, 4, 3, key="sp_n")
            emf_p = slider_panel([Param("emf", "Üreteç EMK", 1.0, 24.0, 12.0, 0.5, "V"),
                                  Param("r_int", "İç direnç r", 0.0, 5.0, 0.0, 0.1, "Ω")], "spc")
            defaults = [10.0, 20.0, 30.0, 40.0]
            rs = [st.number_input(f"R{k + 1} (Ω)", min_value=1.0, max_value=500.0, value=defaults[k], step=1.0,
                                  key=f"sp_r{k}") for k in range(n)]
        if kind == "seri":
            res = sp.series_circuit(emf_p["emf"], emf_p["r_int"], rs)
            currents = [res["current"]]
            detail = [f"R{k + 1}: V = {d:.2f} V" for k, d in enumerate(res["drops"])]
        else:
            res = sp.parallel_circuit(emf_p["emf"], emf_p["r_int"], rs)
            currents = res["branch_currents"]
            detail = [f"R{k + 1}: I = {c:.3f} A" for k, c in enumerate(currents)]
        with right:
            view = st.radio("Gösterim", ["Şema", "Canlı akım"], horizontal=True, key="sp_view")
            if view == "Canlı akım":
                show_plotly(circuit_flow_figure(kind, emf_p["emf"], rs, currents), key="sp_flow")
                st.caption("Noktaların hızı o koldaki akımla orantılıdır; direncin rengi ısınmayı (I²R) gösterir.")
            else:
                render_circuit(kind, emf_p["emf"], rs, currents, key="sp_circuit")
            c1, c2, c3 = st.columns(3)
            c1.metric("Eşdeğer direnç", f"{res['r_eq']:.2f} Ω")
            c2.metric("Toplam akım", f"{res['current']:.3f} A")
            c3.metric("Uç gerilimi", f"{res['terminal_voltage']:.2f} V")
            st.write(" · ".join(detail))
    else:
        st.caption("Yük direnci azaldıkça akım artar; iç dirençteki düşüm yüzünden uç gerilimi azalır. Yüke aktarılan güç R = r'de en büyüktür.")
        c1, c2 = st.columns([1, 2.4])
        with c1:
            pb = slider_panel([Param("emf", "EMK ε", 1.5, 24.0, 12.0, 0.5, "V"), Param("r", "İç direnç r", 0.2, 10.0, 2.0, 0.2, "Ω")], "bat")
            st.metric("En büyük güç (R = r)", f"{sp.load_power(pb['emf'], pb['r'], sp.max_power_load(pb['r'])):.2f} W")
            st.metric("O andaki verim", f"% {100 * sp.source_efficiency(pb['r'], sp.max_power_load(pb['r'])):.0f}")
        with c2:
            show_plotly(battery_load_figure(pb["emf"], pb["r"], 0.05 * pb["r"], 50 * pb["r"]), key="bat_fig")
footer()
