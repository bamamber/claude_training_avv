import random

import pytest

from hobby_picker.logic import ANY, MAX_SCORE, QUESTIONS, load_hobbies, matches, score, top_n

# A hobby that fits none of ANSWERS (every question mismatches).
WORST = {
    "hobby": "Worst",
    "instapniveau": "moeilijk",
    "sport": "nee",
    "binnen_buiten": "binnen",
    "activiteitsniveau": "inactief",
    "kosten": "hoog",
    "groep_alleen": "alleen",
    "categorie": "creatief",
    "tijdsinvestering": "lang",
    "locatie": "thuis",
    "weerafhankelijk": "nee",
    "resultaat": "ja",
    "doel": "ontspannen",
    "digitaal": "digitaal",
    "benodigdheden": "",
}

ANSWERS = {
    "instapniveau": "gemiddeld",
    "sport": "ja",
    "binnen_buiten": "buiten",
    "activiteitsniveau": "actief",
    "kosten": "middel",
    "groep_alleen": "groep",
    "categorie": "sport en beweging",
    "tijdsinvestering": "gemiddeld",
    "locatie": "op locatie",
    "weerafhankelijk": "ja",
    "resultaat": "nee",
    "doel": "uitdagen",
    "digitaal": "analoog",
}

# A hobby that fits every answer in ANSWERS.
PERFECT = {**WORST, "hobby": "Perfect", **{k: v for k, v in ANSWERS.items()}}


def _hobby(name, **overrides):
    return {**WORST, "hobby": name, **overrides}


def test_answers_cover_every_question():
    assert set(ANSWERS) == {q.key for q in QUESTIONS}


def test_bundled_csv_loads_and_has_all_question_columns():
    hobbies = load_hobbies()
    assert len(hobbies) == 100
    for q in QUESTIONS:
        assert q.key in hobbies[0]
        assert {h[q.key] for h in hobbies} <= set(q.options) | {"beiden"}


def test_ordinal_questions_accept_easier_or_cheaper():
    assert matches("instapniveau", "makkelijk", "gemiddeld")
    assert matches("instapniveau", "gemiddeld", "gemiddeld")
    assert not matches("instapniveau", "moeilijk", "gemiddeld")
    assert matches("kosten", "geen", "laag")
    assert not matches("kosten", "hoog", "middel")


def test_tijdsinvestering_accepts_shorter_hobbies():
    assert matches("tijdsinvestering", "kort", "gemiddeld")
    assert matches("tijdsinvestering", "gemiddeld", "gemiddeld")
    assert not matches("tijdsinvestering", "lang", "gemiddeld")
    assert matches("tijdsinvestering", "lang", "lang")


@pytest.mark.parametrize(
    "key, own, other",
    [
        ("binnen_buiten", "binnen", "buiten"),
        ("locatie", "thuis", "op locatie"),
        ("digitaal", "digitaal", "analoog"),
    ],
)
def test_beiden_fits_everything_for_flexible_questions(key, own, other):
    assert matches(key, "beiden", own)
    assert matches(key, "beiden", other)
    assert matches(key, own, own)
    assert not matches(key, own, other)


def test_binnen_buiten_answer_beiden_fits_everything():
    assert matches("binnen_buiten", "buiten", "beiden")


def test_any_answer_always_matches():
    assert matches("sport", "ja", ANY)
    assert matches("groep_alleen", "alleen", ANY)
    assert matches("locatie", "thuis", ANY)
    assert matches("tijdsinvestering", "lang", ANY)


def test_exact_questions():
    assert matches("activiteitsniveau", "actief", "actief")
    assert not matches("activiteitsniveau", "licht actief", "actief")
    assert matches("categorie", "natuur", "natuur")
    assert not matches("categorie", "natuur", "creatief")
    assert matches("doel", "uitdagen", "uitdagen")
    assert not matches("doel", "ontspannen", "uitdagen")
    assert matches("weerafhankelijk", "ja", "ja")
    assert not matches("weerafhankelijk", "nee", "ja")
    assert matches("resultaat", "ja", "ja")
    assert not matches("resultaat", "nee", "ja")


def test_score_perfect_and_zero():
    assert score(PERFECT, ANSWERS) == MAX_SCORE
    assert score(WORST, ANSWERS) == 0


def test_max_score_equals_number_of_questions():
    assert MAX_SCORE == len(QUESTIONS) == 13


def test_top_n_orders_by_score_and_returns_three():
    partial = _hobby("Partial", sport="ja", binnen_buiten="buiten")
    others = [_hobby(f"Other{i}") for i in range(5)]
    result = top_n([*others, partial, PERFECT], ANSWERS)
    assert len(result) == 3
    assert [h["hobby"] for h, _ in result[:2]] == ["Perfect", "Partial"]
    assert result[0][1] == MAX_SCORE
    assert result[0][1] > result[1][1] > result[2][1]


def test_ties_are_broken_randomly():
    hobbies = [_hobby(f"H{i}") for i in range(10)]
    picks = {
        tuple(h["hobby"] for h, _ in top_n(hobbies, ANSWERS, rng=random.Random(seed)))
        for seed in range(20)
    }
    assert len(picks) > 1


def test_top_n_is_reproducible_with_seed():
    hobbies = [_hobby(f"H{i}") for i in range(10)]
    a = top_n(hobbies, ANSWERS, rng=random.Random(1))
    b = top_n(hobbies, ANSWERS, rng=random.Random(1))
    assert a == b


def test_top_n_does_not_mutate_input():
    hobbies = [_hobby(f"H{i}") for i in range(10)]
    names = [h["hobby"] for h in hobbies]
    top_n(hobbies, ANSWERS)
    assert [h["hobby"] for h in hobbies] == names


@pytest.mark.parametrize("q", QUESTIONS)
def test_every_question_has_options(q):
    assert q.text and len(q.options) >= 2
