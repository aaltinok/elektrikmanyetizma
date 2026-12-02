"""Değerlendirme: kavram testi, ön/son test kaydı ve veri dışa aktarma"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import streamlit as st  # noqa: E402

from app.components.page import footer, setup_page  # noqa: E402
from app.components.quiz_widget import load_questions, render_quiz  # noqa: E402
from app.utils.session_state import events_frame, export_csv  # noqa: E402

setup_page("Değerlendirme", "📝")
st.title("📝 Değerlendirme")
phase = st.session_state["phase"]
formal = phase != "Serbest kullanım"

if formal and not st.session_state["participant"]:
    st.warning("Ön/son test için sol menüden takma ad veya numara (katılımcı kodu) girin; gerçek ad yazmayın.")
st.caption(f"Aşama: **{phase}**" + (" — resmî testte doğru cevaplar gösterilmez." if formal else ""))

grade = st.radio("Sınıf düzeyi", ["Tümü", "10. sınıf", "11. sınıf"], horizontal=True, key="ev_grade")
level = None if grade == "Tümü" else int(grade.split(".")[0])
form_choice = st.selectbox("Test formu", ["Form A", "Form B", "Form C", "Tüm soru havuzu"], key="ev_form",
                           help="Her form, her kazanımdan bir soru içerir. Ön ve son testte aynı formu "
                                "kullanmak ya da paralel formların denkliğini önceden sınamak gerekir.")
form = None if form_choice.startswith("Tüm") else form_choice[-1]
questions = load_questions(grade=level, form=form)
st.write(f"{len(questions)} soru")
result = render_quiz(questions, key=f"eval_{phase}_{grade}_{form_choice}", show_feedback=not formal)
if result and formal:
    st.success("Cevapların kaydedildi. Teşekkürler!")

st.divider()
st.subheader("Oturum verisi")
frame = events_frame()
if frame.empty:
    st.info("Henüz kayıtlı tahmin veya test yanıtı yok.")
else:
    tests = frame[frame["tur"] == "test"]
    if not tests.empty:
        by_outcome = tests.groupby("kazanim")["dogru"].agg(["sum", "count"]).rename(
            columns={"sum": "doğru", "count": "soru"})
        by_outcome["başarı (%)"] = (100 * by_outcome["doğru"] / by_outcome["soru"]).round(0)
        st.dataframe(by_outcome, width="stretch")
    st.dataframe(frame, width="stretch")
    st.download_button("⬇️ CSV olarak indir", export_csv(), file_name="oturum_verisi.csv", mime="text/csv")
    st.caption("Veriler yalnızca bu tarayıcı oturumunda tutulur; sunucuya kaydedilmez. İndirdiğiniz dosyada "
               "yalnızca takma ad, aşama, soru kimliği ve cevap bulunur.")
footer()
