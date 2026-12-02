"""TÜBİTAK 2204-A biçim kuralları: ad, özet uzunluğu, anahtar kelime sayısı, sentetik veri işareti."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TITLE = "Elektrik ve Manyetizma Simülasyonlarının Gerçek Deneylerle Doğrulanması"


def text(path):
    return (ROOT / path).read_text(encoding="utf-8")


def test_project_title_within_word_limit_and_consistent():
    assert len(TITLE.split()) <= 15            # kural: en çok 15 kelime (öneri ≤ 12)
    assert len(TITLE.split()) <= 12
    assert TITLE in text("docs/tubitak_raporu/proje_kunyesi.md")
    assert TITLE in text("README.md")
    assert "Streamlit" not in TITLE and "Claude" not in TITLE   # marka/ürün adı öne çıkarılmaz


def test_abstract_length_between_150_and_250_words():
    body = text("docs/tubitak_raporu/ozet.md").split("> **[..]")[0].replace("# Özet", "")
    assert 150 <= len(body.split()) <= 250


def test_keywords_at_most_five():
    row = next(line for line in text("docs/tubitak_raporu/proje_kunyesi.md").splitlines() if "Anahtar kelimeler" in line)
    assert len([k for k in row.split("|")[2].split(",") if k.strip()]) <= 5


def test_results_are_not_fabricated():
    findings = text("docs/tubitak_raporu/bulgular.md")
    assert "henüz yapılmadı" in findings and not re.search(r"MAPE[^\n]*%\s*\d", findings)
    assert "SENTETİK" in text("data/examples/README.md")


def test_ai_disclosure_and_compliance_docs_exist():
    assert "Claude" in text("docs/etik/yapay_zeka_kullanim_beyani.md")
    report = text("docs/tubitak_uygunluk_raporu.md")
    assert "4 Ocak 2027" in report and "ÜYZ" in report and "15 kelime" in report
    assert "Yapay zekâ kullanım beyanı" in text("README.md")
