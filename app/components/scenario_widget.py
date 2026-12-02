"""Günlük hayat problem senaryoları: hikâye + sayısal sorular + adım adım çözüm."""
from __future__ import annotations

import streamlit as st

from app.utils.caching import load_json
from app.utils.session_state import log_event


def is_correct(answer: float, expected: float, tolerance: float) -> bool:
    """Bağıl toleransla (varsayılan %3) sayısal cevap denetimi."""
    return abs(answer - expected) <= tolerance * abs(expected)


def _question(scenario: dict, n: int, q: dict) -> None:
    key = f"{scenario['id']}_{n}"
    results: dict = st.session_state["answered_scenarios"]
    st.markdown(f"**{n + 1}) {q['soru']}**")
    col_in, col_btn = st.columns([3, 1])
    unit = f" ({q['birim']})" if q["birim"] else ""
    value = col_in.number_input(f"Cevabın{unit}", value=None, format="%g", key=f"scn_in_{key}",
                                placeholder="Bir sayı gir", label_visibility="collapsed")
    col_btn.write("")
    if col_btn.button("Kontrol et", key=f"scn_btn_{key}"):
        if value is None:
            st.info("Önce cevabını yaz, sonra kontrol et.")
        else:
            ok = is_correct(float(value), q["cevap"], q["tolerans"])
            prev = results.get(key, {"ok": False, "tries": 0})
            results[key] = {"ok": ok or prev["ok"], "tries": prev["tries"] + 1}
            log_event("senaryo", key, scenario["kazanim"][0], None, ok)
            st.rerun()    # kenar çubuğundaki ilerleme sayacı hemen güncellensin
    state = results.get(key)
    if q.get("ipucu"):
        with st.expander("💡 İpucu"):
            st.write(q["ipucu"])
    if state is None:
        return
    if state["ok"]:
        st.success(f"Doğru! Cevap ≈ {q['cevap']:g} {q['birim']}".strip())
        st.markdown(f"**Çözüm:** {q['cozum']}")
    else:
        st.warning("Tam değil — ipucuna bakıp tekrar dene.")
        if state["tries"] >= 2:
            with st.expander("Çözümü göster"):
                st.markdown(f"{q['cozum']}  \n**Cevap:** ≈ {q['cevap']:g} {q['birim']}".strip())


def scenarios_for(page_id: str) -> None:
    """Sayfaya ait senaryoları çizer."""
    items = [s for s in load_json("scenarios.json") if s["sayfa"] == page_id]
    if not items:
        st.info("Bu konu için henüz senaryo yok.")
        return
    st.caption("Gerçek yaşamdan problemler: verileri oku, hesapla, sonucu kontrol et. Cevaplarda yaklaşık %3 hata payı kabul edilir.")
    for s in items:
        with st.container(border=True):
            st.subheader(f"{s['ikon']} {s['baslik']}")
            st.markdown(" ".join(f":blue-badge[{c}]" for c in s["kazanim"]))
            st.markdown(s["hikaye"])
            st.markdown("**Veriler**\n" + "\n".join(f"- {v}" for v in s["veriler"]))
            for n, q in enumerate(s["sorular"]):
                _question(s, n, q)
                if n < len(s["sorular"]) - 1:
                    st.divider()
