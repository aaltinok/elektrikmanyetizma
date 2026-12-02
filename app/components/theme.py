"""Görsel tema: kart biçimli metrikler, sekmeler, hero alanı (açık ve koyu temada çalışır)."""
from __future__ import annotations

import streamlit as st

from app.config import ROOT_DIR

LOGO = ROOT_DIR / "assets" / "images" / "logo.png"

_CSS = """
<style>
/* Metrik kartları */
[data-testid="stMetric"] {
    background: rgba(31, 119, 180, 0.07);
    border: 1px solid rgba(31, 119, 180, 0.22);
    border-radius: 14px;
    padding: 10px 16px;
}
[data-testid="stMetricLabel"] p { font-size: 0.82rem; opacity: 0.85; }
[data-testid="stMetricValue"] { font-weight: 700; }
/* Sekmeler */
button[data-baseweb="tab"] p { font-weight: 600; font-size: 0.98rem; }
/* Kenarlıklı kutular */
[data-testid="stVerticalBlockBorderWrapper"] { border-radius: 14px; }
/* Başlık vurgusu */
h1 { letter-spacing: -0.5px; }
/* Hero */
.hero {
    background: linear-gradient(120deg, rgba(31,119,180,0.95), rgba(44,160,44,0.85));
    color: white; border-radius: 20px; padding: 26px 30px; margin-bottom: 18px;
}
.hero h1 { color: white; margin: 0 0 4px 0; font-size: 2.1rem; }
.hero p { margin: 0; font-size: 1.05rem; opacity: 0.95; }
.chip {
    display: inline-block; padding: 2px 10px; margin: 2px 4px 2px 0; border-radius: 999px;
    background: rgba(255,255,255,0.22); font-size: 0.82rem;
}
.scenario-tag {
    display: inline-block; padding: 1px 10px; border-radius: 999px; font-size: 0.78rem;
    background: rgba(230,138,0,0.16); border: 1px solid rgba(230,138,0,0.45);
}
</style>
"""


def apply_theme() -> None:
    """Ortak CSS'i enjekte eder ve kenar çubuğuna logo ekler."""
    st.markdown(_CSS, unsafe_allow_html=True)
    if LOGO.exists():
        try:
            st.logo(str(LOGO), icon_image=str(LOGO))
        except (AttributeError, TypeError):  # eski Streamlit sürümleri
            pass


def hero(title: str, subtitle: str, chips: list[str]) -> None:
    """Ana sayfa üst bandı."""
    chip_html = "".join(f'<span class="chip">{c}</span>' for c in chips)
    st.markdown(f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p><div style="margin-top:10px">{chip_html}</div></div>',
                unsafe_allow_html=True)
