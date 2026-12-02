"""Plotly animasyonları için ortak oynatma denetimleri: oynat/durdur, başa sar, hız ve kare kaydırıcısı."""
from __future__ import annotations

import plotly.graph_objects as go

SPEEDS = ((0.25, "0,25×"), (0.5, "0,5×"), (1.0, "1×"), (2.0, "2×"))


def _play_args(duration_ms: float) -> list:
    return [None, dict(frame=dict(duration=duration_ms, redraw=True), fromcurrent=True,
                       transition=dict(duration=0), mode="immediate")]


def add_play_controls(fig: go.Figure, frame_ms: int = 40, with_slider: bool = True,
                      slider_label: str = "Kare") -> go.Figure:
    """Şekle Oynat/Durdur/Başa sar düğmeleri, hız seçici ve (isteğe bağlı) kare kaydırıcısı ekler.

    Hız düğmeleri animasyonu seçilen çarpanla yeniden başlatır (kare süresi = frame_ms / hız).
    """
    pause_args = [[None], dict(frame=dict(duration=0, redraw=False), mode="immediate", transition=dict(duration=0))]
    rewind_args = [[fig.frames[0].name] if fig.frames else [None],
                   dict(frame=dict(duration=0, redraw=True), mode="immediate", transition=dict(duration=0))]
    row_y = -0.12
    fig.update_layout(updatemenus=[
        dict(type="buttons", direction="left", x=0.0, y=row_y, xanchor="left", yanchor="top", showactive=False,
             buttons=[dict(label="▶ Oynat", method="animate", args=_play_args(frame_ms)),
                      dict(label="⏸ Durdur", method="animate", args=pause_args),
                      dict(label="⏮ Başa", method="animate", args=rewind_args)]),
        dict(type="buttons", direction="left", x=1.0, y=row_y, xanchor="right", yanchor="top", showactive=False,
             buttons=[dict(label=f"Hız {label}", method="animate", args=_play_args(frame_ms / speed))
                      for speed, label in SPEEDS])])
    margin_bottom = 90
    if with_slider and fig.frames:
        steps = [dict(method="animate", label=str(k), args=[[fr.name], dict(
            mode="immediate", frame=dict(duration=0, redraw=True), transition=dict(duration=0))])
            for k, fr in enumerate(fig.frames)]
        fig.update_layout(sliders=[dict(active=0, steps=steps, x=0.0, len=1.0, y=row_y - 0.14, yanchor="top",
                                        currentvalue=dict(prefix=f"{slider_label}: "), pad=dict(t=0, b=0))])
        margin_bottom = 150
    current = fig.layout.margin.b if fig.layout.margin and fig.layout.margin.b is not None else 0
    fig.update_layout(margin=dict(b=max(int(current), margin_bottom)))
    return fig
