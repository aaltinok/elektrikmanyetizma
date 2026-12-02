"""Ortak girdi doğrulama yardımcıları."""
from __future__ import annotations

import numpy as np


def require_positive(name: str, value):
    """Değer(ler) kesin pozitif değilse ValueError fırlatır."""
    if np.any(np.asarray(value) <= 0):
        raise ValueError(f"{name} pozitif olmalıdır.")
    return value


def require_non_negative(name: str, value):
    """Değer(ler) negatif ise ValueError fırlatır."""
    if np.any(np.asarray(value) < 0):
        raise ValueError(f"{name} negatif olamaz.")
    return value


def require_nonzero(name: str, value, message: str | None = None):
    """Değer(ler) sıfır ise ValueError fırlatır."""
    if np.any(np.asarray(value) == 0):
        raise ValueError(message or f"{name} sıfır olamaz.")
    return value
