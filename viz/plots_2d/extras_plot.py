"""Ek deney grafikleri: girdap freni, kablosuz şarj, iletim hattı kaybı"""
from __future__ import annotations

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from viz.style import PALETTE, apply_layout


def eddy_brake_figure(t, v_free, v_brake, x_free, x_brake) -> go.Figure:
    """Serbest düşme ile iletken tüpte frenli düşmenin hız ve yol karşılaştırması."""
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.1,
                        subplot_titles=("Hız v(t)", "Alınan yol x(t)"))
    for row, (free, brake) in enumerate(((v_free, v_brake), (x_free, x_brake)), start=1):
        fig.add_scatter(x=t, y=free, name="Serbest düşme", line=dict(color=PALETTE["notr"], dash="dash", width=3),
                        showlegend=row == 1, row=row, col=1)
        fig.add_scatter(x=t, y=brake, name="Bakır tüp içinde", line=dict(color=PALETTE["emk"], width=3),
                        showlegend=row == 1, row=row, col=1)
    fig.update_yaxes(title_text="v (m/s)", row=1, col=1)
    fig.update_yaxes(title_text="x (m)", row=2, col=1)
    fig.update_xaxes(title_text="t (s)", row=2, col=1)
    return apply_layout(fig, "", height=480)


def coupling_figure(d_cm, k, emf, d_now_cm: float) -> go.Figure:
    """Eşleşme katsayısı k(d) ve alıcı EMK'sının uzaklıkla azalması."""
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_scatter(x=d_cm, y=k, name="Eşleşme k", line=dict(color=PALETTE["akı"], width=3), secondary_y=False)
    fig.add_scatter(x=d_cm, y=np.abs(emf), name="|ε₂| (V)", line=dict(color=PALETTE["emk"], width=3, dash="dash"),
                    secondary_y=True)
    fig.add_vline(x=d_now_cm, line=dict(color=PALETTE["akim"], dash="dot"))
    fig.update_yaxes(title_text="k", range=[0, 1.05], secondary_y=False)
    fig.update_yaxes(title_text="|ε₂| (V)", secondary_y=True)
    return apply_layout(fig, "Bobinler uzaklaştıkça aktarım azalır", "Bobinler arası uzaklık (cm)", "", height=360)


def line_loss_figure(labels: list[str], losses_kw: list[float], percents: list[float]) -> go.Figure:
    """Farklı iletim gerilimlerinde hat kaybı (logaritmik eksen) ve yüzde kayıp."""
    colors = [PALETTE["pozitif"] if p > 10 else PALETTE["elektrik"] if p > 1 else PALETTE["manyetik"] for p in percents]
    fig = go.Figure(go.Bar(x=labels, y=losses_kw, marker_color=colors,
                           text=[f"%{p:.2f}" for p in percents], textposition="outside"))
    fig.update_yaxes(type="log")
    return apply_layout(fig, "Hat kaybı (yüzde, iletilen güce göre)", "İletim gerilimi", "Kayıp (kW, log ölçek)", height=360)


def comparison_figure(x, y_meas, x_dense, y_sim, xlabel: str, ylabel: str, uncertainty=None) -> go.Figure:
    """Ölçüm noktaları (varsa hata çubuklu) ve simülasyon eğrisi."""
    fig = go.Figure()
    fig.add_scatter(x=x_dense, y=y_sim, mode="lines", name="Simülasyon", line=dict(color=PALETTE["negatif"], width=3))
    error_y = dict(type="data", array=list(uncertainty), visible=True) if uncertainty is not None else None
    fig.add_scatter(x=x, y=y_meas, mode="markers", name="Ölçüm", error_y=error_y,
                    marker=dict(size=10, color=PALETTE["pozitif"], line=dict(width=1, color="white")))
    return apply_layout(fig, "Simülasyon ve ölçüm", xlabel, ylabel, height=380)


def residual_figure(x, residual, xlabel: str, ylabel: str, uncertainty=None) -> go.Figure:
    """Artıklar (ölçüm − simülasyon); sistematik eğilim model eksikliğine işaret eder."""
    fig = go.Figure()
    fig.add_hline(y=0, line=dict(color=PALETTE["notr"], width=1))
    error_y = dict(type="data", array=list(uncertainty), visible=True) if uncertainty is not None else None
    fig.add_scatter(x=x, y=residual, mode="markers", name="Artık", error_y=error_y,
                    marker=dict(size=9, color=PALETTE["akı"]))
    return apply_layout(fig, "Artıklar (ölçüm − simülasyon)", xlabel, ylabel, height=300)


def emf_speed_compare_figure(series: list[tuple[str, np.ndarray, np.ndarray]]) -> tuple[go.Figure, list[float]]:
    """Farklı hızlarda ε(t) eğrileri; her biri için pozitif lobun alanı ∫ε⁺dt (mV·s) hesaplanır.

    Mıknatıs halkadan geçerken akı Φ₀ → Φ_maks değişir; lobun alanı N·ΔΦ'dir ve hıza bağlı DEĞİLDİR
    (hız artınca lob yükselir ama daralır). Tüm geçişte ∫ε dt ≈ 0'dır, çünkü akı başta ve sonda ≈ 0'dır.
    """
    trapezoid = getattr(np, "trapezoid", None) or np.trapz
    fig = go.Figure()
    areas = []
    palette = [PALETTE["emk"], PALETTE["negatif"], PALETTE["manyetik"]]
    for k, (label, t, emf) in enumerate(series):
        area = float(trapezoid(np.clip(emf, 0, None), t)) * 1e3
        areas.append(area)
        fig.add_scatter(x=t, y=np.asarray(emf) * 1e3, mode="lines", name=f"{label} (pozitif lob alanı = {area:.3f} mV·s)",
                        line=dict(width=3, color=palette[k % 3]))
    fig.add_hline(y=0, line=dict(color=PALETTE["notr"], width=1))
    fig.update_layout(legend=dict(orientation="h", yanchor="top", y=-0.25, xanchor="left", x=0))
    return apply_layout(fig, "Hız arttıkça tepe büyür, lobun alanı (N·ΔΦ) değişmez", "Zaman (s)", "ε (mV)", height=400), areas
