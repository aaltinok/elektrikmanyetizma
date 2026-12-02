"""Tüm sayfalarda ortak sayfa kurulumu, başlık ve kenar çubuğu."""
from __future__ import annotations

import streamlit as st

from app.components.feedback_box import misconceptions_for, predictions_for
from app.components.kazanim_etiketi import kazanim_etiketi
from app.components.quiz_widget import page_questions, render_quiz
from app.components.scenario_widget import scenarios_for
from app.components.theme import apply_theme
from app.config import APP_TITLE, PHASES
from app.utils.caching import load_section
from app.utils.i18n import t
from app.utils.session_state import init_state, prediction_stats, scenario_stats


def setup_page(title: str, icon: str) -> None:
    """set_page_config (ilk Streamlit çağrısı), oturum durumu ve kenar çubuğu."""
    st.set_page_config(page_title=f"{title} · {APP_TITLE}", page_icon=icon, layout="wide")
    init_state()
    apply_theme()
    with st.sidebar:
        st.subheader("Araştırma ayarları")
        st.session_state["participant"] = st.text_input(t("participant"), value=st.session_state["participant"],
                                                        max_chars=24, help="Gerçek ad yazmayın; takma ad veya numara kullanın.")
        st.session_state["phase"] = st.radio(t("phase"), PHASES, index=PHASES.index(st.session_state["phase"]))
        st.subheader("Erişilebilirlik")
        st.toggle("Renk körlüğü dostu palet", key="a11y_colorblind", help="Okabe–Ito paleti (Plotly grafikleri).")
        st.toggle("Hareketi azalt", key="a11y_reduce_motion", help="Animasyonlar durağan gösterilir.")
        st.toggle("Grafik açıklamalarını göster", key="a11y_describe", help="Her grafiğin altında metin açıklaması.")
        made, ok = prediction_stats()
        st.divider()
        st.caption(t("sidebar_progress"))
        st.write(t("predictions_made", n=made))
        st.write(t("predictions_ok", n=ok))
        s_made, s_ok = scenario_stats()
        st.write(f"Senaryo soruları: {s_ok} / {s_made} doğru")


def header(title: str, codes: list[str], icon: str = "") -> None:
    """Sayfa başlığı ve kazanım rozetleri."""
    st.title(f"{icon} {title}".strip())
    kazanim_etiketi(codes)


def standard_tabs(page_id: str, codes: list[str]):
    """Ortak sekmeleri (Tahmin, Günlük hayat, Kavramlar, Test) doldurur ve ilk sekmeyi döndürür.

    Dönen sekme, sayfaya özgü 'Keşfet' içeriği için kullanılır; diğer üç sekme burada doldurulur.
    """
    tab_explore, tab_predict, tab_scenario, tab_concepts, tab_quiz = st.tabs(
        [t("tab_explore"), t("tab_predict"), t("tab_scenario"), t("tab_concepts"), t("tab_quiz")])
    with tab_predict:
        predictions_for(page_id)
    with tab_scenario:
        scenarios_for(page_id)
    with tab_concepts:
        summary = load_section(page_id)
        if summary:
            st.markdown(summary)
        st.subheader("Sık görülen kavram yanılgıları")
        misconceptions_for(codes)
    with tab_quiz:
        round_no = st.session_state.setdefault(f"quiz_round_{page_id}", 0)
        render_quiz(page_questions(codes, round_no), key=f"{page_id}_{round_no}")
        if st.button("🔄 Farklı sorular getir", key=f"quiz_more_{page_id}"):
            st.session_state[f"quiz_round_{page_id}"] = round_no + 1
            st.rerun()
    return tab_explore


def footer() -> None:
    """Sayfa altı notu."""
    st.divider()
    st.caption(t("footer"))
