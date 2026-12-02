"""Sentetik ÖRNEK ölçüm dosyalarını üretir (data/examples/). Bunlar GERÇEK ölçüm değildir.

Amaç yalnızca karşılaştırma sayfasının nasıl çalıştığını göstermektir; raporda bulgu olarak kullanılamaz.
Kullanım: python scripts/generate_example_data.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # depo kökü (physics paketi için)

OUT = Path(__file__).resolve().parents[1] / "data" / "examples"
MU0 = 4e-7 * np.pi


def main() -> None:
    rng = np.random.default_rng(2027)
    OUT.mkdir(parents=True, exist_ok=True)

    v = np.arange(1.0, 10.0, 1.0)                      # Ohm: nominal 100 Ω, gerçek ≈ 98,5 Ω
    i = v / 98.5 * (1 + rng.normal(0, 0.012, v.size))
    pd.DataFrame({"V_V": v, "I_A": i.round(5), "u_I_A": 0.0004}).to_csv(OUT / "ornek_sentetik_ohm.csv", index=False)

    t = np.arange(2.0, 42.0, 4.0)                      # RC: R=100 kΩ, C=100 µF ⇒ τ≈10 s, V0=9 V (gerçek τ≈10,4 s)
    vc = 9.0 * (1 - np.exp(-t / 10.4)) + rng.normal(0, 0.06, t.size)
    pd.DataFrame({"t_s": t, "V_V": vc.round(3), "u_V_V": 0.1}).to_csv(OUT / "ornek_sentetik_rc.csv", index=False)

    cur = np.array([0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8])  # Solenoid: N=200, L=10 cm; Dünya alanı ≈ 0,045 mT
    b = MU0 * 200 / 0.10 * cur * 1e3 * 0.97 + 0.045 + rng.normal(0, 0.012, cur.size)
    pd.DataFrame({"I_A": cur, "B_mT": b.round(4), "u_B_mT": 0.02}).to_csv(OUT / "ornek_sentetik_solenoid.csv", index=False)

    ic = np.array([0.5, 1.0, 1.5, 2.0, 2.5])           # Pusula: d=3 cm, B_yatay ≈ 27 µT (sayfa varsayılanı 27,2 µT)
    bw = MU0 * ic / (2 * np.pi * 0.03) * 1e6
    th = np.degrees(np.arctan(bw / 27.0)) + rng.normal(0, 0.3, ic.size)
    pd.DataFrame({"I_A": ic, "theta_deg": th.round(1), "u_theta_deg": 1.0}).to_csv(OUT / "ornek_sentetik_pusula.csv", index=False)
    _extra(rng)


def _extra(rng) -> None:
    from physics.magnetism_10 import earth_field

    tm = np.arange(1.0, 13.0, 1.0)                    # RL: V=9 V, R=47 Ω, nominal L=100 mH (gerçek ≈ 104 mH)
    i_ma = 9 / 47 * 1e3 * (1 - np.exp(-tm * 1e-3 * 47 / 0.104)) * (1 + rng.normal(0, 0.012, tm.size))
    pd.DataFrame({"t_ms": tm, "I_mA": i_ma.round(2), "u_I_mA": 3.0}).to_csv(OUT / "ornek_sentetik_rl.csv", index=False)

    ts = np.arange(0.2, 6.2, 0.2)                     # Pusula salınımı: I=5 A, d=3 cm, B_yatay=27,2 µT, f=1 Hz, ζ=0,12
    bw = MU0 * 5.0 / (2 * np.pi * 0.03)
    theta, _ = earth_field.compass_response(ts, bw, 27.2e-6, 0.99, 0.125)
    pd.DataFrame({"t_s": ts.round(2), "theta_deg": (theta + rng.normal(0, 0.4, ts.size)).round(1), "u_theta_deg": 1.0}).to_csv(
        OUT / "ornek_sentetik_pusula_salinim.csv", index=False)


if __name__ == "__main__":
    main()
