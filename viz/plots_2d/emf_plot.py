"""EMK–zaman grafikleri — 11.2.4.11"""
from __future__ import annotations

import numpy as np
import plotly.graph_objects as go

from viz.style import PALETTE, apply_layout


def emf_time_figure(t, emf, title: str = "EMK–zaman grafiği", t_unit: str = "s", emf_unit: str = "V") -> go.Figure:
    """Tek bir ε(t) eğrisi; sıfır çizgisi ve pik değer işaretlenir."""
    t = np.asarray(t, dtype=float)
    emf = np.asarray(emf, dtype=float)
    fig = go.Figure(go.Scatter(x=t, y=emf, mode="lines", name="ε(t)",
                               line=dict(color=PALETTE["emk"], width=3)))
    fig.add_hline(y=0, line=dict(color=PALETTE["notr"], width=1))
    k = int(np.argmax(np.abs(emf)))
    fig.add_scatter(x=[t[k]], y=[emf[k]], mode="markers+text", text=[f"{emf[k]:.3g} {emf_unit}"],
                    textposition="top center", marker=dict(size=10, color=PALETTE["akim"]),
                    name="Maksimum", showlegend=False)
    return apply_layout(fig, title, f"Zaman ({t_unit})", f"ε ({emf_unit})", height=340)
