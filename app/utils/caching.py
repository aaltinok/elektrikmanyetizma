"""Önbellekleme yardımcıları."""
from __future__ import annotations

import json
from typing import Any

import streamlit as st

from app.config import CONTENT_DIR

# Ağır, saf (yan etkisiz) fizik/grafik hesapları için ortak dekoratör
cached_sim = st.cache_data(show_spinner=False, max_entries=64)


@st.cache_data(show_spinner=False)
def load_json(name: str) -> Any:
    """data/content altından bir JSON dosyası okur."""
    with open(CONTENT_DIR / name, encoding="utf-8") as fh:
        return json.load(fh)


@st.cache_data(show_spinner=False)
def load_section(section_id: str) -> str:
    """explanations_tr.md içinden '## <section_id>' başlıklı bölümü döndürür."""
    text = (CONTENT_DIR / "explanations_tr.md").read_text(encoding="utf-8")
    parts = text.split("\n## ")
    for part in parts:
        head, _, body = part.partition("\n")
        if head.strip().lstrip("# ").strip() == section_id:
            return body.strip()
    return ""
