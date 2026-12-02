"""Türkçe arayüz metinleri (tek yerde toplanır)."""
from __future__ import annotations

STRINGS: dict[str, str] = {
    "tab_explore": "🔬 Keşfet",
    "tab_predict": "🎯 Tahmin et",
    "tab_scenario": "🌍 Günlük hayat",
    "tab_concepts": "💡 Kavramlar",
    "tab_quiz": "📝 Mini test",
    "predict_intro": "Önce tahmin et, sonra simülasyonda gözle, en son açıkla.",
    "predict_choose": "Tahminin:",
    "predict_submit": "Tahminimi kaydet",
    "predict_correct": "Doğru tahmin! ✅",
    "predict_wrong": "Beklediğin gibi çıkmadı — simülasyonda dene. ❌",
    "predict_why": "Neden?",
    "observe_hint": "Gözlem ipucu",
    "quiz_submit": "Cevapları kontrol et",
    "quiz_score": "Sonuç: {correct} / {total}",
    "quiz_empty": "Bu bölüm için henüz soru yok.",
    "no_misconceptions": "Bu konu için kayıtlı yanılgı yok.",
    "outcome": "Kazanım",
    "participant": "Katılımcı kodu (takma ad)",
    "phase": "Uygulama aşaması",
    "sidebar_progress": "İlerleme",
    "predictions_made": "Tahmin sayısı: {n}",
    "predictions_ok": "Doğru tahmin: {n}",
    "footer": "Simülasyonlar eğitim amaçlıdır; sayısal değerler ders düzeyinde basitleştirilmiş modellerdir.",
}


def t(key: str, **kwargs) -> str:
    """Anahtarın Türkçe karşılığını döndürür; yoksa anahtarın kendisini."""
    text = STRINGS.get(key, key)
    return text.format(**kwargs) if kwargs else text
