"""Giriş noktası: streamlit run app/main.py"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st  # noqa: E402

from app.components.page import setup_page  # noqa: E402
from app.components.theme import hero  # noqa: E402
from app.config import APP_SUBTITLE, APP_TITLE, PAGE_REGISTRY  # noqa: E402
from app.utils.caching import load_json  # noqa: E402


def home() -> None:
    """Ana sayfa."""
    setup_page("Ana sayfa", "⚡")
    kazanimlar = load_json("kazanimlar.json")
    scenarios = load_json("scenarios.json")
    n_pages = len({k["sayfa_id"] for k in kazanimlar})
    hero(f"⚡🧲 {APP_TITLE}", APP_SUBTITLE,
         [f"{len(kazanimlar)} kazanım", f"{n_pages} konu sayfası", f"{len(scenarios)} günlük hayat senaryosu",
          "Tahmin et → Gözle → Açıkla"])

    st.markdown(
        """
    Her konuda şu döngüyü izlersin:

    1. **🎯 Tahmin et:** Ne olacağını düşün ve seçimini kaydet.
    2. **🔬 Gözle:** Simülasyonda kaydırıcıları değiştirip sonucu kendin gör; **ek deneyleri** dene.
    3. **🌍 Günlük hayat:** Şarj kablosundan defibrilatöre gerçek problemleri çöz.
    4. **💡 Açıkla:** Geri bildirimi oku, yanılgıları gözden geçir, mini testi çöz.

    Soldaki menüden ya da aşağıdaki kartlardan bir konu seç. Araştırma ayarlarında takma ad girip *Ön test* /
    *Son test* aşamasını seçebilirsin; veriler yalnızca bu oturumda tutulur ve **Değerlendirme** sayfasından indirilir.
    """
    )

    col10, col11, col_sc = st.columns(3)
    col10.metric("10. sınıf kazanımı", sum(k["sinif"] == 10 for k in kazanimlar))
    col11.metric("11. sınıf kazanımı", sum(k["sinif"] == 11 for k in kazanimlar))
    col_sc.metric("Senaryo sorusu", sum(len(s["sorular"]) for s in scenarios))

    for grade in (10, 11):
        st.subheader(f"{grade}. sınıf")
        entries = [e for e in PAGE_REGISTRY if e[5] == f"{grade}. sınıf"]
        cols = st.columns(3)
        for n, (file, pid, title, icon, _url, _section) in enumerate(entries):
            codes = [k["kod"] for k in kazanimlar if k["sayfa_id"] == pid]
            with cols[n % 3].container(border=True):
                st.page_link(f"pages/{file}", label=title, icon=icon)
                st.caption(f"{codes[0]} … {codes[-1]}" if len(codes) > 1 else codes[0])
    st.subheader("Araştırma")
    for file, _pid, title, icon, _url, section in PAGE_REGISTRY:
        if section == "Araştırma":
            st.page_link(f"pages/{file}", label=title, icon=icon)
    st.caption("Bu uygulama bir TÜBİTAK 2204-A proje çalışması kapsamında geliştirilmiştir.")


def build_navigation() -> st.navigation:
    """Türkçe başlıklı, bölümlere ayrılmış gezinme menüsü."""
    sections: dict[str, list] = {"": [st.Page(home, title="Ana sayfa", icon="🏠", default=True)]}
    for file, _pid, title, icon, url_path, section in PAGE_REGISTRY:
        sections.setdefault(section, []).append(st.Page(f"pages/{file}", title=title, icon=icon, url_path=url_path))
    return st.navigation(sections, expanded=True)


build_navigation().run()
