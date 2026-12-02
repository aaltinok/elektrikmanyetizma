"""11. sınıf — Alternatif akım, RLC devreleri ve transformatör (11.2.5.1 – 11.2.6.1)"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np  # noqa: E402
import streamlit as st  # noqa: E402

from app.components.page import footer, header, setup_page, standard_tabs  # noqa: E402
from app.components.plot_viewer import show_plotly  # noqa: E402
from app.components.slider_panel import Param, slider_panel  # noqa: E402
from physics.ac import ac_basics, lc_circuit, rlc_ac, transformer  # noqa: E402
from viz.animations.circuits_extra import lc_oscillation_figure  # noqa: E402
from viz.animations.phasor_animation import phasor_wave_figure, resonance_sweep_figure  # noqa: E402
from viz.animations.transformer_animation import transformer_figure  # noqa: E402
from viz.plots_2d.extras_plot import line_loss_figure  # noqa: E402
from viz.plots_2d.ac_wave_plot import ac_dc_figure, dual_waves_figure, impedance_figure, phasor_figure, waves_figure  # noqa: E402
from viz.style import PALETTE  # noqa: E402

PAGE_ID = "ac_transformer"
CODES = ["11.2.5.1", "11.2.5.2", "11.2.5.3", "11.2.5.4", "11.2.6.1"]
setup_page("AC ve transformatör", "〰️")
header("Alternatif akım, RLC ve transformatör", CODES, "〰️")
explore = standard_tabs(PAGE_ID, CODES)

with explore:
    tab_ac, tab_rlc, tab_tr, tab_grid, tab_lc = st.tabs(
        ["AC ve DC", "Seri RLC ve rezonans", "Transformatör", "🧪 Enerji nakli", "🎬 LC salınımı"])
    with tab_ac:
        c1, c2 = st.columns([1, 1.6])
        with c1:
            p = slider_panel([Param("vrms", "Etkin gerilim", 1.0, 240.0, 220.0, 1.0, "V"),
                              Param("f", "Frekans", 1.0, 200.0, 50.0, 1.0, "Hz"),
                              Param("R", "Direnç", 10.0, 500.0, 100.0, 10.0, "Ω")], "ac")
            vp = ac_basics.peak_from_rms(p["vrms"])
            m1, m2 = st.columns(2)
            m1.metric("Tepe değer", f"{vp:.1f} V")
            m2.metric("Periyot T", f"{ac_basics.period(p['f']) * 1e3:.1f} ms")
            st.metric("Dirençteki ortalama güç", f"{ac_basics.mean_power_resistive(p['vrms'], p['R']):.1f} W")
            st.caption("Aynı etkin değerli DC kaynak, dirençte aynı ısıtmayı yapar.")
        with c2:
            t, v_ac, v_dc = ac_basics.dc_equivalent_waveforms(vp, p["f"])
            show_plotly(ac_dc_figure(t, v_ac, v_dc, p["vrms"]), key="ac_plot")
    with tab_rlc:
        c1, c2 = st.columns([1, 1.6])
        with c1:
            p = slider_panel([Param("R", "R", 5.0, 200.0, 50.0, 5.0, "Ω"),
                              Param("L", "L", 10.0, 500.0, 100.0, 10.0, "mH"),
                              Param("C", "C", 10.0, 500.0, 100.0, 10.0, "µF"),
                              Param("f", "Frekans", 10.0, 300.0, 50.0, 1.0, "Hz"),
                              Param("v", "Tepe gerilim", 1.0, 100.0, 10.0, 1.0, "V")], "rlc")
            L, C = p["L"] * 1e-3, p["C"] * 1e-6
            s = rlc_ac.series_rlc(p["R"], L, C, p["v"], p["f"])
            m1, m2 = st.columns(2)
            m1.metric("X_L", f"{s['x_l']:.1f} Ω")
            m2.metric("X_C", f"{s['x_c']:.1f} Ω")
            m3, m4 = st.columns(2)
            m3.metric("Z", f"{s['z']:.1f} Ω")
            m4.metric("Faz açısı φ", f"{s['phase_deg']:.1f}°")
            st.metric("Rezonans frekansı f₀", f"{s['f0']:.1f} Hz")
            kind = "endüktif (akım geride)" if s["phase_deg"] > 1 else "kapasitif (akım ileride)" if s["phase_deg"] < -1 else "rezonansa yakın"
            st.info(f"Devre davranışı: **{kind}**")
        with c2:
            t = np.linspace(0, 3 / p["f"], 600)
            w = ac_basics.angular_frequency(p["f"])
            v_t = p["v"] * np.sin(w * t)
            i_t = s["i_peak"] * np.sin(w * t - np.radians(s["phase_deg"]))
            show_plotly(dual_waves_figure(t, v_t, i_t), key="rlc_wave")
            f, z, _ = rlc_ac.sweep(p["R"], L, C, 5.0, 400.0)
            show_plotly(impedance_figure(f, z, s["f0"], p["f"]), key="rlc_z")
            show_plotly(phasor_figure(p["v"], s["i_peak"], s["phase_deg"]), key="rlc_ph")
        with st.expander("🎬 Dönen fazörler: izdüşüm sinüsü çizer"):
            show_plotly(phasor_wave_figure(p["v"], s["i_peak"], s["phase_deg"], p["f"]), key="rlc_phasor_anim")
            st.caption("Fazörün düşey izdüşümü anlık değerdir. Akım fazörü gerilimden φ kadar geride (endüktif) ya da ileride (kapasitif) döner.")
        with st.expander("🎬 Frekans taraması: rezonansta akım tepesi"):
            show_plotly(resonance_sweep_figure(p["R"], L, C, p["v"], 5.0, 400.0), key="rlc_sweep_anim")
            st.caption("f₀'da X_L = X_C olur: Z = R, akım en büyük, φ = 0 (fazörler üst üste).")
    with tab_tr:
        c1, c2 = st.columns([1, 1.6])
        with c1:
            p = slider_panel([Param("vp", "Birincil gerilim (etkin)", 10.0, 400.0, 220.0, 5.0, "V"),
                              Param("np", "N_p", 50, 2000, 1000, 50, ""),
                              Param("ns", "N_s", 50, 2000, 100, 50, ""),
                              Param("ps", "İkincil yük gücü", 1.0, 500.0, 50.0, 1.0, "W"),
                              Param("eta", "Verim", 0.5, 1.0, 1.0, 0.01, "")], "tr")
            vs = transformer.secondary_voltage(p["vp"], int(p["np"]), int(p["ns"]))
            ip = transformer.primary_current(p["ps"], p["vp"], p["eta"])
            m1, m2 = st.columns(2)
            m1.metric("V_s", f"{vs:.1f} V")
            m2.metric("Tür", transformer.transformer_kind(int(p["np"]), int(p["ns"])))
            m3, m4 = st.columns(2)
            m3.metric("I_p", f"{ip:.3f} A")
            m4.metric("I_s", f"{p['ps'] / vs:.3f} A")
            st.caption("İdeal (η = 1) transformatörde V_p·I_p = V_s·I_s; gerilim artarsa akım azalır.")
        with c2:
            t = np.linspace(0, 0.06, 600)
            series = {"Birincil": (ac_basics.sinusoid(ac_basics.peak_from_rms(p["vp"]), 50, t), PALETTE["elektrik"]),
                      "İkincil": (ac_basics.sinusoid(ac_basics.peak_from_rms(vs), 50, t), PALETTE["negatif"])}
            show_plotly(waves_figure(t, series, "Giriş ve çıkış gerilimi", "v (V)"), key="tr_plot")
        with st.expander("🎬 Çekirdekteki akı ve gerilimler (animasyon)"):
            show_plotly(transformer_figure(ac_basics.peak_from_rms(p["vp"]), int(p["np"]), int(p["ns"]), 50.0), key="tr_anim")
            st.caption("Akı Φ, v_p'den 90° geridedir (v = N dΦ/dt). İdeal transformatörde v_s = v_p·N_s/N_p aynı fazdadır.")
    with tab_grid:
        st.caption("Aynı güç, daha yüksek gerilimle taşınırsa hat akımı azalır; ısı kaybı akımın karesiyle "
                   "(I²R) düştüğü için kayıp gerilimin karesiyle azalır. Yükseltici transformatör bu yüzden kullanılır.")
        c1, c2 = st.columns([1, 1.5])
        with c1:
            p = slider_panel([Param("P", "İletilen güç", 0.5, 50.0, 2.0, 0.5, "MW"),
                              Param("R", "Hat direnci", 0.5, 20.0, 4.0, 0.5, "Ω")], "gr")
            v_sel = st.select_slider("Seçili iletim gerilimi (kV)", options=[10, 33, 100, 154, 380], value=10, key="gr_v")
            power = p["P"] * 1e6
            i_sel, loss_sel = transformer.line_loss(power, v_sel * 1e3, p["R"])
            m1, m2 = st.columns(2)
            m1.metric("Hat akımı", f"{i_sel:.0f} A")
            m2.metric("Isı kaybı", f"{loss_sel / 1e3:.3g} kW")
            st.metric("Kayıp oranı", f"% {100 * loss_sel / power:.3f}")
            if v_sel == 10:
                st.info("Santral 10 kV üretiyorsa ve 10 kV'ta gönderilecekse transformatör gerekmez (N_s/N_p = 1).")
            else:
                st.info(f"Santral 10 kV üretiyorsa ve {v_sel} kV'ta gönderilecekse "
                        f"N_s/N_p = {v_sel / 10:g} olan bir yükseltici transformatör gerekir.")
            if loss_sel >= power:
                st.error("Kayıp iletilen gücü aşıyor: bu koşullarda iletim mümkün değil.")
        with c2:
            volts = [10, 33, 100, 154, 380]
            losses = [transformer.line_loss(power, v * 1e3, p["R"])[1] / 1e3 for v in volts]
            show_plotly(line_loss_figure([f"{v} kV" for v in volts], losses,
                                         [100 * loss * 1e3 / power for loss in losses]), key="gr_plot")
    with tab_lc:
        st.caption("Yüklü sığaç bobine boşalır: enerji elektrik alandan manyetik alana gidip gelir. Dirençsizken toplam enerji sabittir; "
                   "direnç eklenince salınım sönümlenir.")
        c1, c2 = st.columns([1, 2.4])
        with c1:
            pl = slider_panel([Param("L", "Endüktans", 20.0, 500.0, 100.0, 10.0, "mH"), Param("C", "Sığa", 20.0, 500.0, 100.0, 10.0, "µF"),
                               Param("v0", "Başlangıç gerilimi", 5.0, 20.0, 10.0, 1.0, "V")], "lcs")
            lh, cf = pl["L"] * 1e-3, pl["C"] * 1e-6
            r_crit = lc_circuit.critical_resistance(lh, cf)
            r_val = st.slider("Direnç R (Ω)", 0.0, float(round(0.9 * r_crit, 1)), 0.0, 0.5, key="lcs_R",
                              help=f"Kritik sönüm direnci {r_crit:.1f} Ω; üstünde salınım olmaz.")
            f0 = lc_circuit.natural_angular_frequency(lh, cf) / (2 * 3.14159265)
            st.metric("Doğal frekans f₀", f"{f0:.1f} Hz")
            st.metric("Toplam enerji ½CV²", f"{0.5 * cf * pl['v0'] ** 2 * 1e3:.2f} mJ")
        with c2:
            show_plotly(lc_oscillation_figure(cf * pl["v0"], lh, cf, r_val), key="lcs_fig")
footer()
