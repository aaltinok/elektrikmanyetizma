"""Fiziksel sabitler (SI birimleri)."""
from __future__ import annotations

import math

K = 8.9875517923e9            # Coulomb sabiti (N·m²/C²)
EPSILON_0 = 8.8541878128e-12  # Boşluğun elektriksel geçirgenliği (F/m)
MU_0 = 4e-7 * math.pi         # Boşluğun manyetik geçirgenliği (T·m/A)
E_CHARGE = 1.602176634e-19    # Elementer yük (C)
M_ELECTRON = 9.1093837015e-31  # Elektron kütlesi (kg)
M_PROTON = 1.67262192369e-27  # Proton kütlesi (kg)
AMU = 1.66053906660e-27       # Atomik kütle birimi (kg)
G = 9.81                      # Yerçekimi ivmesi (m/s²)
B_EARTH = 5.0e-5              # Dünya manyetik alanı, yaklaşık büyüklük (T)
MAINS_VOLTAGE = 220.0         # Şebeke gerilimi (V, etkin)
MAINS_FREQUENCY = 50.0        # Şebeke frekansı (Hz)
