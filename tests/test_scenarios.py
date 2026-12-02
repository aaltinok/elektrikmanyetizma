"""Günlük hayat senaryoları: cevaplar fizik motoruyla yeniden hesaplanarak doğrulanır."""
import json
from pathlib import Path

import pytest

from tests.scenario_namespace import evaluate

ROOT = Path(__file__).resolve().parents[1]
SCENARIOS = json.loads((ROOT / "data/content/scenarios.json").read_text(encoding="utf-8"))
KAZ = json.loads((ROOT / "data/content/kazanimlar.json").read_text(encoding="utf-8"))
CODES = {k["kod"] for k in KAZ}
PAGES = {k["sayfa_id"] for k in KAZ}


def test_ids_are_unique_and_every_page_has_a_scenario():
    ids = [s["id"] for s in SCENARIOS]
    assert len(ids) == len(set(ids))
    assert {s["sayfa"] for s in SCENARIOS} == PAGES


def test_scenarios_reference_valid_outcomes_on_their_page():
    page_codes = {}
    for k in KAZ:
        page_codes.setdefault(k["sayfa_id"], set()).add(k["kod"])
    for s in SCENARIOS:
        assert s["kazanim"] and set(s["kazanim"]) <= CODES
        assert set(s["kazanim"]) <= page_codes[s["sayfa"]], s["id"]


def test_every_outcome_is_used_by_some_scenario_or_most_are():
    used = {c for s in SCENARIOS for c in s["kazanim"]}
    assert len(used) >= 25  # senaryolar kazanımların büyük bölümünü kapsamalı


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda s: s["id"])
def test_scenario_structure(scenario):
    assert len(scenario["hikaye"]) > 60 and scenario["veriler"]
    assert 2 <= len(scenario["sorular"]) <= 5
    for q in scenario["sorular"]:
        assert q["soru"].strip() and q["cozum"].strip()
        assert "{v}" not in q["cozum"]          # yer tutucu doldurulmuş olmalı
        assert 0 < q["tolerans"] <= 0.1
        assert q["cevap"] != 0


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda s: s["id"])
def test_scenario_answers_match_physics_engine(scenario):
    for q in scenario["sorular"]:
        value = evaluate(q["formul"], scenario["degiskenler"])
        assert value == pytest.approx(q["cevap"], rel=1e-5), q["soru"]


def test_known_hand_calculations():
    """Elle doğrulanmış birkaç değer (formül tersine mühendislik değil, bağımsız kontrol)."""
    by_id = {s["id"]: s for s in SCENARIOS}
    ans = lambda sid, n: by_id[sid]["sorular"][n]["cevap"]  # noqa: E731
    assert ans("sc-el-feneri", 0) == pytest.approx(6 / 5)                  # I = 6 V / (4+1) Ω
    assert ans("sc-ev-sarj", 0) == pytest.approx(3.7 * 8)                  # kWh
    assert ans("sc-mutfak-sigorta", 0) == pytest.approx(6000 / 220, rel=1e-5)
    assert ans("sc-defibrilator", 1) == pytest.approx(0.5 * 100e-6 * 2500**2)
    assert ans("sc-hoparlor-motor", 0) == pytest.approx(0.8 * 1.5 * 3)
    assert ans("sc-nakil-hatti", 1) == pytest.approx(160.0)                # kW
    assert ans("sc-nakil-hatti", 1) / ans("sc-nakil-hatti", 2) == pytest.approx(100, rel=1e-3)
    assert ans("sc-kablosuz-sarj", 0) == pytest.approx(3.0)
    assert ans("sc-sarj-adaptoru", 0) == pytest.approx(100.0)
    assert ans("sc-kutle-spektrometresi", 1) / ans("sc-kutle-spektrometresi", 0) == pytest.approx((14 / 12) ** 0.5, rel=1e-4)
