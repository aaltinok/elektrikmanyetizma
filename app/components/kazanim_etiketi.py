"""Kazanım kodu etiketi."""
from __future__ import annotations

import streamlit as st

from app.utils.caching import load_json
from app.utils.i18n import t


def kazanim_index() -> dict[str, dict]:
    """Kod → kazanım kaydı sözlüğü."""
    return {k["kod"]: k for k in load_json("kazanimlar.json")}


def kazanim_title(code: str) -> str:
    """Kodun kısa başlığı (bilinmiyorsa kodun kendisi)."""
    return kazanim_index().get(code, {}).get("baslik", code)


def kazanim_etiketi(codes: list[str]) -> None:
    """Sayfanın kazanım kodlarını rozet olarak gösterir."""
    index = kazanim_index()
    badges = "  ".join(f":blue-badge[{c}]" for c in codes)
    st.markdown(f"**{t('outcome')}:** {badges}")
    with st.expander("Kazanım ayrıntıları"):
        for c in codes:
            st.markdown(f"- **{c}** — {index.get(c, {}).get('baslik', '')}")
