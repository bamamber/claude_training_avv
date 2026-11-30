"""Use cases: validate input, apply the domain rules and store the result."""

from __future__ import annotations

from collections.abc import Callable
from datetime import date
from typing import Any

from doelolingo import domain
from doelolingo.domain import NotFoundError, ValidationError
from doelolingo.repository import Repository


def _iso(value: date | None) -> str | None:
    return value.isoformat() if value else None


def _goal_view(goal: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": goal["id"],
        "title": goal["title"],
        "reason": goal["reason"],
        "endDate": _iso(goal["end_date"]),
        "planningPeriodDays": goal["planning_period_days"],
        "templateId": goal["template_id"],
        "createdAt": goal["created_at"],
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
