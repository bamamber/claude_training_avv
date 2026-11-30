"""Pure rules for Doelolingo: validation, templates, planning and progress.

See docs/specs/001 (setting up a goal) and docs/specs/002 (keeping track of progress).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from typing import Any

MAX_TITLE = 200
MAX_REASON = 1000
MAX_TOKEN = 100
DEFAULT_PLANNING_PERIOD_DAYS = 84  # 12 weeks
MAX_PLANNING_PERIOD_DAYS = 3650
MAX_STEPS_PER_DAY = 2  # on average; more than this triggers the "too tight" warning

MAX_UNIT = 50
MAX_NOTE = 500
MAX_AMOUNT = 1_000_000  # largest number a user can log or use as a target
MOODS = ("zeer slecht", "slecht", "neutraal", "goed", "zeer goed")

# The kind of goal decides the unit progress is logged in. Sport is logged as time spent, reading
# in pages and saving in euros. "anders" has no fixed unit: the user types one, as in spec 002.
GOAL_TYPES: dict[str, str | None] = {
    "sport": "minuten",
    "lezen": "pagina's",
    "sparen": "euro's",
    "anders": None,
}
DEFAULT_GOAL_TYPE = "anders"
# A template picks a goal type in advance. The user can still change it.
TEMPLATE_GOAL_TYPES = {"sportdoel": "sport", "spaardoel": "sparen", "studie": "anders"}


def check_goal_type(errors: dict[str, str], value: Any) -> str | None:
    """A goal type from the fixed list. Empty means "not given"."""
    if value is None or value == "":
        return None
    if not isinstance(value, str) or value not in GOAL_TYPES:
        errors["goalType"] = "Kies een soort doel uit de lijst."
        return None
    return value


class ValidationError(Exception):
    """Invalid input. `errors` maps a field path to a message for the user."""

    def __init__(self, errors: dict[str, str]) -> None:
        super().__init__("; ".join(errors.values()))
        self.errors = errors


class NotFoundError(Exception):
    """The requested goal, milestone or step does not exist."""


class ConfirmationRequired(Exception):
    """The change is allowed, but only after the user has confirmed it (FR-016)."""


# --- validation helpers ------------------------------------------------------------------------


def check_text(
    errors: dict[str, str], key: str, label: str, value: Any, max_len: int
) -> str | None:
    """Return the trimmed text, or record an error. Whitespace-only counts as empty (EC-1)."""
    text = value.strip() if isinstance(value, str) else ""
    if not text:
        errors[key] = f"{label} is verplicht."
        return None
    if len(text) > max_len:
        errors[key] = f"{label} mag maximaal {max_len} tekens bevatten."
        return None
    return text


def check_date(errors: dict[str, str], key: str, label: str, value: Any) -> date | None:
    """Parse an optional ISO date. Empty means no date; garbage records an error."""
    if value is None or value == "":
        return None
    if isinstance(value, str):
        try:
            return date.fromisoformat(value)
        except ValueError:
            pass
    errors[key] = f"De {label} is geen geldige datum."
    return None


def validate_goal(data: Any, today: date) -> dict[str, Any]:
    """Validate the input for a new goal, including optional milestones and steps."""
    if not isinstance(data, dict):
        raise ValidationError({"_": "Ongeldige invoer."})
    errors: dict[str, str] = {}

    title = check_text(errors, "title", "De titel", data.get("title"), MAX_TITLE)
    reason = check_text(errors, "reason", "De reden", data.get("reason"), MAX_REASON)

    end_date = check_date(errors, "endDate", "einddatum", data.get("endDate"))
    if end_date is not None and end_date < today:
        errors["endDate"] = "De einddatum mag niet in het verleden liggen."

    template_id = data.get("templateId") or None
    if template_id is not None and template_id not in TEMPLATES_BY_ID:
        errors["templateId"] = "Dit sjabloon bestaat niet."

    goal_type = check_goal_type(errors, data.get("goalType")) or DEFAULT_GOAL_TYPE

    token = data.get("clientToken") or None
    if token is not None and (not isinstance(token, str) or len(token) > MAX_TOKEN):
        errors["clientToken"] = "Ongeldige invoer."
        token = None

    raw_milestones = data.get("milestones") or []
    if not isinstance(raw_milestones, list):
        errors["milestones"] = "De mijlpalen zijn ongeldig."
        raw_milestones = []

    milestones = []
    for i, raw in enumerate(raw_milestones):
        prefix = f"milestones[{i}]"
        if not isinstance(raw, dict):
            errors[prefix] = "Deze mijlpaal is ongeldig."
            continue
        m_title = check_text(
            errors, f"{prefix}.title", "De titel van de mijlpaal", raw.get("title"), MAX_TITLE
        )
        target = check_date(errors, f"{prefix}.targetDate", "streefdatum", raw.get("targetDate"))
        if target is not None and end_date is not None and target > end_date:
            errors[f"{prefix}.targetDate"] = "De streefdatum mag niet na de einddatum liggen."

        raw_steps = raw.get("steps") or []
        if not isinstance(raw_steps, list):
            errors[f"{prefix}.steps"] = "De stappen zijn ongeldig."
            raw_steps = []
        steps = []
        for j, raw_step in enumerate(raw_steps):
            s_title = check_text(
                errors,
                f"{prefix}.steps[{j}].title",
                "De titel van de stap",
                raw_step.get("title") if isinstance(raw_step, dict) else None,
                MAX_TITLE,
            )
            steps.append(s_title)
        milestones.append({"title": m_title, "target_date": target, "steps": steps})

    if errors:
        raise ValidationError(errors)
    return {
        "title": title,
        "reason": reason,
        "end_date": end_date,
        "template_id": template_id,
        "goal_type": goal_type,
        "unit": GOAL_TYPES[goal_type],  # fixed for sport, reading and saving; none for "anders"
        "client_token": token,
        "milestones": milestones,
    }


def validate_milestone(
    data: Any, end_date: date | None, *, partial: bool = False
) -> dict[str, Any]:
    """Validate a milestone. With `partial`, only the fields that are present are checked."""
    if not isinstance(data, dict):
        raise ValidationError({"_": "Ongeldige invoer."})
    errors: dict[str, str] = {}
    result: dict[str, Any] = {}
    if not partial or "title" in data:
        result["title"] = check_text(
            errors, "title", "De titel van de mijlpaal", data.get("title"), MAX_TITLE
        )
    if not partial or "targetDate" in data:
        target = check_date(errors, "targetDate", "streefdatum", data.get("targetDate"))
        if target is not None and end_date is not None and target > end_date:
            errors["targetDate"] = "De streefdatum mag niet na de einddatum liggen."
        result["target_date"] = target
    if errors:
        raise ValidationError(errors)
    return result


def validate_step_title(data: Any) -> str:
    if not isinstance(data, dict):
        raise ValidationError({"_": "Ongeldige invoer."})
    errors: dict[str, str] = {}
    title = check_text(errors, "title", "De titel van de stap", data.get("title"), MAX_TITLE)
    if errors:
        raise ValidationError(errors)
    return title  # type: ignore[return-value]


def validate_manual_date(value: Any, end_date: date | None, today: date) -> date | None:
    """Validate a manually chosen step date. None resets the step to the proposed date."""
    errors: dict[str, str] = {}
    chosen = check_date(errors, "date", "datum", value)
    if chosen is not None:
        if chosen < today:
            errors["date"] = "De datum mag niet in het verleden liggen."
        elif end_date is not None and chosen > end_date:
            errors["date"] = "De datum mag niet na de einddatum liggen."
    if errors:
        raise ValidationError(errors)
    return chosen


def validate_planning_period(value: Any) -> int:
    ok = isinstance(value, int) and not isinstance(value, bool)
    if not ok or not 1 <= value <= MAX_PLANNING_PERIOD_DAYS:
        raise ValidationError(
            {"days": f"De planningsperiode moet tussen 1 en {MAX_PLANNING_PERIOD_DAYS} dagen zijn."}
        )
    return value


def validate_order(order: Any, existing_ids: list[str]) -> list[str]:
    """The new order must contain exactly the existing ids, each once."""
    if (
        not isinstance(order, list)
        or len(order) != len(existing_ids)
        or set(order) != set(existing_ids)
    ):
        raise ValidationError({"order": "De volgorde is ongeldig."})
    return list(order)


# --- progress (spec 002) -----------------------------------------------------------------------


def parse_amount(errors: dict[str, str], key: str, label: str, value: Any) -> int | None:
    """Parse a positive number with at most two decimals into whole hundredths.

    Amounts are stored as integers so adding them up never produces rounding errors (NFR-005).
    A comma is accepted as the decimal separator (EC-2). Empty input means "no amount".
    """
    if value is None or value == "":
        return None
    not_a_number = f"{label} moet een getal zijn."
    if isinstance(value, bool) or not isinstance(value, int | float | str):
        errors[key] = not_a_number
        return None
    try:
        number = Decimal(str(value).strip().replace(",", "."))
    except InvalidOperation:
        errors[key] = not_a_number
        return None
    if not number.is_finite():
        errors[key] = not_a_number
    elif number <= 0:
        errors[key] = f"{label} moet groter zijn dan nul."
    elif number > MAX_AMOUNT:
        errors[key] = f"{label} mag niet groter zijn dan {MAX_AMOUNT:,}.".replace(",", ".")
    elif number != number.quantize(Decimal("0.01")):  # EC-3: never round silently
        errors[key] = f"{label} mag maximaal twee decimalen hebben."
    else:
        return int(number * 100)
    return None


def format_amount(hundredths: int | None) -> str | None:
    """Hundredths as text with the trailing zeros removed: 2050 -> "20.5", 1200 -> "12"."""
    if hundredths is None:
        return None
    whole, fraction = divmod(hundredths, 100)
    if fraction == 0:
        return str(whole)
    if fraction % 10 == 0:
        return f"{whole}.{fraction // 10}"
    return f"{whole}.{fraction:02d}"


def validate_tracking(data: Any, current_type: str = DEFAULT_GOAL_TYPE) -> dict[str, Any]:
    """Goal type, unit and optional target value of a goal (FR-005, FR-017).

    `confirm` is the user's answer to the warning of FR-016.

    Without a `goalType` the goal keeps `current_type`. Sport, reading and saving have a fixed
    unit, so a unit sent along with them is ignored. Only "anders" takes a free unit.
    """
    if not isinstance(data, dict):
        raise ValidationError({"_": "Ongeldige invoer."})
    errors: dict[str, str] = {}
    goal_type = check_goal_type(errors, data.get("goalType")) or current_type
    unit = GOAL_TYPES[goal_type]
    if unit is None:
        raw_unit = data.get("unit")
        if raw_unit is not None and not isinstance(raw_unit, str):
            errors["unit"] = "De eenheid moet tekst zijn."
        elif isinstance(raw_unit, str) and raw_unit.strip():
            unit = raw_unit.strip()
            if len(unit) > MAX_UNIT:
                errors["unit"] = f"De eenheid mag maximaal {MAX_UNIT} tekens bevatten."
    target = parse_amount(errors, "targetValue", "De doelwaarde", data.get("targetValue"))
    if target is not None and unit is None and "unit" not in errors:
        errors["targetValue"] = "Een doelwaarde heeft een eenheid nodig."
    if errors:
        raise ValidationError(errors)
    return {
        "goal_type": goal_type,
        "unit": unit,
        "target_hundredths": target,
        "confirm": data.get("confirm") is True,
    }


def validate_log_entry(data: Any, today: date) -> dict[str, Any]:
    """A logged number for a goal, with an optional date, note and mood (FR-006, FR-007)."""
    if not isinstance(data, dict):
        raise ValidationError({"_": "Ongeldige invoer."})
    errors: dict[str, str] = {}
    value = parse_amount(errors, "value", "Het getal", data.get("value"))
    if value is None and "value" not in errors:
        errors["value"] = "Vul een getal in."
    entry_date = check_date(errors, "date", "datum", data.get("date"))
    if entry_date is None:
        entry_date = today
    elif entry_date > today:
        errors["date"] = "De datum mag niet in de toekomst liggen."
    note = _check_note(errors, data.get("note"))
    mood = _check_mood(errors, data.get("mood"))
    if errors:
        raise ValidationError(errors)
    return {"entry_date": entry_date, "value_hundredths": value, "note": note, "mood": mood}


def validate_step_entry(data: Any, today: date) -> dict[str, Any]:
    """A note and/or mood for a completed step (FR-009, FR-010). Dated today."""
    if not isinstance(data, dict):
        raise ValidationError({"_": "Ongeldige invoer."})
    errors: dict[str, str] = {}
    note = _check_note(errors, data.get("note"))
    mood = _check_mood(errors, data.get("mood"))
    if not errors and note is None and mood is None:
        errors["note"] = "Vul een notitie in of kies een stemming."
    if errors:
        raise ValidationError(errors)
    return {"entry_date": today, "value_hundredths": None, "note": note, "mood": mood}


def _check_note(errors: dict[str, str], value: Any) -> str | None:
    if value is None or value == "":
        return None
    if not isinstance(value, str):
        errors["note"] = "De notitie moet tekst zijn."
        return None
    note = value.strip()
    if len(note) > MAX_NOTE:
        errors["note"] = f"De notitie mag maximaal {MAX_NOTE} tekens bevatten."
        return None
    return note or None  # EC-8: whitespace only counts as no note


def _check_mood(errors: dict[str, str], value: Any) -> str | None:
    if value is None or value == "":
        return None
    if value not in MOODS:
        errors["mood"] = "Kies een stemming uit de lijst."
        return None
    return value


def progress_percent(done_steps: int, total_steps: int) -> int:
    """Share of done steps, rounded down: 100 only when every step is done (FR-013)."""
    if total_steps <= 0:
        return 0
    return done_steps * 100 // total_steps


# --- templates ---------------------------------------------------------------------------------


@dataclass(frozen=True)
class Template:
    id: str
    name: str
    default_duration_days: int
    milestones: tuple[tuple[str, tuple[str, ...]], ...]


TEMPLATES = (
    Template(
        "sportdoel",
        "Sportdoel",
        84,
        (
            (
                "Basis opbouwen",
                (
                    "Kies je sport en wat je wilt bereiken",
                    "Plan vaste trainingsmomenten in je week",
                    "Doe een eerste training als nulmeting",
                ),
            ),
            (
                "Volume opbouwen",
                (
                    "Train drie keer per week",
                    "Verhoog duur of intensiteit met ongeveer tien procent",
                    "Neem elke week één rustdag",
                ),
            ),
            (
                "Doel bereiken",
                (
                    "Doe een proefronde onder doelomstandigheden",
                    "Bereik je einddoel",
                    "Evalueer wat goed ging",
                ),
            ),
        ),
    ),
    Template(
        "spaardoel",
        "Spaardoel",
        182,
        (
            (
                "Plan maken",
                (
                    "Bepaal het bedrag",
                    "Bepaal wat je per maand kunt sparen",
                    "Open een aparte spaarrekening",
                ),
            ),
            (
                "Sparen",
                (
                    "Zet elke maand geld opzij",
                    "Controleer elke maand je saldo",
                    "Schrap een uitgave die je kunt missen",
                ),
            ),
            (
                "Afronden",
                ("Controleer of het bedrag klopt", "Besteed het geld aan je doel"),
            ),
        ),
    ),
    Template(
        "studie",
        "Studie",
        364,
        (
            (
                "Voorbereiden",
                (
                    "Kies het vak of de opleiding",
                    "Zet deadlines en toetsen op een rij",
                    "Maak een weekrooster",
                ),
            ),
            (
                "Leren",
                (
                    "Bestudeer elke week een hoofdstuk",
                    "Maak oefenopdrachten",
                    "Vat elke week samen",
                ),
            ),
            (
                "Toetsen",
                ("Doe een proeftoets", "Herhaal de moeilijke stof", "Doe de toets of het examen"),
            ),
        ),
    ),
)
TEMPLATES_BY_ID = {t.id: t for t in TEMPLATES}


def template_view(template: Template, today: date) -> dict[str, Any]:
    """A template as shown to the user, with the end date it suggests (FR-010)."""
    suggested = today + timedelta(days=template.default_duration_days)
    return {
        "id": template.id,
        "name": template.name,
        "defaultDurationDays": template.default_duration_days,
        "suggestedEndDate": suggested.isoformat(),
        "goalType": TEMPLATE_GOAL_TYPES.get(template.id, DEFAULT_GOAL_TYPE),
        "milestones": [
            {"title": title, "steps": [{"title": step} for step in steps]}
            for title, steps in template.milestones
        ],
    }


# --- planning ----------------------------------------------------------------------------------


@dataclass(frozen=True)
class PlanStep:
    id: str
    title: str
    milestone_id: str
    milestone_title: str
    planned_date: date
    is_manual: bool


@dataclass(frozen=True)
class Plan:
    steps: list[PlanStep]
    period_start: date
    period_end: date
    days: int
    has_end_date: bool
    planning_period_days: int
    too_tight: bool


def planning_days(end_date: date | None, planning_period_days: int, today: date) -> int:
    """Number of days the planning spans, counting today (FR-012)."""
    if end_date is None:
        return planning_period_days
    return max(1, (end_date - today).days + 1)


def propose_dates(count: int, today: date, days: int) -> list[date]:
    """Spread `count` steps over `days` days starting today; dates never decrease."""
    return [today + timedelta(days=index * days // count) for index in range(count)]


def build_plan(goal: dict[str, Any], milestones: list[dict[str, Any]], today: date) -> Plan:
    """Planning for a goal: milestone order first, then step order (FR-012 to FR-016)."""
    ordered = [
        (milestone, step)
        for milestone in sorted(milestones, key=lambda m: m["position"])
        for step in sorted(milestone["steps"], key=lambda s: s["position"])
    ]
    days = planning_days(goal["end_date"], goal["planning_period_days"], today)
    proposals = propose_dates(len(ordered), today, days) if ordered else []

    steps = [
        PlanStep(
            id=step["id"],
            title=step["title"],
            milestone_id=milestone["id"],
            milestone_title=milestone["title"],
            planned_date=(
                step["planned_date"]
                if step["planned_date_is_manual"] and step["planned_date"] is not None
                else proposals[index]
            ),
            is_manual=bool(step["planned_date_is_manual"] and step["planned_date"] is not None),
        )
        for index, (milestone, step) in enumerate(ordered)
    ]
    return Plan(
        steps=steps,
        period_start=today,
        period_end=today + timedelta(days=days - 1),
        days=days,
        has_end_date=goal["end_date"] is not None,
        planning_period_days=goal["planning_period_days"],
        too_tight=len(ordered) > MAX_STEPS_PER_DAY * days,
    )
