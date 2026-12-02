"""Tarayıcıda çalışan etkileşimli laboratuvarlar (sürüklenebilir mıknatıs ve yükler)."""
from __future__ import annotations

import json
from collections.abc import Sequence

import streamlit.components.v1 as components

from app.config import ROOT_DIR

STATIC = ROOT_DIR / "app" / "static"


def _read(name: str) -> str:
    return (STATIC / name).read_text(encoding="utf-8")


def _render(template: str, **tokens: str) -> str:
    html = _read(template).replace("__PHYS__", _read("physics.js"))
    for key, value in tokens.items():
        html = html.replace(f"__{key}__", value)
    return html


def magnet_lab_html(turns: int, moment: float, loop_radius: float) -> str:
    """Sürüklenebilir mıknatıs–halka laboratuvarı (SI: moment A·m², yarıçap m)."""
    if turns <= 0 or moment <= 0 or loop_radius <= 0:
        raise ValueError("Sarım sayısı, moment ve yarıçap pozitif olmalıdır.")
    return _render("magnet_lab.html", N=str(int(turns)), M=repr(float(moment)), A=repr(float(loop_radius)))


def charge_lab_html(charges: Sequence[tuple[float, float, float]]) -> str:
    """Sürüklenebilir yük laboratuvarı; charges: (q [µC], x [m], y [m])."""
    payload = json.dumps([{"q": q, "x": x, "y": y} for q, x, y in charges])
    return _render("charge_lab.html", CHARGES=payload)


def show_magnet_lab(turns: int, moment: float, loop_radius: float) -> None:
    components.html(magnet_lab_html(turns, moment, loop_radius), height=640)


def show_charge_lab(charges: Sequence[tuple[float, float, float]]) -> None:
    components.html(charge_lab_html(charges), height=620)
