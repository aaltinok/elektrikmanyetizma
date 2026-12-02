"""Ölçüm–simülasyon karşılaştırma ölçütleri ve basit parametre uydurma (deney doğrulama)."""
from __future__ import annotations

import numpy as np


def _pair(measured, predicted) -> tuple[np.ndarray, np.ndarray]:
    m = np.asarray(measured, dtype=float)
    p = np.asarray(predicted, dtype=float)
    if m.shape != p.shape or m.size == 0:
        raise ValueError("Ölçüm ve tahmin dizileri aynı uzunlukta ve boş olmayan olmalıdır.")
    return m, p


def rmse(measured, predicted) -> float:
    """Kök ortalama kare hata (ölçümle aynı birimde)."""
    m, p = _pair(measured, predicted)
    return float(np.sqrt(np.mean((m - p) ** 2)))


def mape(measured, predicted) -> float:
    """Ortalama mutlak bağıl hata (%). Ölçümü sıfır olan noktalar dışarıda bırakılır."""
    m, p = _pair(measured, predicted)
    mask = np.abs(m) > 1e-12
    if not mask.any():
        raise ValueError("Bağıl hata için sıfırdan farklı ölçüm gerekir.")
    return float(np.mean(np.abs((m[mask] - p[mask]) / m[mask])) * 100.0)


def r_squared(measured, predicted) -> float:
    """Belirlilik katsayısı R² = 1 − SS_res / SS_tot (ölçümler sabitse hata verir)."""
    m, p = _pair(measured, predicted)
    ss_tot = float(np.sum((m - m.mean()) ** 2))
    if ss_tot == 0:
        raise ValueError("Ölçümler sabit olduğundan R² tanımsızdır.")
    return 1.0 - float(np.sum((m - p) ** 2)) / ss_tot


def within_uncertainty_fraction(measured, predicted, uncertainty) -> float:
    """|ölçüm − tahmin| ≤ belirsizlik olan noktaların oranı (0–1)."""
    m, p = _pair(measured, predicted)
    u = np.asarray(uncertainty, dtype=float)
    if u.shape != m.shape or np.any(u < 0):
        raise ValueError("Belirsizlik dizisi ölçümle aynı uzunlukta ve negatif olmayan değerlerden oluşmalıdır.")
    return float(np.mean(np.abs(m - p) <= u))


def compare(measured, predicted, uncertainty=None) -> dict:
    """Tüm uyum ölçütlerini tek sözlükte toplar."""
    m, p = _pair(measured, predicted)
    result = {"n": int(m.size), "rmse": rmse(m, p), "mape_percent": mape(m, p),
              "max_abs_error": float(np.max(np.abs(m - p))), "r2": r_squared(m, p)}
    if uncertainty is not None:
        result["within_uncertainty"] = within_uncertainty_fraction(m, p, uncertainty)
    return result


def fit_slope_through_origin(x, y) -> float:
    """y = k·x doğrusunun en küçük kareler eğimi: k = Σxy / Σx²."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    if x.shape != y.shape or x.size < 2:
        raise ValueError("En az iki noktalı, aynı uzunlukta x ve y gerekir.")
    denom = float(np.sum(x**2))
    if denom == 0:
        raise ValueError("x değerlerinin tamamı sıfır olamaz.")
    return float(np.sum(x * y) / denom)


def fit_resistance(voltage, current) -> float:
    """Omik iletken için I = V/R uydurması: R (Ω)."""
    g = fit_slope_through_origin(voltage, current)
    if g <= 0:
        raise ValueError("Uydurulan iletkenlik pozitif olmalıdır.")
    return 1.0 / g


def fit_time_constant(t, v, v0: float) -> float:
    """RC yüklenmesi için V = V₀(1 − e^{−t/τ}) uydurması: ln(1 − V/V₀) = −t/τ ⇒ τ (s)."""
    t = np.asarray(t, dtype=float)
    v = np.asarray(v, dtype=float)
    if v0 <= 0:
        raise ValueError("Kaynak gerilimi pozitif olmalıdır.")
    ok = (v > 0) & (v < v0)
    if ok.sum() < 2:
        raise ValueError("Uydurma için 0 < V < V₀ koşulunu sağlayan en az iki nokta gerekir.")
    k = fit_slope_through_origin(t[ok], -np.log(1.0 - v[ok] / v0))
    if k <= 0:
        raise ValueError("Uydurulan zaman sabiti pozitif olmalıdır.")
    return 1.0 / k


def relative_difference_percent(value: float, reference: float) -> float:
    """(değer − referans)/referans × 100."""
    if reference == 0:
        raise ValueError("Referans sıfır olamaz.")
    return (value - reference) / reference * 100.0
