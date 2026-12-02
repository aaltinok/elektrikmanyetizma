"""Erişilebilirlik yardımcıları: renk körlüğü paleti, hareketi azaltma ve grafik metin açıklaması."""
from __future__ import annotations

import re

import numpy as np
import plotly.graph_objects as go
import plotly.io as pio
from matplotlib.figure import Figure

# Okabe–Ito (renk körlüğüne dayanıklı) karşılıkları: proje paleti → erişilebilir palet
COLORBLIND_MAP: dict[str, str] = {
    "#d62728": "#D55E00",   # pozitif / EMK
    "#1f77b4": "#0072B2",   # negatif / seri 1
    "#e68a00": "#E69F00",   # elektrik
    "#2ca02c": "#009E73",   # manyetik
    "#9467bd": "#CC79A7",   # akı
    "#8c564b": "#56B4E9",
    "#17becf": "#F0E442",   # vurgu
}
_PATTERN = re.compile("|".join(re.escape(k) for k in COLORBLIND_MAP), re.IGNORECASE)


def apply_colorblind(fig: go.Figure) -> go.Figure:
    """Şeklin (kareler dahil) tüm renklerini Okabe–Ito karşılıklarıyla değiştirilmiş bir kopya döndürür."""
    text = _PATTERN.sub(lambda m: COLORBLIND_MAP[m.group(0).lower()], pio.to_json(fig))
    return pio.from_json(text)


def strip_motion(fig: go.Figure) -> go.Figure:
    """Animasyon karelerini, oynat düğmelerini ve kaydırıcıyı kaldırılmış, durağan bir kopya döndürür."""
    static = go.Figure(fig)
    static.frames = ()
    static.layout.updatemenus = ()     # update_layout boş listeyi birleştirir; doğrudan atama gerekir
    static.layout.sliders = ()
    return static


def _title_of(axis) -> str:
    title = getattr(axis, "title", None)
    return (getattr(title, "text", None) or "") if title is not None else ""


def describe_figure(fig: go.Figure) -> str:
    """Plotly şeklinin kısa Türkçe metin açıklaması (ekran okuyucular ve görme engelliler için)."""
    parts = []
    title = getattr(fig.layout.title, "text", None)
    parts.append(f"Grafik: {title}." if title else "Grafik.")
    x_title, y_title = _title_of(fig.layout.xaxis), _title_of(fig.layout.yaxis)
    if x_title or y_title:
        parts.append(f"Yatay eksen: {x_title or '—'}; dikey eksen: {y_title or '—'}.")
    for trace in fig.data:
        name = getattr(trace, "name", None) or trace.type
        x, y = getattr(trace, "x", None), getattr(trace, "y", None)
        if trace.type == "surface":
            z = np.asarray(trace.z, dtype=float)
            parts.append(f"Yüzey: yükseklik {np.nanmin(z):.3g} ile {np.nanmax(z):.3g} arasında.")
        elif x is not None and y is not None and len(x) and len(y):
            try:
                xs, ys = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
                parts.append(f"{name}: {len(xs)} nokta; x {np.nanmin(xs):.3g}…{np.nanmax(xs):.3g}, "
                             f"y {np.nanmin(ys):.3g}…{np.nanmax(ys):.3g}.")
            except (TypeError, ValueError):
                parts.append(f"{name}: {len(x)} nokta.")
        else:
            parts.append(f"{name} ({trace.type}).")
    if fig.frames:
        parts.append(f"Animasyon: {len(fig.frames)} kare; oynat, durdur, başa sar, hız ve kare kaydırıcısı vardır.")
    return " ".join(parts)


def describe_mpl_figure(fig: Figure) -> str:
    """Matplotlib şekli için başlık ve eksen etiketlerinden kısa açıklama."""
    parts = []
    for ax in fig.axes:
        bits = [t for t in (ax.get_title(), ax.get_xlabel(), ax.get_ylabel()) if t]
        if bits:
            parts.append(" · ".join(bits))
    return "Şekil: " + " | ".join(parts) + "." if parts else "Şekil."
