"""Oturum durumu ve araştırma verisi günlüğü (anonim)."""
from __future__ import annotations

from datetime import datetime

import pandas as pd
import streamlit as st

from app.config import DEFAULT_PHASE

_DEFAULTS = {"participant": "", "phase": DEFAULT_PHASE, "events": [], "answered_predictions": {}, "answered_scenarios": {}}


def init_state() -> None:
    """Eksik oturum anahtarlarını varsayılanlarla doldurur."""
    for key, value in _DEFAULTS.items():
        if key not in st.session_state:
            st.session_state[key] = value.copy() if isinstance(value, (list, dict)) else value


def log_event(kind: str, qid: str, kazanim: str, secim: int | None, dogru: bool | None) -> None:
    """Bir tahmin/test olayını günlüğe ekler (kişisel veri içermez)."""
    init_state()
    st.session_state["events"].append({
        "zaman": datetime.now().isoformat(timespec="seconds"),
        "katilimci": st.session_state["participant"] or "anonim",
        "asama": st.session_state["phase"],
        "tur": kind,
        "soru_id": qid,
        "kazanim": kazanim,
        "secim": secim,
        "dogru": dogru,
    })


def events_frame() -> pd.DataFrame:
    """Günlüğü DataFrame olarak döndürür."""
    init_state()
    return pd.DataFrame(st.session_state["events"])


def prediction_stats() -> tuple[int, int]:
    """(yapılan tahmin sayısı, doğru tahmin sayısı)."""
    answered = st.session_state.get("answered_predictions", {})
    return len(answered), sum(1 for ok in answered.values() if ok)


def scenario_stats() -> tuple[int, int]:
    """(cevaplanan senaryo sorusu sayısı, doğru çözülen sayısı)."""
    results = st.session_state.get("answered_scenarios", {})
    return len(results), sum(1 for r in results.values() if r["ok"])


def export_csv() -> bytes:
    """Günlüğü UTF-8 (BOM'lu, Excel uyumlu) CSV olarak verir."""
    return events_frame().to_csv(index=False).encode("utf-8-sig")
