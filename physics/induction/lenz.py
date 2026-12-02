"""Lenz Yasası — 11.2.4.7"""
from __future__ import annotations

DISARI = "dışarı"
ICERI = "içeri"
ARTIYOR = "artıyor"
AZALIYOR = "azalıyor"
SAAT_YONU = "saat yönü"
SAAT_TERSI = "saat yönünün tersi"


def induced_field_direction(b_direction: str, flux_trend: str) -> str:
    """Halkada oluşan indüksiyon alanının yönü (sayfaya göre).

    Lenz: indüksiyon alanı, akı değişimine karşı koyar.
    """
    if b_direction not in (DISARI, ICERI) or flux_trend not in (ARTIYOR, AZALIYOR):
        raise ValueError("Geçersiz yön veya akı eğilimi.")
    same = flux_trend == AZALIYOR  # azalıyorsa aynı yönde alan üretir
    if same:
        return b_direction
    return ICERI if b_direction == DISARI else DISARI


def induced_current_sense(b_direction: str, flux_trend: str) -> str:
    """İndüksiyon akımının halkadaki dönüş yönü (sağ el kuralı)."""
    field = induced_field_direction(b_direction, flux_trend)
    return SAAT_TERSI if field == DISARI else SAAT_YONU
