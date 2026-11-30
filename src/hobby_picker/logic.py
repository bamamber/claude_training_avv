"""Questions, scoring and top-3 selection, independent of the GUI."""

from __future__ import annotations

import csv
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Any

DEFAULT_CSV = Path(__file__).with_name("hobbies.csv")

ANY = "maakt niet uit"
LEVELS = ("makkelijk", "gemiddeld", "moeilijk")
COSTS = ("geen", "laag", "middel", "hoog")
TIMES = ("kort", "gemiddeld", "lang")
CATEGORIES = (
    "creatief",
    "muziek en podium",
    "sport en beweging",
    "natuur",
    "spel en puzzel",
    "eten en drinken",
    "techniek",
    "verzamelen",
    "overig",
)


@dataclass(frozen=True)
class Question:
    key: str  # column name in hobbies.csv
    text: str
    options: tuple[str, ...]


QUESTIONS = (
    Question("instapniveau", "Hoe moeilijk mag het beginnen zijn?", LEVELS),
    Question("sport", "Wil je een sport beoefenen?", ("ja", "nee", ANY)),
    Question("binnen_buiten", "Wil je binnen of buiten hobbyen?", ("binnen", "buiten", "beiden")),
    Question(
        "activiteitsniveau", "Hoe actief wil je zijn?", ("inactief", "licht actief", "actief")
    ),
    Question("kosten", "Wat is je maximale budget?", COSTS),
    Question("groep_alleen", "Wil je alleen of in een groep hobbyen?", ("alleen", "groep", ANY)),
    Question("categorie", "Waar word je blij van?", CATEGORIES),
    Question(
        "tijdsinvestering",
        "Hoeveel tijd wil je per keer kwijt zijn? "
        "(kort: tot een half uur, gemiddeld: 1 tot 2 uur, lang: een halve dag of meer)",
        TIMES,
    ),
    Question(
        "locatie",
        "Wil je het thuis doen, of ga je er graag voor op pad?",
        ("thuis", "op locatie", ANY),
    ),
    Question("weerafhankelijk", "Mag het weer je plannen bepalen?", ("ja", "nee", ANY)),
    Question(
        "resultaat",
        "Wil je iets tastbaars overhouden, zoals een product of een kunstwerk?",
        ("ja", "nee", ANY),
    ),
    Question("doel", "Wil je ontspannen of jezelf uitdagen?", ("ontspannen", "uitdagen")),
    Question(
        "digitaal",
        "Heb je zin in iets met een scherm of liever analoog?",
        ("digitaal", "analoog", ANY),
    ),
)

MAX_SCORE = len(QUESTIONS)

# Ordinal questions: a hobby at or below the chosen level also fits.
_ORDINAL = {"instapniveau": LEVELS, "kosten": COSTS, "tijdsinvestering": TIMES}
# A hobby valued "beiden" fits every answer for these questions.
_FLEXIBLE = {"binnen_buiten", "locatie", "digitaal"}


def load_hobbies(path: str | Path = DEFAULT_CSV) -> list[dict[str, str]]:
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def matches(key: str, hobby_value: str, answer: str) -> bool:
    """True when a hobby's value fits the answer given for the question `key`."""
    if answer == ANY:
        return True
    if key in _ORDINAL:
        order = _ORDINAL[key]
        return order.index(hobby_value) <= order.index(answer)
    if key in _FLEXIBLE:
        return "beiden" in (hobby_value, answer) or hobby_value == answer
    return hobby_value == answer


def score(hobby: dict[str, str], answers: dict[str, str]) -> int:
    """One point per question where the hobby fits the answer."""
    return sum(matches(q.key, hobby[q.key], answers[q.key]) for q in QUESTIONS)


def top_n(
    hobbies: list[dict[str, str]],
    answers: dict[str, str],
    n: int = 3,
    rng: Any = None,
) -> list[tuple[dict[str, str], int]]:
    """Best `n` hobbies as (hobby, score); ties are broken randomly."""
    rng = rng or random
    shuffled = list(hobbies)
    rng.shuffle(shuffled)
    scored = [(h, score(h, answers)) for h in shuffled]
    scored.sort(key=lambda item: item[1], reverse=True)  # stable: keeps the shuffled order
    return scored[:n]
