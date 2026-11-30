from datetime import date, timedelta

import pytest

from doelolingo.domain import NotFoundError, ValidationError
from doelolingo.repository import Repository
from doelolingo.service import GoalService

TODAY = date(2026, 11, 30)


@pytest.fixture
def service(tmp_path):
    return GoalService(Repository(tmp_path / "test.db"), today=lambda: TODAY)


def goal_input(**overrides):
    data = {
        "title": "Dertig keer zwemmen dit jaar",
        "reason": "Ik wil fitter worden en mijn rug versterken",
        "endDate": (TODAY + timedelta(days=100)).isoformat(),
        "milestones": [
            {
                "title": "Tien keer gezwommen",
                "steps": [{"title": "Eerste keer"}, {"title": "Tweede keer"}],
            },
            {"title": "Twintig keer gezwommen", "steps": [{"title": "Derde keer"}]},
        ],
    }
    return {**data, **overrides}


def titles(goal):
    return [(m["title"], [s["title"] for s in m["steps"]]) for m in goal["milestones"]]


# --- US-001 and US-003: creating goals ------------------------------------------------------


def test_create_goal_stores_everything_in_order(service):  # SC-001
    goal, created = service.create_goal(goal_input())
    assert created
    assert goal["title"] == "Dertig keer zwemmen dit jaar"
    assert goal["reason"].startswith("Ik wil fitter")
    assert goal["endDate"] == (TODAY + timedelta(days=100)).isoformat()
    assert titles(goal) == [
        ("Tien keer gezwommen", ["Eerste keer", "Tweede keer"]),
        ("Twintig keer gezwommen", ["Derde keer"]),
    ]
    assert [m["position"] for m in goal["milestones"]] == [1, 2]
    assert service.get_goal(goal["id"]) == goal


def test_goal_without_end_date_or_milestones_is_saved(service):  # SC-004, SC-018, EC-4
    goal, _ = service.create_goal({"title": "Lezen", "reason": "Rust"})
    assert goal["endDate"] is None
    assert goal["milestones"] == []
    assert goal["planningPeriodDays"] == 84


def test_goals_appear_in_the_list_with_counts(service):
    service.create_goal(goal_input())
    [summary] = service.list_goals()
    assert summary["title"] == "Dertig keer zwemmen dit jaar"
    assert summary["reason"].startswith("Ik wil fitter")
    assert (summary["milestoneCount"], summary["stepCount"]) == (2, 3)


def test_invalid_goal_is_not_stored(service):  # NFR-003
    data = goal_input()
    data["milestones"][1]["steps"][0]["title"] = ""
    with pytest.raises(ValidationError):
        service.create_goal(data)
    assert service.list_goals() == []


def test_submitting_the_same_form_twice_creates_one_goal(service):  # EC-3
    first, created_first = service.create_goal(goal_input(clientToken="token-1"))
    second, created_second = service.create_goal(goal_input(clientToken="token-1"))
    assert created_first and not created_second
    assert second["id"] == first["id"]
    assert len(service.list_goals()) == 1


def test_different_forms_create_different_goals(service):
    service.create_goal(goal_input(clientToken="a"))
    service.create_goal(goal_input(clientToken="b"))
    assert len(service.list_goals()) == 2


def test_goal_can_be_created_from_a_template_and_adjusted(service):  # SC-016, SC-017
    template = next(t for t in service.templates() if t["id"] == "sportdoel")
    own_end = (TODAY + timedelta(days=20)).isoformat()
    goal, _ = service.create_goal(
        {
            "title": "Mijn sportdoel",
            "reason": "Gezond blijven",
            "endDate": own_end,
            "templateId": "sportdoel",
            "milestones": template["milestones"],
        }
    )
    assert goal["endDate"] == own_end  # the user's date wins over the suggestion
    assert goal["templateId"] == "sportdoel"
    assert len(goal["milestones"]) == len(template["milestones"])


def test_templates_are_listed_with_suggested_end_dates(service):  # SC-015
    templates = service.templates()
    assert [t["name"] for t in templates] == ["Sportdoel", "Spaardoel", "Studie"]
    assert templates[0]["suggestedEndDate"] == (TODAY + timedelta(days=84)).isoformat()


def test_unknown_goal_is_not_found(service):
    with pytest.raises(NotFoundError):
        service.get_goal("00000000-0000-0000-0000-000000000000")


# --- US-002: milestones and steps -----------------------------------------------------------


@pytest.fixture
def goal(service):
    return service.create_goal(goal_input())[0]


def test_add_milestone_with_and_without_target_date(service, goal):  # SC-008
    service.add_milestone(
        goal["id"], {"title": "Met datum", "targetDate": (TODAY + timedelta(days=5)).isoformat()}
    )
    updated = service.add_milestone(goal["id"], {"title": "Zonder datum"})
    assert [m["title"] for m in updated["milestones"]][-2:] == ["Met datum", "Zonder datum"]
    assert updated["milestones"][-1]["targetDate"] is None
    assert [m["position"] for m in updated["milestones"]] == [1, 2, 3, 4]


def test_milestone_target_after_end_date_is_rejected(service, goal):  # SC-013
    late = (TODAY + timedelta(days=101)).isoformat()
    with pytest.raises(ValidationError) as caught:
        service.add_milestone(goal["id"], {"title": "Te laat", "targetDate": late})
    assert "targetDate" in caught.value.errors
    assert len(service.get_goal(goal["id"])["milestones"]) == 2


def test_milestone_target_on_the_end_date_is_accepted(service, goal):  # SC-014
    on_end = (TODAY + timedelta(days=100)).isoformat()
    updated = service.add_milestone(goal["id"], {"title": "Op de dag", "targetDate": on_end})
    assert updated["milestones"][-1]["targetDate"] == on_end


def test_update_milestone_title_and_target_date(service, goal):  # SC-011
    milestone_id = goal["milestones"][0]["id"]
    updated = service.update_milestone(milestone_id, {"title": "Nieuwe titel"})
    assert updated["milestones"][0]["title"] == "Nieuwe titel"
    target = (TODAY + timedelta(days=10)).isoformat()
    updated = service.update_milestone(milestone_id, {"targetDate": target})
    assert updated["milestones"][0]["targetDate"] == target
    assert updated["milestones"][0]["title"] == "Nieuwe titel"
    updated = service.update_milestone(milestone_id, {"targetDate": None})
    assert updated["milestones"][0]["targetDate"] is None


def test_update_milestone_cannot_pass_the_end_date(service, goal):
    with pytest.raises(ValidationError):
        service.update_milestone(
            goal["milestones"][0]["id"], {"targetDate": (TODAY + timedelta(days=500)).isoformat()}
        )


def test_add_step_to_a_milestone(service, goal):  # SC-009
    milestone_id = goal["milestones"][0]["id"]
    updated = service.add_step(milestone_id, {"title": "Twee keer per week een uur zwemmen"})
    steps = updated["milestones"][0]["steps"]
    assert steps[-1]["title"] == "Twee keer per week een uur zwemmen"
    assert [s["position"] for s in steps] == [1, 2, 3]


def test_step_without_title_is_rejected(service, goal):  # SC-010
    with pytest.raises(ValidationError):
        service.add_step(goal["milestones"][0]["id"], {"title": ""})
    assert len(service.get_goal(goal["id"])["milestones"][0]["steps"]) == 2


def test_update_and_delete_a_step_keeps_positions_contiguous(service, goal):
    first, second = goal["milestones"][0]["steps"]
    service.update_step(first["id"], {"title": "Aangepast"})
    updated = service.delete_step(first["id"])
    steps = updated["milestones"][0]["steps"]
    assert [(s["title"], s["position"]) for s in steps] == [(second["title"], 1)]


def test_deleting_a_milestone_deletes_its_steps(service, goal):  # SC-012
    milestone = goal["milestones"][0]
    updated = service.delete_milestone(milestone["id"])
    assert [m["title"] for m in updated["milestones"]] == ["Twintig keer gezwommen"]
    assert updated["milestones"][0]["position"] == 1
    with pytest.raises(NotFoundError):  # the steps are gone as well
        service.update_step(milestone["steps"][0]["id"], {"title": "x"})


def test_reorder_milestones(service, goal):  # SC-011
    first, second = (m["id"] for m in goal["milestones"])
    updated = service.reorder_milestones(goal["id"], {"order": [second, first]})
    assert [m["id"] for m in updated["milestones"]] == [second, first]
    assert [m["position"] for m in updated["milestones"]] == [1, 2]


def test_reorder_steps(service, goal):
    milestone = goal["milestones"][0]
    a, b = (s["id"] for s in milestone["steps"])
    updated = service.reorder_steps(milestone["id"], {"order": [b, a]})
    assert [s["id"] for s in updated["milestones"][0]["steps"]] == [b, a]


def test_invalid_reorder_is_rejected(service, goal):
    only_one = goal["milestones"][0]["id"]
    with pytest.raises(ValidationError):
        service.reorder_milestones(goal["id"], {"order": [only_one]})
    with pytest.raises(ValidationError):
        service.reorder_milestones(goal["id"], {})


def test_duplicate_titles_are_allowed(service, goal):  # EC-9
    milestone_id = goal["milestones"][0]["id"]
    service.add_step(milestone_id, {"title": "Eerste keer"})
    updated = service.add_milestone(goal["id"], {"title": "Tien keer gezwommen"})
    assert [m["title"] for m in updated["milestones"]].count("Tien keer gezwommen") == 2


def test_unknown_ids_are_not_found(service):
    missing = "00000000-0000-0000-0000-000000000000"
    for call in (
        lambda: service.add_milestone(missing, {"title": "x"}),
        lambda: service.update_milestone(missing, {"title": "x"}),
        lambda: service.delete_milestone(missing),
        lambda: service.add_step(missing, {"title": "x"}),
        lambda: service.delete_step(missing),
        lambda: service.plan(missing),
        lambda: service.set_planned_date(missing, {"date": None}),
    ):
        with pytest.raises(NotFoundError):
            call()


# --- US-004: planning -----------------------------------------------------------------------


def test_plan_lists_every_step_with_a_date(service, goal):  # SC-019
    plan = service.plan(goal["id"])
    assert [s["title"] for s in plan["steps"]] == ["Eerste keer", "Tweede keer", "Derde keer"]
    assert all(plan["periodStart"] <= s["plannedDate"] <= plan["periodEnd"] for s in plan["steps"])
    assert plan["hasEndDate"] and not plan["tooTight"]


def test_plan_of_a_goal_without_steps_is_empty(service):  # SC-020
    goal, _ = service.create_goal({"title": "Leeg", "reason": "Test"})
    assert service.plan(goal["id"])["steps"] == []


def test_plan_without_end_date_uses_12_weeks(service):  # SC-025
    goal, _ = service.create_goal(goal_input(endDate=None))
    plan = service.plan(goal["id"])
    assert not plan["hasEndDate"]
    assert plan["days"] == 84
    assert plan["isDefaultPeriod"]


def test_plan_warns_when_the_time_is_too_tight(service):  # SC-023, SC-027
    soon = (TODAY + timedelta(days=4)).isoformat()
    many = [{"title": "M", "steps": [{"title": f"Stap {i}"} for i in range(11)]}]
    exact = [{"title": "M", "steps": [{"title": f"Stap {i}"} for i in range(10)]}]
    tight, _ = service.create_goal(goal_input(endDate=soon, milestones=many))
    fine, _ = service.create_goal(goal_input(endDate=soon, milestones=exact))
    assert service.plan(tight["id"])["tooTight"]
    assert not service.plan(fine["id"])["tooTight"]


def test_manual_date_is_kept_when_the_plan_changes(service, goal):  # SC-021, SC-024
    step = goal["milestones"][0]["steps"][0]
    chosen = (TODAY + timedelta(days=50)).isoformat()
    plan = service.set_planned_date(step["id"], {"date": chosen})
    assert next(s for s in plan["steps"] if s["id"] == step["id"])["plannedDate"] == chosen
    service.add_step(goal["milestones"][0]["id"], {"title": "Nieuwe stap"})
    plan = service.plan(goal["id"])
    kept = next(s for s in plan["steps"] if s["id"] == step["id"])
    assert kept["plannedDate"] == chosen and kept["isManual"]
    assert len(plan["steps"]) == 4


def test_manual_date_after_the_end_date_is_rejected(service, goal):  # SC-022
    step = goal["milestones"][0]["steps"][0]
    before = service.plan(goal["id"])
    with pytest.raises(ValidationError):
        service.set_planned_date(step["id"], {"date": (TODAY + timedelta(days=101)).isoformat()})
    assert service.plan(goal["id"]) == before


def test_manual_date_can_be_reset_to_the_proposal(service, goal):
    step = goal["milestones"][0]["steps"][1]
    proposed = next(s for s in service.plan(goal["id"])["steps"] if s["id"] == step["id"])[
        "plannedDate"
    ]
    service.set_planned_date(step["id"], {"date": (TODAY + timedelta(days=60)).isoformat()})
    plan = service.set_planned_date(step["id"], {"date": None})
    reset = next(s for s in plan["steps"] if s["id"] == step["id"])
    assert reset["plannedDate"] == proposed and not reset["isManual"]


def test_planning_period_can_be_changed_without_an_end_date(service):  # SC-026
    goal, _ = service.create_goal(goal_input(endDate=None))
    plan = service.set_planning_period(goal["id"], {"days": 42})
    assert plan["days"] == 42 and not plan["isDefaultPeriod"]
    assert service.get_goal(goal["id"])["planningPeriodDays"] == 42


def test_planning_period_is_refused_for_a_goal_with_an_end_date(service, goal):
    with pytest.raises(ValidationError):
        service.set_planning_period(goal["id"], {"days": 42})


def test_manual_dates_survive_a_period_change(service):  # SC-026
    goal, _ = service.create_goal(goal_input(endDate=None))
    step = goal["milestones"][0]["steps"][0]
    chosen = (TODAY + timedelta(days=30)).isoformat()
    service.set_planned_date(step["id"], {"date": chosen})
    plan = service.set_planning_period(goal["id"], {"days": 42})
    assert next(s for s in plan["steps"] if s["id"] == step["id"])["plannedDate"] == chosen


# --- user text is stored as text -------------------------------------------------------------


def test_markup_in_titles_is_stored_literally(service):  # NFR-005
    nasty = '<script>alert("x")</script>'
    goal, _ = service.create_goal({"title": nasty, "reason": nasty})
    assert service.get_goal(goal["id"])["title"] == nasty


def test_sql_in_titles_is_stored_literally(service):
    nasty = "x'); DROP TABLE goals; --"
    service.create_goal({"title": nasty, "reason": "r"})
    assert service.list_goals()[0]["title"] == nasty
