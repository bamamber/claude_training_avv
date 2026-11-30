"""Pure rules for Doelolingo: validation, templates and planning (docs/specs/001)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from typing import Any

MAX_TITLE = 200
MAX_REASON = 1000
MAX_TOKEN = 100
DEFAULT_PLANNING_PERIOD_DAYS = 84  # 12 weeks
MAX_PLANNING_PERIOD_DAYS = 3650
MAX_STEPS_PER_DAY = 2  # on average; more than this triggers the "too tight" warning


class ValidationError(Exception):
    """Invalid input. `errors` maps a field path to a message for the user."""

    def __init__(self, errors: dict[str, str]) -> None:
        super().__init__("; ".join(errors.values()))
        self.errors = errors


class NotFoundError(Exception):
    """The requested goal, milestone or step does not exist."""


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
