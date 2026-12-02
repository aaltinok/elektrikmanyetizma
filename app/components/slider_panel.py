"""Kaydırıcı kontrol paneli."""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import streamlit as st


@dataclass(frozen=True)
class Param:
    """Bir kaydırıcının tanımı."""
    key: str
    label: str
    min: float
    max: float
    default: float
    step: float | None = None
    unit: str = ""
    help: str | None = None

    @property
    def title(self) -> str:
        return f"{self.label} ({self.unit})" if self.unit else self.label


def slider_panel(params: Sequence[Param], prefix: str, columns: int = 1) -> dict[str, float]:
    """Parametreler için kaydırıcılar çizer; {anahtar: değer} sözlüğü döndürür."""
    values: dict[str, float] = {}
    cols = st.columns(columns) if columns > 1 else [st.container()]
    for k, p in enumerate(params):
        kwargs = dict(min_value=p.min, max_value=p.max, value=p.default, help=p.help, key=f"{prefix}_{p.key}")
        if p.step is not None:
            kwargs["step"] = p.step
        with cols[k % len(cols)]:
            values[p.key] = st.slider(p.title, **kwargs)
    return values
