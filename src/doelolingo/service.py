"""Use cases: validate input, apply the domain rules and store the result."""

from __future__ import annotations

from collections.abc import Callable
from datetime import date
from typing import Any

from doelolingo import domain
from doelolingo.domain import ConfirmationRequired, NotFoundError, ValidationError
from doelolingo.repository import Repository


def _iso(value: date | None) -> str | None:
    return value.isoformat() if value else None


def _progress_view(goal: dict[str, Any]) -> dict[str, Any]:
    """Done and total steps, the percentage and the logged total of a goal (FR-008, FR-013)."""
    steps = [s for m in goal["milestones"] for s in m["steps"]]
    done = sum(1 for s in steps if s["completed_at"])
    return {
        "doneSteps": done,
        "totalSteps": len(steps),
        "percent": domain.progress_percent(done, len(steps)),
        "loggedTotal": domain.format_amount(goal["logged_hundredths"]),
        "targetValue": domain.format_amount(goal["target_hundredths"]),
        "unit": goal["unit"],
    }


def _goal_view(goal: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": goal["id"],
        "title": goal["title"],
        "reason": goal["reason"],
        "endDate": _iso(goal["end_date"]),
        "planningPeriodDays": goal["planning_period_days"],
        "templateId": goal["template_id"],
        "createdAt": goal["created_at"],
        "goalType": goal["goal_type"],
        "unitIsFixed": domain.GOAL_TYPES[goal["goal_type"]] is not None,
        "unit": goal["unit"],
        "targetValue": domain.format_amount(goal["target_hundredths"]),
        "progress": _progress_view(goal),
        "entries": [
            {
                "id": e["id"],
                "stepId": e["step_id"],
                "stepTitle": e["step_title"],
                "date": _iso(e["entry_date"]),
                "filledInAt": e["created_at"],
                "value": domain.format_amount(e["value_hundredths"]),
                "note": e["note"],
                "mood": e["mood"],
            }
            for e in goal["entries"]
        ],
        "milestones": [
            {
                "id": m["id"],
                "title": m["title"],
                "targetDate": _iso(m["target_date"]),
                "position": m["position"],
                "steps": [
                    {
                        "id": s["id"],
                        "title": s["title"],
                        "position": s["position"],
                        "plannedDate": _iso(s["planned_date"]),
                        "plannedDateIsManual": s["planned_date_is_manual"],
                        "done": bool(s["completed_at"]),
                        "completedAt": s["completed_at"],
                    }
                    for s in m["steps"]
                ],
            }
            for m in goal["milestones"]
        ],
    }


class GoalService:
    """`today` is injectable so tests can pin the date. "Today" is the user's local date (EC-10)."""

    def __init__(self, repo: Repository, today: Callable[[], date] = date.today) -> None:
        self.repo = repo
        self._today = today

    # --- templates and goals -------------------------------------------------------------------

    def templates(self) -> list[dict[str, Any]]:
        today = self._today()
        return [domain.template_view(t, today) for t in domain.TEMPLATES]

    def create_goal(self, data: Any) -> tuple[dict[str, Any], bool]:
        """Returns (goal, created). `created` is False when the same form was submitted twice."""
        cleaned = domain.validate_goal(data, self._today())
        goal_id, created = self.repo.create_goal(cleaned)
        return self.get_goal(goal_id), created

    def get_goal(self, goal_id: str) -> dict[str, Any]:
        return _goal_view(self._goal(goal_id))

    def list_goals(self) -> list[dict[str, Any]]:
        return [
            {
                "id": g["id"],
                "title": g["title"],
                "reason": g["reason"],
                "endDate": _iso(g["end_date"]),
                "milestoneCount": g["milestone_count"],
                "stepCount": g["step_count"],
                "doneStepCount": g["done_step_count"],
                "percent": domain.progress_percent(g["done_step_count"], g["step_count"]),
            }
            for g in self.repo.list_goals()
        ]

    # --- milestones ----------------------------------------------------------------------------

    def add_milestone(self, goal_id: str, data: Any) -> dict[str, Any]:
        goal = self._goal(goal_id)
        fields = domain.validate_milestone(data, goal["end_date"])
        self.repo.add_milestone(goal_id, fields["title"], fields["target_date"])
        return self.get_goal(goal_id)

    def update_milestone(self, milestone_id: str, data: Any) -> dict[str, Any]:
        goal_id = self._goal_id_of_milestone(milestone_id)
        goal = self._goal(goal_id)
        fields = domain.validate_milestone(data, goal["end_date"], partial=True)
        self.repo.update_milestone(milestone_id, fields)
        return self.get_goal(goal_id)

    def delete_milestone(self, milestone_id: str) -> dict[str, Any]:
        goal_id = self._goal_id_of_milestone(milestone_id)
        self.repo.delete_milestone(milestone_id)
        return self.get_goal(goal_id)

    def reorder_milestones(self, goal_id: str, data: Any) -> dict[str, Any]:
        self._goal(goal_id)
        order = domain.validate_order(
            data.get("order") if isinstance(data, dict) else None, self.repo.milestone_ids(goal_id)
        )
        self.repo.reorder_milestones(goal_id, order)
        return self.get_goal(goal_id)

    # --- steps ---------------------------------------------------------------------------------

    def add_step(self, milestone_id: str, data: Any) -> dict[str, Any]:
        goal_id = self._goal_id_of_milestone(milestone_id)
        self.repo.add_step(milestone_id, domain.validate_step_title(data))
        return self.get_goal(goal_id)

    def update_step(self, step_id: str, data: Any) -> dict[str, Any]:
        goal_id = self._goal_id_of_step(step_id)
        self.repo.update_step_title(step_id, domain.validate_step_title(data))
        return self.get_goal(goal_id)

    def delete_step(self, step_id: str) -> dict[str, Any]:
        goal_id = self._goal_id_of_step(step_id)
        self.repo.delete_step(step_id)
        return self.get_goal(goal_id)

    def reorder_steps(self, milestone_id: str, data: Any) -> dict[str, Any]:
        goal_id = self._goal_id_of_milestone(milestone_id)
        order = domain.validate_order(
            data.get("order") if isinstance(data, dict) else None, self.repo.step_ids(milestone_id)
        )
        self.repo.reorder_steps(milestone_id, order)
        return self.get_goal(goal_id)

    # --- progress (spec 002) -------------------------------------------------------------------

    def mark_step_done(self, step_id: str) -> dict[str, Any]:
        """One action marks a step done. Doing it twice keeps one moment (FR-001, EC-1)."""
        goal_id = self._goal_id_of_step(step_id)
        self.repo.mark_step_done(step_id)
        return self.get_goal(goal_id)

    def mark_step_open(self, step_id: str) -> dict[str, Any]:
        """Undo "done" (FR-002). Notes and moods of earlier entries stay in the history."""
        goal_id = self._goal_id_of_step(step_id)
        self.repo.mark_step_open(step_id)
        return self.get_goal(goal_id)

    def add_step_entry(self, step_id: str, data: Any) -> dict[str, Any]:
        """A note and/or mood for a completed step (FR-009, FR-010)."""
        goal_id = self._goal_id_of_step(step_id)
        entry = domain.validate_step_entry(data, self._today())
        if not self.repo.is_step_done(step_id):
            raise ValidationError({"step": "Vink de stap eerst af om een notitie toe te voegen."})
        self.repo.add_entry(goal_id, step_id, entry)
        return self.get_goal(goal_id)

    def log_progress(self, goal_id: str, data: Any) -> dict[str, Any]:
        """Log a number for a goal on a date (FR-006). The goal needs a unit first."""
        goal = self._goal(goal_id)
        if goal["unit"] is None:
            raise ValidationError({"unit": "Stel eerst een eenheid in voor dit doel."})
        entry = domain.validate_log_entry(data, self._today())
        self.repo.add_entry(goal_id, None, entry)
        return self.get_goal(goal_id)

    def set_tracking(self, goal_id: str, data: Any) -> dict[str, Any]:
        """Set the unit and target value of a goal (FR-005, FR-016).

        Changing the unit of a goal that already has logged numbers needs confirmation, because
        the numbers are not converted.
        """
        goal = self._goal(goal_id)
        fields = domain.validate_tracking(data, goal["goal_type"])
        unit_changes = goal["unit"] is not None and fields["unit"] != goal["unit"]
        if unit_changes and not fields["confirm"] and self.repo.count_logged_values(goal_id):
            raise ConfirmationRequired(
                "De gelogde getallen worden niet omgerekend. Ze blijven staan en tonen "
                "de nieuwe eenheid."
            )
        self.repo.set_tracking(
            goal_id, fields["goal_type"], fields["unit"], fields["target_hundredths"]
        )
        return self.get_goal(goal_id)

    # --- planning ------------------------------------------------------------------------------

    def plan(self, goal_id: str) -> dict[str, Any]:
        goal = self._goal(goal_id)
        plan = domain.build_plan(goal, goal["milestones"], self._today())
        return {
            "goalId": goal_id,
            "hasEndDate": plan.has_end_date,
            "periodStart": plan.period_start.isoformat(),
            "periodEnd": plan.period_end.isoformat(),
            "days": plan.days,
            "planningPeriodDays": plan.planning_period_days,
            "isDefaultPeriod": plan.planning_period_days == domain.DEFAULT_PLANNING_PERIOD_DAYS,
            "tooTight": plan.too_tight,
            "steps": [
                {
                    "id": s.id,
                    "title": s.title,
                    "milestoneId": s.milestone_id,
                    "milestoneTitle": s.milestone_title,
                    "plannedDate": s.planned_date.isoformat(),
                    "isManual": s.is_manual,
                }
                for s in plan.steps
            ],
        }

    def set_planned_date(self, step_id: str, data: Any) -> dict[str, Any]:
        """Set a manual date for a step, or pass `{"date": null}` to use the proposal again."""
        goal_id = self._goal_id_of_step(step_id)
        goal = self._goal(goal_id)
        value = data.get("date") if isinstance(data, dict) else None
        chosen = domain.validate_manual_date(value, goal["end_date"], self._today())
        self.repo.set_manual_date(step_id, chosen)
        return self.plan(goal_id)

    def set_planning_period(self, goal_id: str, data: Any) -> dict[str, Any]:
        """Change the planning period of a goal without an end date (FR-017)."""
        goal = self._goal(goal_id)
        if goal["end_date"] is not None:
            raise ValidationError({"days": "Een doel met einddatum heeft geen planningsperiode."})
        days = domain.validate_planning_period(data.get("days") if isinstance(data, dict) else None)
        self.repo.set_planning_period(goal_id, days)
        return self.plan(goal_id)

    # --- lookups -------------------------------------------------------------------------------

    def _goal(self, goal_id: str) -> dict[str, Any]:
        goal = self.repo.get_goal(goal_id)
        if goal is None:
            raise NotFoundError("Dit doel bestaat niet.")
        return goal

    def _goal_id_of_milestone(self, milestone_id: str) -> str:
        goal_id = self.repo.goal_id_of_milestone(milestone_id)
        if goal_id is None:
            raise NotFoundError("Deze mijlpaal bestaat niet.")
        return goal_id

    def _goal_id_of_step(self, step_id: str) -> str:
        goal_id = self.repo.goal_id_of_step(step_id)
        if goal_id is None:
            raise NotFoundError("Deze stap bestaat niet.")
        return goal_id
