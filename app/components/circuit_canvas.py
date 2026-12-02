"""Devre çizim alanı."""
from __future__ import annotations

from collections.abc import Sequence

import streamlit as st

from app.components.plot_viewer import show_plotly
from viz.plots_2d.circuit_plot import circuit_figure


def render_circuit(kind: str, emf: float, resistors: Sequence[float], currents: Sequence[float] | None,
                   key: str) -> None:
    """Seri/paralel devre şemasını çizer."""
    try:
        show_plotly(circuit_figure(kind, emf, resistors, currents), key=key)
    except ValueError as err:  # geçersiz tür/boş liste
        st.warning(str(err))
