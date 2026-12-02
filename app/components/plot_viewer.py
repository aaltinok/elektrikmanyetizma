"""Grafik gösterim yardımcıları (erişilebilirlik seçenekleriyle)."""
from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st
from matplotlib.figure import Figure

from viz.accessibility import apply_colorblind, describe_figure, describe_mpl_figure, strip_motion

_PLOTLY_CONFIG = {"displaylogo": False, "modeBarButtonsToRemove": ["lasso2d", "select2d"]}


def _flag(name: str) -> bool:
    return bool(st.session_state.get(name, False))


def show_plotly(fig: go.Figure, key: str) -> None:
    """Plotly şeklini gösterir; kenar çubuğundaki erişilebilirlik seçeneklerini uygular."""
    if _flag("a11y_colorblind"):
        fig = apply_colorblind(fig)
    if _flag("a11y_reduce_motion") and fig.frames:
        fig = strip_motion(fig)
        st.caption("Hareket azaltıldı: animasyon durağan gösteriliyor.")
    st.plotly_chart(fig, width="stretch", key=key, config=_PLOTLY_CONFIG)
    if _flag("a11y_describe"):
        with st.expander("♿ Grafiği metin olarak oku"):
            st.write(describe_figure(fig))


def show_mpl(fig: Figure) -> None:
    """Matplotlib şeklini gösterir."""
    st.pyplot(fig, width="stretch")
    if _flag("a11y_describe"):
        with st.expander("♿ Şekli metin olarak oku"):
            st.write(describe_mpl_figure(fig))
