"""Kullanıcının yüklediği ölçüm CSV dosyalarını okuma ve doğrulama."""
from __future__ import annotations

import io

import pandas as pd

MIN_ROWS = 3


def parse_measurements(source, required: list[str], optional: list[str] | None = None) -> pd.DataFrame:
    """CSV'yi okur; gerekli sütunları, sayısal değerleri ve en az 3 satırı denetler.

    ``source``: metin, bayt ya da dosya benzeri nesne. Ondalık ayraç olarak nokta ve virgül kabul edilir.
    Hata durumunda Türkçe mesajlı ValueError fırlatır.
    """
    if isinstance(source, bytes):
        source = source.decode("utf-8-sig")
    if isinstance(source, str):
        source = io.StringIO(source)
    try:
        df = pd.read_csv(source, sep=None, engine="python", decimal=",") if _is_semicolon_csv(source) \
            else pd.read_csv(source)
    except (pd.errors.ParserError, pd.errors.EmptyDataError) as err:
        raise ValueError(f"CSV okunamadı: {err}") from err
    df.columns = [str(c).strip() for c in df.columns]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError("Eksik sütun(lar): " + ", ".join(missing) + f". Beklenen sütunlar: {', '.join(required)}")
    keep = required + [c for c in (optional or []) if c in df.columns]
    df = df[keep].copy()
    for col in keep:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    if df[required].isna().any().any():
        raise ValueError("Gerekli sütunlarda sayısal olmayan veya boş değerler var.")
    if len(df) < MIN_ROWS:
        raise ValueError(f"En az {MIN_ROWS} ölçüm satırı gerekir (bulunan: {len(df)}).")
    return df.reset_index(drop=True)


def _is_semicolon_csv(source) -> bool:
    """Noktalı virgülle ayrılmış (Excel/TR yerel ayarı) dosyaları algılar."""
    pos = source.tell()
    head = source.readline()
    source.seek(pos)
    return ";" in head
