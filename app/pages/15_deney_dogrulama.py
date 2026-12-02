"""Deney doğrulama: simülasyon çıktılarını öğrencilerin gerçek ölçümleriyle karşılaştırma"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from dataclasses import dataclass  # noqa: E402
from typing import Callable  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

from app.components.page import footer, setup_page  # noqa: E402
from app.components.plot_viewer import show_plotly  # noqa: E402
from app.components.slider_panel import Param, slider_panel  # noqa: E402
from app.config import ROOT_DIR  # noqa: E402
from app.utils.measurements import parse_measurements  # noqa: E402
from physics import measurement as ms  # noqa: E402
from physics.constants import MU_0  # noqa: E402
from physics.magnetism_10 import earth_field  # noqa: E402
from viz.plots_2d.extras_plot import comparison_figure, residual_figure  # noqa: E402

EXAMPLES = ROOT_DIR / "data" / "examples"


@dataclass(frozen=True)
class Experiment:
    """Bir karşılaştırma deneyinin tanımı."""
    key: str
    title: str
    params: list[Param]
    x_col: str
    y_col: str
    u_col: str
    x_label: str
    y_label: str
    predict: Callable[[np.ndarray, dict], np.ndarray]
    fit: Callable[[pd.DataFrame, dict], tuple[str, float, float, str]]  # (ad, uydurulan, nominal, birim)
    note: str = ""


def _ohm_fit(df, p):
    return "Direnç R", ms.fit_resistance(df["V_V"], df["I_A"]), p["R"], "Ω"


def _rc_fit(df, p):
    v0 = p["V0"]
    return "Zaman sabiti τ", ms.fit_time_constant(df["t_s"], df["V_V"], v0), p["R"] * 1e3 * p["C"] * 1e-6, "s"


def _sol_fit(df, p):
    k_nom = MU_0 * p["N"] / (p["L"] / 100) * 1e3
    return "Eğim B/I", ms.fit_slope_through_origin(df["I_A"], df["B_mT"]), k_nom, "mT/A"


def _pusula_fit(df, p):
    k = ms.fit_slope_through_origin(df["I_A"], np.tan(np.radians(df["theta_deg"])))
    b_wire_per_a = MU_0 / (2 * np.pi * p["d"] / 100) * 1e6          # µT/A
    return "Yatay bileşen B_y", b_wire_per_a / k, p["Bh"], "µT"


def _rl_fit(df, p):
    i_inf = p["V"] / p["R"] * 1e3                                                     # mA
    tau = ms.fit_time_constant(df["t_ms"] / 1e3, df["I_mA"], i_inf)
    return "Zaman sabiti τ = L/R", tau, p["L"] * 1e-3 / p["R"], "s"


def _compass_osc_fit(df, p):
    tail = df["theta_deg"].to_numpy()[-max(3, len(df) // 5):]
    bw = MU_0 * p["I"] / (2 * np.pi * p["d"] / 100)
    return "Denge açısı (son %20'nin ortalaması)", float(np.mean(tail)), earth_field.equilibrium_angle_deg(bw, p["Bh"] * 1e-6), "°"


def _compass_osc_predict(x, p):
    bw = MU_0 * p["I"] / (2 * np.pi * p["d"] / 100)
    return earth_field.compass_response(x, bw, p["Bh"] * 1e-6, p["f"], p["z"])[0]


EXPERIMENTS: dict[str, Experiment] = {e.title: e for e in [
    Experiment("ohm", "Ohm yasası (V–I)", [Param("R", "Direncin etiket değeri", 10.0, 1000.0, 100.0, 1.0, "Ω")],
               "V_V", "I_A", "u_I_A", "V (V)", "I (A)", lambda x, p: x / p["R"], _ohm_fit,
               "Yalnızca pil veya ≤ 12 V güç kaynağı kullanın."),
    Experiment("rc", "RC devresinde sığaç yükleme",
               [Param("R", "Direnç", 1.0, 1000.0, 100.0, 1.0, "kΩ"), Param("C", "Sığa", 1.0, 2200.0, 100.0, 1.0, "µF"),
                Param("V0", "Kaynak gerilimi", 1.0, 12.0, 9.0, 0.5, "V")],
               "t_s", "V_V", "u_V_V", "t (s)", "V_C (V)",
               lambda x, p: p["V0"] * (1 - np.exp(-x / (p["R"] * 1e3 * p["C"] * 1e-6))), _rc_fit,
               "Elektrolitik sığacın kutuplarını doğru bağlayın; başlangıçta sığaç boş olmalı."),
    Experiment("solenoid", "Solenoid: B–I (telefon manyetometresi)",
               [Param("N", "Sarım sayısı", 20, 1000, 200, 10, ""), Param("L", "Bobin boyu", 2.0, 50.0, 10.0, 0.5, "cm")],
               "I_A", "B_mT", "u_B_mT", "I (A)", "B (mT)",
               lambda x, p: MU_0 * p["N"] / (p["L"] / 100) * x * 1e3, _sol_fit,
               "Dünya alanı için I = 0 satırı ekleyin; sayfa bu değeri otomatik çıkarır."),
    Experiment("pusula", "Telin pusula sapması",
               [Param("d", "Tel–pusula uzaklığı", 1.0, 10.0, 3.0, 0.5, "cm"),
                Param("Bh", "Dünya alanı yatay bileşeni", 10.0, 40.0, round(earth_field.horizontal_component() * 1e6, 1), 0.5, "µT")],
               "I_A", "theta_deg", "u_theta_deg", "I (A)", "Sapma θ (°)",
               lambda x, p: np.degrees(np.arctan(MU_0 * x / (2 * np.pi * p["d"] / 100) * 1e6 / p["Bh"])), _pusula_fit,
               "Teli kuzey–güney doğrultusunda, pusulanın hemen üstünde tutun; akımı kısa süre geçirin."),
    Experiment("rl", "RL devresinde akım yükselişi (ileri düzey)",
               [Param("V", "Kaynak gerilimi", 1.0, 24.0, 9.0, 0.5, "V"), Param("R", "Toplam direnç (bobin dahil)", 5.0, 200.0, 47.0, 1.0, "Ω"),
                Param("L", "Ölçülen endüktans", 10.0, 5000.0, 100.0, 10.0, "mH")],
               "t_ms", "I_mA", "u_I_mA", "t (ms)", "I (mA)",
               lambda x, p: p["V"] / p["R"] * 1e3 * (1 - np.exp(-x * 1e-3 * p["R"] / (p["L"] * 1e-3))), _rl_fit,
               "Hızlı bir olaydır (ms): osiloskop/veri kaydedici ya da büyük endüktanslı bobin gerekir. Yalnızca düşük gerilim."),
    Experiment("pusula_salinim", "Pusula iğnesinin sönümlü salınımı",
               [Param("I", "Tel akımı", 1.0, 10.0, 5.0, 0.5, "A"), Param("d", "Tel–pusula uzaklığı", 1.0, 10.0, 3.0, 0.5, "cm"),
                Param("Bh", "Dünya alanı yatay bileşeni", 10.0, 40.0, round(earth_field.horizontal_component() * 1e6, 1), 0.5, "µT"),
                Param("f", "İğnenin Dünya alanındaki frekansı", 0.3, 2.0, 1.0, 0.05, "Hz"), Param("z", "Sönüm oranı ζ", 0.05, 0.9, 0.12, 0.01, "")],
               "t_s", "theta_deg", "u_theta_deg", "t (s)", "Sapma θ (°)", _compass_osc_predict, _compass_osc_fit,
               "Akımı aniden açın ve telefonla (video, 30 kare/s) iğnenin açısını kare kare okuyun. f ve ζ'yı akımsız salınımdan ölçün."),
]}

setup_page("Deney doğrulama", "🔬")
st.title("🔬 Simülasyon – gerçek deney karşılaştırması")
st.caption("Kendi ölçümlerinizi yükleyin; simülasyonun tahminiyle ne kadar uyuştuğunu hata ölçütleriyle görün. "
           "Deney ayrıntıları: docs/deney_protokolleri.md")

exp = EXPERIMENTS[st.selectbox("Deney", list(EXPERIMENTS), key="dv_exp")]
left, right = st.columns([1, 1.8])
with left:
    st.markdown("**1) Kurulumun gerçek değerleri**")
    params = slider_panel(exp.params, f"dv_{exp.key}")
    threshold = st.slider("Kabul ölçütü: MAPE ≤ (%)", 1.0, 20.0, 5.0, 0.5, key="dv_thr",
                          help="Uyum eşiğini ölçüm yapmadan ÖNCE belirleyin ve raporda gerekçelendirin.")
    st.markdown("**2) Ölçüm dosyası**")
    columns = [exp.x_col, exp.y_col]
    st.caption(f"Gerekli sütunlar: `{exp.x_col}`, `{exp.y_col}`; isteğe bağlı belirsizlik: `{exp.u_col}`")
    st.download_button("⬇️ Boş şablonu indir", ",".join(columns + [exp.u_col]) + "\n", file_name=f"sablon_{exp.key}.csv",
                       mime="text/csv", key=f"dv_tpl_{exp.key}")
    uploaded = st.file_uploader("Ölçüm CSV dosyası", type="csv", key=f"dv_up_{exp.key}")
    use_example = st.toggle("Örnek (sentetik) veriyi kullan", value=False, key=f"dv_ex_{exp.key}")
    if exp.note:
        st.info(exp.note)

source = None
if uploaded is not None:
    source = uploaded.getvalue()
elif use_example:
    source = (EXAMPLES / f"ornek_sentetik_{exp.key}.csv").read_bytes()
    st.session_state["dv_example_active"] = True

with right:
    if source is None:
        st.info("Soldan ölçüm CSV dosyanızı yükleyin ya da örnek veriyle deneyin.")
    else:
        if uploaded is None:
            st.warning("⚠️ SENTETİK ÖRNEK VERİ — gerçek ölçüm değildir; raporda bulgu olarak kullanılamaz.")
        try:
            df = parse_measurements(source, columns, [exp.u_col])
            if exp.key == "solenoid" and (df["I_A"] == 0).any():
                df["B_mT"] = df["B_mT"] - float(df.loc[df["I_A"] == 0, "B_mT"].iloc[0])  # Dünya alanı taban düzeltmesi
                df = df[df["I_A"] != 0].reset_index(drop=True)
            x, y = df[exp.x_col].to_numpy(), df[exp.y_col].to_numpy()
            u = df[exp.u_col].to_numpy() if exp.u_col in df.columns else None
            y_sim = exp.predict(x, params)
            stats = ms.compare(y, y_sim, u)
        except ValueError as err:
            st.error(str(err))
        else:
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("MAPE", f"% {stats['mape_percent']:.2f}")
            c2.metric("RMSE", f"{stats['rmse']:.2e}")
            c3.metric("R²", f"{stats['r2']:.4f}")
            c4.metric("Ölçüm sayısı", stats["n"])
            if stats["mape_percent"] <= threshold:
                st.success(f"Uyum kabul ölçütünü sağlıyor (MAPE ≤ %{threshold:g}).")
            else:
                st.warning(f"Uyum kabul ölçütünü sağlamıyor (MAPE > %{threshold:g}). Ölçüm yöntemini ve model varsayımlarını sorgulayın.")
            if "within_uncertainty" in stats:
                st.caption(f"Noktaların %{100 * stats['within_uncertainty']:.0f}'i ölçüm belirsizliği içinde uyuşuyor.")
            xd = np.linspace(float(x.min()), float(x.max()), 200)
            show_plotly(comparison_figure(x, y, xd, exp.predict(xd, params), exp.x_label, exp.y_label, u), key="dv_fig")
            show_plotly(residual_figure(x, y - y_sim, exp.x_label, "Artık", u), key="dv_res")
            try:
                name, fitted, nominal, unit = exp.fit(df, params)
                diff = ms.relative_difference_percent(fitted, nominal)
                st.markdown(f"**Parametre uydurması — {name}:** uydurulan = {fitted:.4g} {unit}, "
                            f"kurulum değeri = {nominal:.4g} {unit} (fark %{diff:+.1f})")
            except ValueError as err:
                st.caption(f"Parametre uydurması yapılamadı: {err}")
            table = pd.DataFrame({exp.x_col: x, f"{exp.y_col}_olcum": y, f"{exp.y_col}_simulasyon": y_sim,
                                  "fark": y - y_sim, "bagil_hata_yuzde": np.abs((y - y_sim) / np.where(y == 0, np.nan, y)) * 100})
            st.download_button("⬇️ Karşılaştırma tablosunu indir (CSV)", table.to_csv(index=False).encode("utf-8-sig"),
                               file_name=f"karsilastirma_{exp.key}.csv", mime="text/csv", key="dv_dl")
footer()
