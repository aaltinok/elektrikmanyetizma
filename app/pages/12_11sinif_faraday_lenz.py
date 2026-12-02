"""11. sınıf — Manyetik akı, Faraday–Lenz, öz-indüksiyon ve EMK (11.2.4.6 – 11.2.4.9, 11.2.4.11)"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np  # noqa: E402
import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402

from app.components.js_labs import show_magnet_lab  # noqa: E402
from app.components.page import footer, header, setup_page, standard_tabs  # noqa: E402
from app.components.plot_viewer import show_plotly  # noqa: E402
from app.components.slider_panel import Param, slider_panel  # noqa: E402
from physics.induction import eddy, emf, faraday, lenz  # noqa: E402
from physics.induction import mutual_induction as mi  # noqa: E402
from physics.induction import self_induction as si  # noqa: E402
from physics.magnetism_11 import magnetic_flux  # noqa: E402
from viz.animations.induction_animation import magnet_through_loop_figure  # noqa: E402
from viz.animations.circuits_extra import rl_bulb_figure  # noqa: E402
from viz.animations.fields_extra import eddy_disk_figure  # noqa: E402
from viz.animations.rotating_loop import rotating_loop_figure  # noqa: E402
from viz.plots_2d.emf_plot import emf_time_figure  # noqa: E402
from viz.plots_2d.extras_plot import coupling_figure, eddy_brake_figure, emf_speed_compare_figure  # noqa: E402
from viz.plots_2d.flux_plot import flux_angle_figure  # noqa: E402
from viz.style import PALETTE, apply_layout  # noqa: E402

PAGE_ID = "faraday_lenz"
CODES = ["11.2.4.6", "11.2.4.7", "11.2.4.8", "11.2.4.9", "11.2.4.11"]
setup_page("Faraday–Lenz", "🧲")
header("Manyetik akı, indüksiyon ve EMK", CODES, "🧲")
explore = standard_tabs(PAGE_ID, CODES)

with explore:
    (tab_phi, tab_mag, tab_lenz, tab_self, tab_emf, tab_eddy, tab_wireless, tab_rot, tab_drag, tab_rl, tab_disk) = st.tabs(
        ["Manyetik akı", "Mıknatıs–halka (ana deney)", "Lenz yasası", "Öz-indüksiyon",
         "Hareketli iletken ve jeneratör", "🧪 Girdap akımı freni", "🧪 Kablosuz şarj", "🧪 Dönen çerçeve", "🖱️ Mıknatısı sürükle",
         "🎬 Bobinli ampul", "🎬 Girdap diski"])
    with tab_phi:
        c1, c2 = st.columns([1, 1.5])
        with c1:
            p = slider_panel([Param("b", "B", 0.05, 1.0, 0.4, 0.05, "T"),
                              Param("A", "Alan", 10.0, 500.0, 100.0, 10.0, "cm²"),
                              Param("th", "Normal–B açısı θ", 0, 360, 0, 5, "°")], "ph")
            area = p["A"] * 1e-4
            st.metric("Φ = BA cosθ", f"{magnetic_flux.magnetic_flux(p['b'], area, p['th']) * 1e3:.3f} mWb")
        with c2:
            th, phi = magnetic_flux.flux_vs_angle(p["b"], area)
            show_plotly(flux_angle_figure(th, phi * 1e3, p["th"]).update_yaxes(title_text="Φ (mWb)"), key="ph_plot")
    with tab_mag:
        c1, c2 = st.columns([1, 2.2])
        with c1:
            p = slider_panel([Param("v", "Mıknatıs hızı", 0.2, 3.0, 1.0, 0.1, "m/s"),
                              Param("N", "Halka sarım sayısı", 10, 500, 100, 10, ""),
                              Param("m", "Mıknatıs momenti", 0.2, 5.0, 1.0, 0.2, "A·m²"),
                              Param("a", "Halka yarıçapı", 1.0, 5.0, 2.0, 0.5, "cm")], "mg")
            z0 = 0.10
            t, z, phi, e = faraday.magnet_pass_signals(p["m"], p["a"] / 100, int(p["N"]), p["v"], z0, 2 * z0 / p["v"])
            st.metric("Tepe |ε|", f"{np.max(np.abs(e)) * 1e3:.1f} mV")
            st.metric("Tepe Φ", f"{np.max(phi) * 1e6:.1f} µWb")
            st.caption("Φ en büyükken ε ≈ 0'dır; ε, Φ'nin eğimiyle orantılıdır. Hızı artırınca tepe ε büyür, "
                       "toplam ∫ε dt ise aynı kalır.")
        with c2:
            show_plotly(magnet_through_loop_figure(t, z, phi, e, p["a"] / 100), key="mg_anim")
            with st.expander("📊 Hız karşılaştırması: tepe büyür, lobun alanı değişmez"):
                curves = []
                for factor in (1.0, 2.0, 3.0):
                    t_c, _, _, e_c = faraday.magnet_pass_signals(p["m"], p["a"] / 100, int(p["N"]), p["v"] * factor, z0,
                                                                2 * z0 / (p["v"] * factor), 1500)
                    curves.append((f"{p['v'] * factor:g} m/s", t_c, e_c))
                fig_cmp, _areas = emf_speed_compare_figure(curves)
                show_plotly(fig_cmp, key="mg_speed_cmp")
                st.caption("Lobun alanı N·ΔΦ'dir: akı değişimi aynı olduğundan hız ne olursa olsun aynı kalır.")
    with tab_lenz:
        c1, c2 = st.columns(2)
        with c1:
            b_dir = st.radio("Dış alan yönü (sayfaya göre)", [lenz.DISARI, lenz.ICERI], horizontal=True, key="lz_b")
            trend = st.radio("Akı", [lenz.ARTIYOR, lenz.AZALIYOR], horizontal=True, key="lz_t")
        with c2:
            st.metric("İndüksiyon alanı", lenz.induced_field_direction(b_dir, trend))
            st.metric("İndüksiyon akımı", lenz.induced_current_sense(b_dir, trend))
            st.caption("İndüksiyon alanı, akı DEĞİŞİMİNE karşı koyar: artışa zıt, azalışa aynı yönde alan üretir.")
    with tab_self:
        c1, c2 = st.columns([1, 1.5])
        with c1:
            p = slider_panel([Param("L", "Endüktans", 0.1, 5.0, 1.0, 0.1, "H"),
                              Param("R", "Direnç", 1.0, 100.0, 20.0, 1.0, "Ω"),
                              Param("v", "Kaynak", 1.0, 24.0, 12.0, 1.0, "V")], "si")
            tau = si.rl_time_constant(p["L"], p["R"])
            i_max = p["v"] / p["R"]
            st.metric("τ = L/R", f"{tau * 1e3:.1f} ms")
            st.metric("Kararlı akım V/R", f"{i_max:.3f} A")
            st.metric("Depolanan enerji ½LI²", f"{si.stored_energy(p['L'], i_max) * 1e3:.2f} mJ")
        with c2:
            t = np.linspace(0, 5 * tau, 300)
            i = si.rl_growth_current(p["v"], p["R"], p["L"], t)
            fig = go.Figure()
            fig.add_scatter(x=t * 1e3, y=i, name="Bobinli", line=dict(color=PALETTE["akim"], width=3))
            fig.add_scatter(x=t * 1e3, y=np.full_like(t, i_max), name="Bobinsiz (anında)",
                            line=dict(color=PALETTE["notr"], dash="dash"))
            show_plotly(apply_layout(fig, "Bobin akımın artışını geciktirir", "t (ms)", "I (A)", height=340), key="si_plot")
    with tab_emf:
        sub = st.radio("Düzenek", ["Raylar üzerinde çubuk", "AC jeneratör"], horizontal=True, key="em_sub")
        if sub.startswith("Raylar"):
            p = slider_panel([Param("b", "B", 0.05, 1.0, 0.5, 0.05, "T"),
                              Param("L", "Çubuk boyu", 0.1, 1.0, 0.4, 0.05, "m"),
                              Param("v", "Hız", 0.5, 10.0, 5.0, 0.5, "m/s"),
                              Param("R", "Devre direnci", 0.5, 20.0, 2.0, 0.5, "Ω")], "rd", columns=2)
            res = emf.rod_on_rails(p["b"], p["L"], p["v"], p["R"])
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("ε = Bℓv", f"{res['emf']:.2f} V")
            m2.metric("Akım", f"{res['current']:.2f} A")
            m3.metric("Frenleyen kuvvet", f"{res['force']:.3f} N")
            m4.metric("Güç", f"{res['power']:.2f} W")
            st.caption("Çubuğu sabit hızda tutmak için uygulanan mekanik güç (F·v), elektriksel güce eşittir.")
        else:
            p = slider_panel([Param("N", "Sarım", 10, 500, 100, 10, ""), Param("b", "B", 0.05, 1.0, 0.2, 0.05, "T"),
                              Param("A", "Alan", 10.0, 500.0, 100.0, 10.0, "cm²"),
                              Param("f", "Dönme frekansı", 1.0, 100.0, 50.0, 1.0, "Hz")], "gn", columns=2)
            omega = 2 * np.pi * p["f"]
            t = np.linspace(0, 3 / p["f"], 600)
            e = emf.generator_emf(int(p["N"]), p["b"], p["A"] * 1e-4, omega, t)
            st.metric("ε_maks = NBAω", f"{emf.generator_peak_emf(int(p['N']), p['b'], p['A'] * 1e-4, omega):.2f} V")
            show_plotly(emf_time_figure(t, e, "Jeneratör EMK'sı"), key="gn_plot")
    with tab_eddy:
        st.caption("İletken tüpten düşen mıknatıs, Lenz yasası gereği hızıyla orantılı bir frenleme kuvveti (F = k·v) "
                   "yaşar ve sabit bir sınır hıza ulaşır. Model basitleştirilmiştir; gerçek k, tüpün iletkenliğine ve "
                   "kalınlığına bağlıdır.")
        c1, c2 = st.columns([1, 1.6])
        with c1:
            p = slider_panel([Param("m", "Mıknatıs kütlesi", 5.0, 100.0, 20.0, 5.0, "g"),
                              Param("k", "Frenleme katsayısı k (tüp kalınlığı/iletkenliği)", 0.05, 1.5, 0.4, 0.05, "kg/s"),
                              Param("h", "Tüp boyu", 0.3, 2.0, 1.0, 0.1, "m")], "ed")
            mass = p["m"] / 1e3
            vs = eddy.terminal_velocity(mass, p["k"])
            t_free = float(np.sqrt(2 * p["h"] / 9.81))
            grid = np.linspace(0, 30, 6001)
            reach = np.nonzero(eddy.fall_distance(grid, mass, p["k"]) >= p["h"])[0]
            t_brake = float(grid[reach[0]]) if reach.size else float("inf")
            m1, m2 = st.columns(2)
            m1.metric("Sınır hız  v_s = mg/k", f"{vs:.2f} m/s")
            m2.metric("Serbest düşme süresi", f"{t_free:.2f} s")
            st.metric("Tüp içinde düşme süresi", f"{t_brake:.2f} s" if np.isfinite(t_brake) else "> 30 s")
            st.caption("Mıknatıs ağır ya da frenleme zayıfsa sınır hız büyür; k büyürse mıknatıs yavaş süzülür.")
        with c2:
            t_end = min(30.0, max(2 * t_free, t_brake * 1.15 if np.isfinite(t_brake) else 5.0))
            t = np.linspace(0, t_end, 300)
            show_plotly(eddy_brake_figure(t, 9.81 * t, eddy.fall_velocity(t, mass, p["k"]),
                                          eddy.free_fall_distance(t), eddy.fall_distance(t, mass, p["k"])), key="ed_plot")
    with tab_wireless:
        st.caption("Taban bobinindeki değişen akım, alıcı bobinden geçen akıyı değiştirir. Basit model: iki eş eksenli, "
                   "özdeş yarıçaplı bobin için eşleşme k(d) = (1 + (d/a)²)^(−3/2).")
        c1, c2 = st.columns([1, 1.6])
        with c1:
            p = slider_panel([Param("a", "Bobin yarıçapı", 1.0, 5.0, 3.0, 0.5, "cm"),
                              Param("d", "Bobinler arası uzaklık", 0.0, 12.0, 1.0, 0.5, "cm"),
                              Param("L1", "L₁ (taban)", 1.0, 20.0, 10.0, 1.0, "µH"),
                              Param("L2", "L₂ (alıcı)", 1.0, 20.0, 8.0, 1.0, "µH"),
                              Param("dI", "Taban akım değişimi ΔI", 0.5, 5.0, 1.0, 0.5, "A"),
                              Param("dt", "Değişim süresi Δt", 5.0, 100.0, 20.0, 5.0, "µs")], "wl")
            a, d = p["a"] / 100, p["d"] / 100
            k_now = float(mi.coupling_coefficient(d, a))
            m_now = float(mi.mutual_inductance(k_now, p["L1"] * 1e-6, p["L2"] * 1e-6))
            e2 = float(mi.secondary_emf(m_now, p["dI"], p["dt"] * 1e-6))
            m1, m2 = st.columns(2)
            m1.metric("Eşleşme k", f"{k_now:.2f}")
            m2.metric("M = k√(L₁L₂)", f"{m_now * 1e6:.2f} µH")
            st.metric("Alıcıda |ε₂| = M ΔI/Δt", f"{abs(e2):.2f} V")
            st.caption("Aktarım uzaklığın artmasıyla hızla düşer; bu yüzden telefon tabana değmeli ve ortalanmalıdır.")
        with c2:
            ds = np.linspace(0, 12, 200)
            ks = mi.coupling_coefficient(ds / 100, a)
            es = mi.secondary_emf(mi.mutual_inductance(ks, p["L1"] * 1e-6, p["L2"] * 1e-6), p["dI"], p["dt"] * 1e-6)
            show_plotly(coupling_figure(ds, ks, es, p["d"]), key="wl_plot")
    with tab_rot:
        st.caption("Düzgün alanda dönen çerçevede akı kosinüsle, EMK sinüsle değişir: akı sıfırdan geçerken EMK "
                   "en büyüktür. Oynat'a basıp çerçeveyi izle ya da kaydırıcıyla ilerlet.")
        c1, c2 = st.columns([1, 2])
        with c1:
            p = slider_panel([Param("N", "Sarım sayısı", 10, 500, 100, 10, ""),
                              Param("b", "B", 0.05, 1.0, 0.2, 0.05, "T"),
                              Param("A", "Alan", 10.0, 500.0, 100.0, 10.0, "cm²"),
                              Param("f", "Dönme frekansı", 1.0, 20.0, 5.0, 1.0, "Hz")], "rt")
            st.metric("ε_maks = NBAω",
                      f"{emf.generator_peak_emf(int(p['N']), p['b'], p['A'] * 1e-4, 2 * np.pi * p['f']):.2f} V")
            st.caption("Çerçeve normali B ile 0°'deyken akı maksimum, EMK sıfırdır; 90°'de tersi olur.")
        with c2:
            show_plotly(rotating_loop_figure(int(p["N"]), p["b"], p["A"] * 1e-4, p["f"]), key="rt_anim")
    with tab_drag:
        st.caption("Mıknatısı fareyle yukarı–aşağı sürükle ya da bırak: Φ, ε ve galvanometre anında tepki verir.")
        c1, c2 = st.columns([1, 2.2])
        with c1:
            pd_ = slider_panel([Param("N", "Halka sarım sayısı", 10, 500, 100, 10, ""),
                                Param("m", "Mıknatıs momenti", 0.2, 5.0, 1.0, 0.2, "A·m²"),
                                Param("a", "Halka yarıçapı", 1.0, 5.0, 2.0, 0.5, "cm")], "dg")
            st.info("Hızlı sürükle → büyük ε. Durunca ε = 0. Kutupları çevir → ε'nun işareti değişir (Lenz).")
        with c2:
            show_magnet_lab(int(pd_["N"]), pd_["m"], pd_["a"] / 100)

    with tab_rl:
        st.caption("Anahtar kapanınca bobinli koldaki akım e^{−t/τ} ile yükselir (τ = L/R) çünkü bobin akım DEĞİŞİMİNE karşı koyar; "
                   "yalnız ampullü devrede akım anında kurulur. Sonunda ikisi de eşit parlar.")
        c1, c2 = st.columns([1, 2.4])
        with c1:
            pr = slider_panel([Param("emf", "Kaynak", 6.0, 24.0, 12.0, 1.0, "V"), Param("R", "Ampul direnci", 5.0, 100.0, 20.0, 5.0, "Ω"),
                               Param("L", "Endüktans", 0.5, 10.0, 2.0, 0.5, "H")], "rlb")
            st.metric("Zaman sabiti τ = L/R", f"{si.rl_time_constant(pr['L'], pr['R']) * 1e3:.0f} ms")
            st.metric("Kararlı akım V/R", f"{pr['emf'] / pr['R']:.2f} A")
        with c2:
            show_plotly(rl_bulb_figure(pr["emf"], pr["R"], pr["L"]), key="rlb_fig")
    with tab_disk:
        st.caption("Mıknatıs alanındaki dönen diskte girdap akımları oluşur ve Lenz yasası gereği dönmeyi frenler (J dω/dt = −kω). "
                   "Yarıklar akım yollarını keser; frenleme zayıflar.")
        c1, c2 = st.columns([1, 2.4])
        with c1:
            pk = slider_panel([Param("w", "Başlangıç hızı ω₀", 5.0, 40.0, 20.0, 1.0, "rad/s"), Param("J", "Eylemsizlik momenti", 0.005, 0.05, 0.01, 0.005, "kg·m²"),
                               Param("k", "Frenleme katsayısı (tam disk)", 0.02, 0.2, 0.05, 0.01, "N·m·s"),
                               Param("s", "Yarıklı diskte kalan frenleme oranı", 0.1, 0.6, 0.3, 0.05, "")], "dsk")
            st.metric("Tam disk τ = J/k", f"{pk['J'] / pk['k']:.2f} s")
            st.metric("Yarıklı disk τ", f"{pk['J'] / eddy.slotted_damping(pk['k'], pk['s']):.2f} s")
        with c2:
            show_plotly(eddy_disk_figure(pk["w"], pk["J"], pk["k"], pk["s"]), key="dsk_fig")
footer()
