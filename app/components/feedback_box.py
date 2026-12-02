"""Tahmin et–gözle–açıkla (TGA) ve yanılgı geri bildirimi."""
from __future__ import annotations

import streamlit as st

from app.utils.caching import load_json
from app.utils.i18n import t
from app.utils.session_state import log_event


def predict_observe(item: dict) -> bool | None:
    """Tek bir tahmin sorusu. Cevaplandıysa doğru/yanlış, değilse None döndürür."""
    qid = item["id"]
    answered: dict = st.session_state["answered_predictions"]
    st.markdown(f"**{item['soru']}**")
    choice = st.radio(t("predict_choose"), item["secenekler"], index=None, key=f"pred_{qid}",
                      disabled=qid in answered, label_visibility="collapsed")
    if qid not in answered:
        if st.button(t("predict_submit"), key=f"pred_btn_{qid}", disabled=choice is None):
            picked = item["secenekler"].index(choice)
            ok = picked == item["dogru"]
            answered[qid] = ok
            log_event("tahmin", qid, item["kazanim"], picked, ok)
            st.rerun()
        return None
    ok = answered[qid]
    (st.success if ok else st.warning)(t("predict_correct") if ok else t("predict_wrong"))
    if item.get("ipucu"):
        st.info(f"🔍 **{t('observe_hint')}:** {item['ipucu']}")
    st.markdown(f"**{t('predict_why')}** {item['aciklama']}")
    return ok


def predictions_for(page_id: str) -> None:
    """Sayfaya ait tüm tahmin sorularını sırayla gösterir."""
    items = [p for p in load_json("predictions.json") if p["sayfa"] == page_id]
    if not items:
        st.info(t("quiz_empty"))
        return
    st.caption(t("predict_intro"))
    for k, item in enumerate(items):
        with st.container(border=True):
            predict_observe(item)
        if k < len(items) - 1:
            st.write("")


def misconceptions_for(codes: list[str]) -> None:
    """Verilen kazanım kodlarıyla ilişkili yaygın kavram yanılgılarını gösterir."""
    found = [m for m in load_json("misconceptions.json") if set(m["kazanimlar"]) & set(codes)]
    if not found:
        st.info(t("no_misconceptions"))
        return
    for m in found:
        with st.container(border=True):
            st.markdown(f"❌ **Yanılgı:** {m['yanilgi']}")
            st.markdown(f"✅ **Doğrusu:** {m['dogru']}")
            if m.get("ipucu"):
                st.caption(f"🔬 Simülasyonda dene: {m['ipucu']}")
