"""Ortak renk paleti ve grafik tema yardımcıları."""
from __future__ import annotations

import plotly.graph_objects as go
from matplotlib.figure import Figure

# Renk körlüğüne duyarlı, tutarlı renk dili (tüm sayfalarda aynı anlam)
PALETTE: dict[str, str] = {
    "pozitif": "#d62728",     # + yük, kuzey kutbu
    "negatif": "#1f77b4",     # − yük, güney kutbu
    "elektrik": "#e68a00",    # elektrik alan / gerilim
    "manyetik": "#2ca02c",    # manyetik alan
    "akim": "#222222",        # akım
    "akı": "#9467bd",         # manyetik akı
    "emk": "#d62728",         # EMK
    "notr": "#7f7f7f",
    "vurgu": "#17becf",
}

SERIES = ["#1f77b4", "#e68a00", "#2ca02c", "#9467bd", "#8c564b", "#17becf"]
FONT = "Inter, Segoe UI, Arial, sans-serif"


def apply_layout(fig: go.Figure, title: str = "", xlabel: str = "", ylabel: str = "",
                 height: int = 420) -> go.Figure:
    """Plotly şekline ortak yerleşimi uygular."""
    fig.update_layout(
        title=dict(text=title, x=0.02, font=dict(size=16)),
        height=height,
        margin=dict(l=55, r=20, t=55 if title else 20, b=50),
        font=dict(family=FONT, size=13),
        template="plotly_white",
        legend=dict(orientation="h", yanchor="bottom", y=1.0, xanchor="right", x=1.0),
        hovermode="closest",
    )
    if xlabel:
        fig.update_xaxes(title_text=xlabel)
    if ylabel:
        fig.update_yaxes(title_text=ylabel)
    return fig


def new_mpl_figure(width: float = 6.0, height: float = 5.0) -> Figure:
    """pyplot kullanmadan (global durum olmadan) matplotlib şekli üretir."""
    return Figure(figsize=(width, height), layout="constrained")


def draw_charge(ax, x: float, y: float, q: float, radius: float = 0.07) -> None:
    """Nokta yükü renkli daire ve işaretiyle çizer."""
    from matplotlib.patches import Circle
    color = PALETTE["pozitif"] if q > 0 else PALETTE["negatif"] if q < 0 else PALETTE["notr"]
    ax.add_patch(Circle((x, y), radius, color=color, zorder=5))
    ax.text(x, y, "+" if q > 0 else "−" if q < 0 else "0", color="white", ha="center",
            va="center", fontsize=11, fontweight="bold", zorder=6)
