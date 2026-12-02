"""Eğitim içeriğinin (JSON/MD) bütünlük testleri."""
import json
import re
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "data" / "content"


def load(name):
    return json.loads((CONTENT / name).read_text(encoding="utf-8"))


KAZ = load("kazanimlar.json")
CODES = {k["kod"] for k in KAZ}


def test_outcome_counts():
    assert sum(k["sinif"] == 10 for k in KAZ) == 9
    assert sum(k["sinif"] == 11 for k in KAZ) == 27
    assert len(CODES) == len(KAZ) == 36


def test_every_outcome_maps_to_existing_files():
    for k in KAZ:
        assert (ROOT / k["sayfa"]).is_file(), k["sayfa"]
        for mod in k["modul"].split(","):
            assert (ROOT / mod.strip()).is_file(), mod


def test_every_physics_module_is_mapped():
    mapped = {m.strip() for k in KAZ for m in k["modul"].split(",")}
    on_disk = {str(p.relative_to(ROOT)) for p in (ROOT / "physics").rglob("*.py")
               if p.name not in ("__init__.py", "constants.py", "utils.py", "measurement.py")}  # ortak/araç modülleri
    assert on_disk == mapped


MIN_QUESTIONS_PER_OUTCOME = 3


def test_every_outcome_has_enough_quiz_questions():
    counts = Counter(q["kazanim"] for f in ("quizzes_10.json", "quizzes_11.json") for q in load(f))
    short = {c: counts[c] for c in CODES if counts[c] < MIN_QUESTIONS_PER_OUTCOME}
    assert not short, short


def test_forms_cover_each_outcome_once():
    from app.components.quiz_widget import FORMS, load_questions
    for form in FORMS:
        qs = load_questions(form=form)
        assert len(qs) == len(CODES) == len({q["kazanim"] for q in qs})
    # formlar birbirinden farklı sorular içerir
    ids = [q["id"] for form in FORMS for q in load_questions(form=form)]
    assert len(ids) == len(set(ids))


@pytest.mark.parametrize("name", ["quizzes_10.json", "quizzes_11.json", "predictions.json"])
def test_question_format(name):
    items = load(name)
    ids = [q["id"] for q in items]
    assert len(ids) == len(set(ids))
    for q in items:
        assert q["kazanim"] in CODES
        assert 2 <= len(q["secenekler"]) <= 4 and len(set(q["secenekler"])) == len(q["secenekler"])
        assert 0 <= q["dogru"] < len(q["secenekler"])
        assert q["aciklama"].strip()


def test_quiz_grades_match_files():
    assert all(q["kazanim"].startswith("10.") for q in load("quizzes_10.json"))
    assert all(q["kazanim"].startswith("11.") for q in load("quizzes_11.json"))


def test_answer_positions_are_balanced():
    answers = Counter(q["dogru"] for f in ("quizzes_10.json", "quizzes_11.json") for q in load(f))
    assert set(answers) == {0, 1, 2, 3}
    assert max(answers.values()) < 0.45 * sum(answers.values())


def test_every_page_has_predictions_and_explanation():
    pages = {k["sayfa_id"] for k in KAZ}
    assert pages == {p["sayfa"] for p in load("predictions.json")}
    md = (CONTENT / "explanations_tr.md").read_text(encoding="utf-8")
    headings = set(re.findall(r"^## (\w+)$", md, flags=re.M))
    assert pages <= headings


def test_misconceptions_and_glossary():
    for m in load("misconceptions.json"):
        assert set(m["kazanimlar"]) <= CODES
    terms = [g["terim"] for g in load("glossary.json")]
    assert len(terms) == len(set(terms)) and all(g["tanim"] for g in load("glossary.json"))
