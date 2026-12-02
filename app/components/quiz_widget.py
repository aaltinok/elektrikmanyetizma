"""Çoktan seçmeli test bileşeni."""
from __future__ import annotations

import streamlit as st

from app.utils.caching import load_json
from app.utils.i18n import t
from app.utils.session_state import log_event


FORMS = ("A", "B", "C")


def _id_number(question: dict) -> int:
    return int(question["id"].split("-")[1])


def load_questions(codes: list[str] | None = None, grade: int | None = None, form: str | None = None) -> list[dict]:
    """Kazanım kodlarına, sınıfa ve/veya forma göre soruları filtreler.

    Form A/B/C: her kazanımın (soru kimliği sırasıyla) 1./2./3. sorusu. Form verilmezse tümü döner.
    """
    files = ("quizzes_10.json", "quizzes_11.json")
    questions = sorted((q for f in files for q in load_json(f)), key=lambda q: (q["id"].split("-")[0], _id_number(q)))
    if grade is not None:
        questions = [q for q in questions if q["kazanim"].startswith(f"{grade}.")]
    if codes is not None:
        questions = [q for q in questions if q["kazanim"] in codes]
    if form is not None:
        position = FORMS.index(form)
        by_code: dict[str, list[dict]] = {}
        for q in questions:
            by_code.setdefault(q["kazanim"], []).append(q)
        questions = [qs[position] for qs in by_code.values() if len(qs) > position]
    return questions


def page_questions(codes: list[str], round_no: int = 0) -> list[dict]:
    """Sayfa mini testi: her kazanımdan birer soru; ``round_no`` arttıkça sıradaki sorular gelir."""
    picked = []
    for code in codes:
        pool = load_questions([code])
        if pool:
            picked.append(pool[round_no % len(pool)])
    return picked


def render_quiz(questions: list[dict], key: str, show_feedback: bool = True) -> tuple[int, int] | None:
    """Soruları form içinde gösterir; gönderilince (doğru, toplam) döndürür."""
    if not questions:
        st.info(t("quiz_empty"))
        return None
    with st.form(f"quiz_{key}"):
        picks: dict[str, str | None] = {}
        for n, q in enumerate(questions, start=1):
            st.markdown(f"**{n}. {q['soru']}**  \n:gray[{q['kazanim']}]")
            picks[q["id"]] = st.radio("Seçenekler", q["secenekler"], index=None, key=f"q_{key}_{q['id']}",
                                      label_visibility="collapsed")
        submitted = st.form_submit_button(t("quiz_submit"))
    if not submitted:
        return None
    correct = 0
    for q in questions:
        picked = picks[q["id"]]
        idx = q["secenekler"].index(picked) if picked is not None else None
        ok = idx == q["dogru"]
        correct += ok
        log_event("test", q["id"], q["kazanim"], idx, ok)
        if show_feedback:
            with st.container(border=True):
                st.markdown(f"{'✅' if ok else '❌'} **{q['soru']}**")
                st.caption(f"Doğru cevap: {q['secenekler'][q['dogru']]} — {q['aciklama']}")
    st.metric("Sonuç", t("quiz_score", correct=correct, total=len(questions)))
    return correct, len(questions)
