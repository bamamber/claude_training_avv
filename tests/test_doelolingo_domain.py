from datetime import date, timedelta

import pytest

from doelolingo import domain
from doelolingo.domain import ValidationError

TODAY = date(2026, 11, 30)


def goal_input(**overrides):
    data = {
        "title": "Dertig keer zwemmen dit jaar",
        "reason": "Ik wil fitter worden en mijn rug versterken",
        "endDate": (TODAY + timedelta(days=180)).isoformat(),
    }
    return {**data, **overrides}


def errors_of(data, today=TODAY):
    with pytest.raises(ValidationError) as caught:
        domain.validate_goal(data, today)
    return caught.value.errors


# --- US-001: creating a goal (FR-001 to FR-003) ---------------------------------------------


def test_valid_goal_is_cleaned():
    cleaned = domain.validate_goal(goal_input(title="  Zwemmen  "), TODAY)
    assert cleaned["title"] == "Zwemmen"
    assert cleaned["end_date"] == TODAY + timedelta(days=180)
    assert cleaned["milestones"] == []


@pytest.mark.parametrize("field", ["title", "reason"])
@pytest.mark.parametrize("value", [None, "", "   ", 5])
def test_title_and_reason_are_required(field, value):
    assert field in errors_of(goal_input(**{field: value}))


def test_missing_title_gives_a_dutch_message():
    assert errors_of(goal_input(title=""))["title"] == "De titel is verplicht."
    assert errors_of(goal_input(reason=""))["reason"] == "De reden is verplicht."


def test_end_date_is_optional():  # SC-004
    cleaned = domain.validate_goal(goal_input(endDate=None), TODAY)
    assert cleaned["end_date"] is None
    assert domain.validate_goal(goal_input(endDate=""), TODAY)["end_date"] is None


def test_end_date_in_the_past_is_rejected():  # SC-005
    yesterday = (TODAY - timedelta(days=1)).isoformat()
    assert "endDate" in errors_of(goal_input(endDate=yesterday))


def test_end_date_today_is_allowed():  # SC-006
    assert domain.validate_goal(goal_input(endDate=TODAY.isoformat()), TODAY)["end_date"] == TODAY


def test_garbage_end_date_is_rejected():
    assert "endDate" in errors_of(goal_input(endDate="morgen"))


def test_length_limits_are_enforced_without_truncating():  # EC-2
    assert "title" in errors_of(goal_input(title="x" * 201))
    assert "reason" in errors_of(goal_input(reason="x" * 1001))
    assert domain.validate_goal(goal_input(title="x" * 200, reason="y" * 1000), TODAY)


def test_unknown_template_is_rejected():
    assert "templateId" in errors_of(goal_input(templateId="bestaat-niet"))


def test_non_dict_input_is_rejected():
    with pytest.raises(ValidationError):
        domain.validate_goal("kapot", TODAY)


# --- US-002: milestones and steps (FR-005, FR-006, FR-008) ----------------------------------


def test_milestones_and_steps_are_validated_in_one_go():
    data = goal_input(
        milestones=[
            {"title": "Tien keer gezwommen", "steps": [{"title": "Twee keer per week zwemmen"}]},
            {"title": "", "steps": [{"title": ""}]},
        ]
    )
    errors = errors_of(data)
    assert "milestones[1].title" in errors
    assert "milestones[1].steps[0].title" in errors
    assert "milestones[0].title" not in errors


def test_target_date_after_end_date_is_rejected():  # SC-013
    end = TODAY + timedelta(days=30)
    data = goal_input(
        endDate=end.isoformat(),
        milestones=[{"title": "M", "targetDate": (end + timedelta(days=1)).isoformat()}],
    )
    assert "milestones[0].targetDate" in errors_of(data)


def test_target_date_equal_to_end_date_is_allowed():  # SC-014
    end = TODAY + timedelta(days=30)
    data = goal_input(
        endDate=end.isoformat(), milestones=[{"title": "M", "targetDate": end.isoformat()}]
    )
    assert domain.validate_goal(data, TODAY)["milestones"][0]["target_date"] == end


def test_target_date_is_free_without_end_date():
    data = goal_input(endDate=None, milestones=[{"title": "M", "targetDate": "2030-01-01"}])
    assert domain.validate_goal(data, TODAY)["milestones"][0]["target_date"] == date(2030, 1, 1)


def test_partial_milestone_update_only_checks_given_fields():
    assert domain.validate_milestone({"title": "Nieuw"}, None, partial=True) == {"title": "Nieuw"}
    assert domain.validate_milestone({"targetDate": None}, None, partial=True) == {
        "target_date": None
    }
    with pytest.raises(ValidationError):
        domain.validate_milestone({"title": " "}, None, partial=True)


def test_step_title_is_required():  # SC-010
    assert domain.validate_step_title({"title": " Zwemmen "}) == "Zwemmen"
    with pytest.raises(ValidationError):
        domain.validate_step_title({"title": ""})


def test_order_must_be_a_permutation_of_the_existing_ids():
    assert domain.validate_order(["b", "a"], ["a", "b"]) == ["b", "a"]
    for bad in (["a"], ["a", "a"], ["a", "c"], "ab", None):
        with pytest.raises(ValidationError):
            domain.validate_order(bad, ["a", "b"])


# --- US-003: templates (FR-009, FR-010) -----------------------------------------------------


def test_templates_include_sportdoel_spaardoel_and_studie():  # SC-015
    assert {t.name for t in domain.TEMPLATES} >= {"Sportdoel", "Spaardoel", "Studie"}


@pytest.mark.parametrize("template", domain.TEMPLATES, ids=lambda t: t.id)
def test_every_template_has_milestones_with_steps_and_a_duration(template):
    assert template.default_duration_days > 0
    assert template.milestones
    assert all(steps for _, steps in template.milestones)


def test_template_view_suggests_an_end_date():  # SC-016
    view = domain.template_view(domain.TEMPLATES_BY_ID["sportdoel"], TODAY)
    assert view["defaultDurationDays"] == 84
    assert view["suggestedEndDate"] == (TODAY + timedelta(days=84)).isoformat()
    assert view["milestones"][0]["steps"][0]["title"]


def test_template_content_is_valid_goal_input():
    for template in domain.TEMPLATES:
        view = domain.template_view(template, TODAY)
        data = goal_input(
            endDate=view["suggestedEndDate"], templateId=template.id, milestones=view["milestones"]
        )
        assert domain.validate_goal(data, TODAY)["template_id"] == template.id


# --- US-004: planning (FR-012 to FR-017) ----------------------------------------------------


def make_goal(end_date=None, period=domain.DEFAULT_PLANNING_PERIOD_DAYS):
    return {"id": "g", "end_date": end_date, "planning_period_days": period}


def make_milestones(*step_counts):
    milestones = []
    for m_index, count in enumerate(step_counts, start=1):
        steps = [
            {
                "id": f"s{m_index}.{s_index}",
                "title": f"Stap {m_index}.{s_index}",
                "position": s_index,
                "planned_date": None,
                "planned_date_is_manual": False,
            }
            for s_index in range(1, count + 1)
        ]
        milestones.append(
            {
                "id": f"m{m_index}",
                "title": f"Mijlpaal {m_index}",
                "position": m_index,
                "steps": steps,
            }
        )
    return milestones


def test_propose_dates_spreads_over_the_period_and_never_decreases():
    dates = domain.propose_dates(10, TODAY, 70)
    assert dates[0] == TODAY
    assert dates == sorted(dates)
    assert dates[-1] < TODAY + timedelta(days=70)


def test_propose_dates_allows_several_steps_on_one_day():
    dates = domain.propose_dates(6, TODAY, 2)
    assert (
        dates == [TODAY, TODAY, TODAY, TODAY + timedelta(days=1)] + [TODAY + timedelta(days=1)] * 2
    )


def test_plan_follows_milestone_then_step_order():  # SC-019
    milestones = make_milestones(2, 3)
    milestones.reverse()  # the order of the list must not matter, only the positions
    plan = domain.build_plan(make_goal(TODAY + timedelta(days=70)), milestones, TODAY)
    assert [s.id for s in plan.steps] == ["s1.1", "s1.2", "s2.1", "s2.2", "s2.3"]


def test_plan_dates_stay_between_today_and_the_end_date():  # SC-019
    end = TODAY + timedelta(days=70)
    plan = domain.build_plan(make_goal(end), make_milestones(5, 5), TODAY)
    assert all(TODAY <= s.planned_date <= end for s in plan.steps)
    assert plan.days == 71
    assert plan.period_end == end


def test_plan_without_steps_is_empty():  # SC-020
    plan = domain.build_plan(make_goal(TODAY + timedelta(days=10)), make_milestones(0), TODAY)
    assert plan.steps == []
    assert not plan.too_tight


def test_plan_without_end_date_uses_the_default_12_weeks():  # SC-025
    plan = domain.build_plan(make_goal(None), make_milestones(10), TODAY)
    assert not plan.has_end_date
    assert plan.days == 84
    assert plan.period_end == TODAY + timedelta(days=83)
    assert all(TODAY <= s.planned_date <= plan.period_end for s in plan.steps)


def test_plan_without_end_date_uses_a_chosen_period():  # SC-026
    plan = domain.build_plan(make_goal(None, period=42), make_milestones(10), TODAY)
    assert plan.days == 42


def test_too_tight_when_more_than_two_steps_per_day():  # SC-023
    end = TODAY + timedelta(days=4)  # five days including today
    assert domain.build_plan(make_goal(end), make_milestones(11), TODAY).too_tight


def test_not_too_tight_with_exactly_two_steps_per_day():  # SC-027
    end = TODAY + timedelta(days=4)
    assert not domain.build_plan(make_goal(end), make_milestones(10), TODAY).too_tight


def test_end_date_today_puts_all_steps_today_and_warns():  # EC-5
    plan = domain.build_plan(make_goal(TODAY), make_milestones(3), TODAY)
    assert {s.planned_date for s in plan.steps} == {TODAY}
    assert plan.too_tight


def test_manual_dates_are_kept_when_the_plan_is_recalculated():  # SC-021, SC-024
    milestones = make_milestones(4)
    manual = TODAY + timedelta(days=5)
    milestones[0]["steps"][1]["planned_date"] = manual
    milestones[0]["steps"][1]["planned_date_is_manual"] = True
    plan = domain.build_plan(make_goal(TODAY + timedelta(days=40)), milestones, TODAY)
    kept = next(s for s in plan.steps if s.id == "s1.2")
    assert kept.planned_date == manual
    assert kept.is_manual
    assert not next(s for s in plan.steps if s.id == "s1.1").is_manual


def test_manual_date_validation():  # SC-022
    end = TODAY + timedelta(days=10)
    assert domain.validate_manual_date((TODAY + timedelta(days=3)).isoformat(), end, TODAY)
    assert domain.validate_manual_date(end.isoformat(), end, TODAY) == end
    assert domain.validate_manual_date(None, end, TODAY) is None  # reset to the proposal
    for bad in (
        (end + timedelta(days=1)).isoformat(),
        (TODAY - timedelta(days=1)).isoformat(),
        "x",
    ):
        with pytest.raises(ValidationError):
            domain.validate_manual_date(bad, end, TODAY)


def test_manual_date_may_lie_beyond_the_period_without_an_end_date():
    far = (TODAY + timedelta(days=400)).isoformat()
    assert domain.validate_manual_date(far, None, TODAY) == TODAY + timedelta(days=400)


@pytest.mark.parametrize("bad", [0, -1, 3651, "6", 1.5, True, None])
def test_planning_period_must_be_a_positive_whole_number_of_days(bad):
    with pytest.raises(ValidationError):
        domain.validate_planning_period(bad)


def test_planning_period_accepts_valid_values():
    assert domain.validate_planning_period(42) == 42
