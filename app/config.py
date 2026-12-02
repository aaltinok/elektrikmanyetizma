"""Uygulama sabitleri ve yollar."""
from __future__ import annotations

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
CONTENT_DIR = ROOT_DIR / "data" / "content"
APP_TITLE = "Elektrik ve Manyetizma Laboratuvarı"
APP_SUBTITLE = "10. ve 11. sınıf için etkileşimli Python simülasyonları"
PHASES = ("Serbest kullanım", "Ön test", "Son test")
DEFAULT_PHASE = PHASES[0]


# Gezinme menüsü ve ana sayfa kartları için tek kayıt: (dosya, sayfa_id, başlık, simge, url_yolu, bölüm)
PAGE_REGISTRY: list[tuple[str, str, str, str, str, str]] = [
    ("02_10sinif_akim_direnc.py", "akim_direnc", "Akım ve Direnç", "🔌", "akim-direnc", "10. sınıf"),
    ("03_10sinif_ohm_devreler.py", "ohm_devreler", "Ohm Yasası ve Devreler", "🔋", "ohm-devreler", "10. sınıf"),
    ("04_10sinif_guc_guvenlik.py", "guc_guvenlik", "Güç ve Güvenlik", "💡", "guc-guvenlik", "10. sınıf"),
    ("05_10sinif_manyetizma.py", "manyetizma", "Manyetizma", "🧲", "manyetizma", "10. sınıf"),
    ("06_11sinif_elektrik_kuvvet.py", "elektrik_kuvvet", "Elektrik Kuvveti ve Alan", "⚛️", "elektrik-kuvvet", "11. sınıf"),
    ("07_11sinif_potansiyel.py", "potansiyel", "Potansiyel", "📈", "potansiyel", "11. sınıf"),
    ("08_11sinif_duzgun_alan_siga.py", "duzgun_alan_siga", "Düzgün Alan ve Sığa", "🔋", "duzgun-alan-siga", "11. sınıf"),
    ("09_11sinif_manyetik_alan.py", "manyetik_alan", "Manyetik Alan Kaynakları", "🌀", "manyetik-alan", "11. sınıf"),
    ("10_11sinif_manyetik_kuvvet.py", "manyetik_kuvvet", "Manyetik Kuvvet ve Tork", "🧲", "manyetik-kuvvet", "11. sınıf"),
    ("11_11sinif_lorentz.py", "lorentz", "Lorentz Kuvveti", "🌌", "lorentz", "11. sınıf"),
    ("12_11sinif_faraday_lenz.py", "faraday_lenz", "Faraday–Lenz ve İndüksiyon", "🧲", "faraday-lenz", "11. sınıf"),
    ("13_11sinif_ac_transformer.py", "ac_transformer", "AC, RLC ve Transformatör", "〰️", "ac-transformator", "11. sınıf"),
    ("14_degerlendirme.py", "degerlendirme", "Değerlendirme", "📝", "degerlendirme", "Araştırma"),
    ("15_deney_dogrulama.py", "deney_dogrulama", "Deney Doğrulama", "🔬", "deney-dogrulama", "Araştırma"),
]
PAGE_TITLES = {pid: title for _, pid, title, *_ in PAGE_REGISTRY}
PAGE_ICONS = {pid: icon for _, pid, _, icon, *_ in PAGE_REGISTRY}
