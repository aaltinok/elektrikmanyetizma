"""Ölçüm–simülasyon karşılaştırma araçları ve CSV okuyucu."""
from pathlib import Path

import numpy as np
import pytest

from app.utils.measurements import parse_measurements
from physics import measurement as ms

EXAMPLES = Path(__file__).resolve().parents[1] / "data" / "examples"


def test_perfect_agreement():
    x = np.array([1.0, 2.0, 3.0, 4.0])
    stats = ms.compare(x, x)
    assert stats["rmse"] == 0 and stats["mape_percent"] == 0 and stats["r2"] == 1.0 and stats["max_abs_error"] == 0


def test_known_errors():
    m = np.array([10.0, 20.0, 40.0])
    p = np.array([11.0, 18.0, 40.0])
    assert ms.rmse(m, p) == pytest.approx(np.sqrt((1 + 4 + 0) / 3))
    assert ms.mape(m, p) == pytest.approx((10 + 10 + 0) / 3)
    assert ms.r_squared(m, p) == pytest.approx(1 - 5 / np.sum((m - m.mean()) ** 2))


def test_mape_skips_zero_measurements_and_rejects_all_zero():
    assert ms.mape([0.0, 10.0], [1.0, 11.0]) == pytest.approx(10.0)
    with pytest.raises(ValueError):
        ms.mape([0.0, 0.0], [1.0, 2.0])


def test_invalid_inputs():
    with pytest.raises(ValueError):
        ms.rmse([1, 2], [1])
    with pytest.raises(ValueError):
        ms.rmse([], [])
    with pytest.raises(ValueError):
        ms.r_squared([5, 5, 5], [5, 5, 5])


def test_within_uncertainty():
    assert ms.within_uncertainty_fraction([1, 2, 3], [1.05, 2.5, 3.0], [0.1, 0.1, 0.1]) == pytest.approx(2 / 3)
    with pytest.raises(ValueError):
        ms.within_uncertainty_fraction([1, 2], [1, 2], [0.1, -0.1])


def test_fits_recover_true_parameters():
    v = np.linspace(1, 10, 10)
    assert ms.fit_resistance(v, v / 47.0) == pytest.approx(47.0)
    t = np.linspace(1, 30, 15)
    assert ms.fit_time_constant(t, 9 * (1 - np.exp(-t / 12.0)), 9.0) == pytest.approx(12.0, rel=1e-9)
    assert ms.fit_slope_through_origin([1, 2, 3], [2, 4, 6]) == pytest.approx(2.0)
    with pytest.raises(ValueError):
        ms.fit_time_constant([1, 2], [10, 11], 9.0)       # V ≥ V0: geçerli nokta yok
    with pytest.raises(ValueError):
        ms.fit_slope_through_origin([0, 0], [1, 2])
    assert ms.relative_difference_percent(105, 100) == pytest.approx(5.0)


def test_parse_valid_and_semicolon_decimal_comma():
    ok = parse_measurements("V_V,I_A\n1,0.01\n2,0.02\n3,0.03\n", ["V_V", "I_A"], ["u_I_A"])
    assert list(ok.columns) == ["V_V", "I_A"] and len(ok) == 3
    tr = parse_measurements("V_V;I_A;u_I_A\n1;0,01;0,001\n2;0,02;0,001\n3;0,03;0,001\n", ["V_V", "I_A"], ["u_I_A"])
    assert tr["I_A"].tolist() == [0.01, 0.02, 0.03] and "u_I_A" in tr.columns
    assert len(parse_measurements(b"\xef\xbb\xbfV_V,I_A\n1,1\n2,2\n3,3\n", ["V_V", "I_A"])) == 3  # BOM'lu bayt


@pytest.mark.parametrize("text, fragment", [
    ("V_V,X\n1,2\n2,3\n3,4\n", "Eksik sütun"),
    ("V_V,I_A\n1,a\n2,3\n3,4\n", "sayısal olmayan"),
    ("V_V,I_A\n1,2\n2,3\n", "En az 3"),
    ("", "okunamadı"),
])
def test_parse_errors(text, fragment):
    with pytest.raises(ValueError, match=fragment):
        parse_measurements(text, ["V_V", "I_A"])


def test_synthetic_examples_are_clearly_marked_and_consistent():
    assert "SENTETİK" in (EXAMPLES / "README.md").read_text(encoding="utf-8")
    files = sorted(EXAMPLES.glob("ornek_sentetik_*.csv"))
    assert len(files) == 6                                  # her deney için bir dosya
    for f in files:
        assert len(parse_measurements(f.read_bytes(), list(f.read_text(encoding="utf-8").splitlines()[0].split(","))[:2])) >= 3
