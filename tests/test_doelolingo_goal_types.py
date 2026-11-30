"""Tests for the goal type (fixed units) and the "filled in on" moment of progress entries."""

import json
import re
import sqlite3
import threading
import urllib.error
import urllib.request
from datetime import date, datetime, timedelta

import pytest

from doelolingo import domain
from doelolingo.domain import ConfirmationRequired, ValidationError
from doelolingo.repository import LATEST_VERSION, MIGRATIONS, SCHEMA, Repository
from doelolingo.server import WEB_DIR, make_server
from doelolingo.service import GoalService

TODAY = date(2026, 11, 30)
YESTERDAY = (TODAY - timedelta(days=1)).isoformat()


@pytest.fixture
def service(tmp_path):
    return GoalService(Repository(tmp_path / "test.db"), today=lambda: TODAY)


def make_goal(service, **overrides):
    return service.create_goal({"title": "Doel", "reason": "Reden", **overrides})[0]


# --- the rules ------------------------------------------------------------------------------


def test_each_goal_type_has_its_unit():
    assert domain.GOAL_TYPES == {
        "sport": "minuten",
        "lezen": "pagina's",
        "sparen": "euro's",
        "anders": None,
    }


def test_a_goal_without_a_type_is_anders():
    cleaned = domain.validate_goal({"title": "T", "reason": "R"}, TODAY)
    assert (cleaned["goal_type"], cleaned["unit"]) == ("anders", None)


@pytest.mark.parametrize(
    "goal_type, unit", [("sport", "minuten"), ("lezen", "pagina's"), ("sparen", "euro's")]
)
def test_a_typed_goal_gets_its_fixed_unit(goal_type, unit):
    cleaned = domain.validate_goal({"title": "T", "reason": "R", "goalType": goal_type}, TODAY)
    assert (cleaned["goal_type"], cleaned["unit"]) == (goal_type, unit)


@pytest.mark.parametrize("bad", ["zwemmen", 5, ["sport"], {"a": 1}])
def test_an_unknown_goal_type_is_rejected(bad):
    with pytest.raises(ValidationError) as caught:
        domain.validate_goal({"title": "T", "reason": "R", "goalType": bad}, TODAY)
    assert "goalType" in caught.value.errors


def test_templates_choose_a_goal_type_in_advance():
    types = {t.id: domain.template_view(t, TODAY)["goalType"] for t in domain.TEMPLATES}
    assert types == {"sportdoel": "sport", "spaardoel": "sparen", "studie": "anders"}


def test_tracking_forces_the_unit_of_a_fixed_type():
    fields = domain.validate_tracking({"goalType": "sport", "unit": "kilometers"})
    assert (fields["goal_type"], fields["unit"]) == ("sport", "minuten")


def test_tracking_allows_a_target_without_a_unit_for_a_fixed_type():
    fields = domain.validate_tracking({"goalType": "sparen", "targetValue": "500"})
    assert fields["target_hundredths"] == 50000 and fields["unit"] == "euro's"


def test_tracking_keeps_the_current_type_when_none_is_given():
    assert domain.validate_tracking({}, current_type="lezen")["unit"] == "pagina's"
    assert domain.validate_tracking({"unit": "km"})["goal_type"] == "anders"


def test_anders_still_takes_a_free_unit_and_needs_one_for_a_target():
    assert domain.validate_tracking({"goalType": "anders", "unit": " km "})["unit"] == "km"
    with pytest.raises(ValidationError):
        domain.validate_tracking({"goalType": "anders", "targetValue": 10})


def test_tracking_rejects_an_unknown_type():
    with pytest.raises(ValidationError) as caught:
        domain.validate_tracking({"goalType": "koken"})
    assert "goalType" in caught.value.errors


# --- the service ----------------------------------------------------------------------------


@pytest.mark.parametrize(
    "goal_type, unit", [("sport", "minuten"), ("lezen", "pagina's"), ("sparen", "euro's")]
)
def test_a_typed_goal_can_log_straight_away(service, goal_type, unit):
    goal = make_goal(service, goalType=goal_type)
    assert (goal["goalType"], goal["unit"], goal["unitIsFixed"]) == (goal_type, unit, True)
    updated = service.log_progress(goal["id"], {"value": "45"})
    assert updated["progress"]["loggedTotal"] == "45"
    assert updated["progress"]["unit"] == unit


def test_a_goal_of_type_anders_still_needs_a_unit_first(service):  # SC-019
    goal = make_goal(service, goalType="anders")
    assert (goal["unit"], goal["unitIsFixed"]) == (None, False)
    with pytest.raises(ValidationError) as caught:
        service.log_progress(goal["id"], {"value": 5})
    assert "unit" in caught.value.errors


def test_a_fixed_unit_cannot_be_overridden(service):
    goal = make_goal(service, goalType="sport")
    updated = service.set_tracking(goal["id"], {"unit": "kilometers"})
    assert updated["unit"] == "minuten" and updated["goalType"] == "sport"


def test_a_target_value_works_with_a_fixed_unit(service):
    goal = make_goal(service, goalType="sparen")
    updated = service.set_tracking(goal["id"], {"targetValue": 1500})
    assert (updated["unit"], updated["targetValue"]) == ("euro's", "1500")


def test_templates_expose_their_goal_type(service):
    assert {t["id"]: t["goalType"] for t in service.templates()} == {
        "sportdoel": "sport",
        "spaardoel": "sparen",
        "studie": "anders",
    }


def test_an_existing_goal_can_get_a_type(service):
    goal = make_goal(service)
    updated = service.set_tracking(goal["id"], {"goalType": "lezen"})
    assert (updated["goalType"], updated["unit"]) == ("lezen", "pagina's")


def test_changing_the_type_changes_the_unit_and_asks_for_confirmation(service):
    goal = make_goal(service)
    service.set_tracking(goal["id"], {"unit": "kilometers"})
    service.log_progress(goal["id"], {"value": 12})
    with pytest.raises(ConfirmationRequired):
        service.set_tracking(goal["id"], {"goalType": "sport"})
    assert service.get_goal(goal["id"])["goalType"] == "anders"  # nothing changed yet
    updated = service.set_tracking(goal["id"], {"goalType": "sport", "confirm": True})
    assert (updated["goalType"], updated["unit"]) == ("sport", "minuten")
    assert updated["progress"]["loggedTotal"] == "12"  # numbers kept, not converted


def test_changing_the_type_without_logged_numbers_needs_no_confirmation(service):
    goal = make_goal(service, goalType="sport")
    assert service.set_tracking(goal["id"], {"goalType": "sparen"})["unit"] == "euro's"


def test_switching_to_a_type_with_the_same_unit_needs_no_confirmation(service):
    goal = make_goal(service)
    service.set_tracking(goal["id"], {"unit": "minuten"})
    service.log_progress(goal["id"], {"value": 30})
    assert service.set_tracking(goal["id"], {"goalType": "sport"})["goalType"] == "sport"


def test_switching_to_anders_without_a_unit_asks_for_confirmation(service):
    goal = make_goal(service, goalType="sport")
    service.log_progress(goal["id"], {"value": 30})
    with pytest.raises(ConfirmationRequired):
        service.set_tracking(goal["id"], {"goalType": "anders"})
    updated = service.set_tracking(goal["id"], {"goalType": "anders", "confirm": True})
    assert updated["unit"] is None and updated["unitIsFixed"] is False


def test_a_goal_made_from_a_template_gets_its_type(service):
    template = next(t for t in service.templates() if t["id"] == "spaardoel")
    goal = make_goal(
        service,
        templateId="spaardoel",
        goalType=template["goalType"],
        milestones=template["milestones"],
    )
    assert (goal["goalType"], goal["unit"]) == ("sparen", "euro's")


# --- when an entry was filled in ------------------------------------------------------------


def test_an_entry_shows_when_it_was_filled_in(service):
    goal = make_goal(service, goalType="sport")
    updated = service.log_progress(goal["id"], {"value": 30, "date": YESTERDAY})
    [entry] = updated["entries"]
    assert entry["date"] == YESTERDAY  # the day it happened
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}", entry["filledInAt"])
    filled_in = datetime.fromisoformat(entry["filledInAt"])
    assert abs(datetime.now() - filled_in) < timedelta(minutes=1)  # when it was entered


def test_a_step_entry_and_a_done_step_also_carry_a_moment(service):
    goal = make_goal(service, milestones=[{"title": "M", "steps": [{"title": "S"}]}])
    step_id = goal["milestones"][0]["steps"][0]["id"]
    service.mark_step_done(step_id)
    updated = service.add_step_entry(step_id, {"note": "Goed"})
    assert updated["entries"][0]["filledInAt"]
    assert updated["milestones"][0]["steps"][0]["completedAt"]


# --- upgrading older databases --------------------------------------------------------------


def test_the_latest_version_is_three():
    assert LATEST_VERSION == 3 and set(MIGRATIONS) == {2, 3}


def test_a_spec_002_database_gets_the_goal_type_column(tmp_path):
    path = tmp_path / "v2.db"
    with sqlite3.connect(path) as conn:  # a database as it was before goal types existed
        conn.executescript(SCHEMA)
        for statement in MIGRATIONS[2]:
            conn.execute(statement)
        conn.execute("PRAGMA user_version = 2")
        conn.execute(
            "INSERT INTO goals (id, title, reason, unit, created_at)"
            " VALUES ('g1', 'Oud', 'R', 'kilometers', 'x')"
        )
    goal = GoalService(Repository(path), today=lambda: TODAY).get_goal("g1")
    assert (goal["goalType"], goal["unit"]) == ("anders", "kilometers")  # keeps its own unit
    with sqlite3.connect(path) as conn:
        assert conn.execute("PRAGMA user_version").fetchone()[0] == LATEST_VERSION


# --- HTTP and the page ----------------------------------------------------------------------


@pytest.fixture
def base_url(tmp_path):
    server = make_server(GoalService(Repository(tmp_path / "http.db"), today=lambda: TODAY))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()
    server.server_close()
    thread.join(timeout=5)


def call(base_url, method, path, body=None):
    data = None if body is None else json.dumps(body).encode()
    request = urllib.request.Request(base_url + path, data=data, method=method)
    request.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(request) as response:
            return response.status, json.loads(response.read() or b"null")
    except urllib.error.HTTPError as error:
        return error.code, json.loads(error.read() or b"null")


def test_goal_type_over_http(base_url):
    status, goal = call(
        base_url, "POST", "/api/goals", {"title": "Lezen", "reason": "R", "goalType": "lezen"}
    )
    assert status == 201 and (goal["goalType"], goal["unit"]) == ("lezen", "pagina's")

    status, goal = call(base_url, "PUT", f"/api/goals/{goal['id']}/tracking", {"goalType": "sport"})
    assert status == 200 and goal["unit"] == "minuten"

    status, body = call(base_url, "PUT", f"/api/goals/{goal['id']}/tracking", {"goalType": "koken"})
    assert status == 400 and "goalType" in body["errors"]

    status, body = call(
        base_url, "POST", "/api/goals", {"title": "T", "reason": "R", "goalType": "koken"}
    )
    assert status == 400 and "goalType" in body["errors"]


def test_templates_over_http_have_a_goal_type(base_url):
    _, templates = call(base_url, "GET", "/api/templates")
    assert [t["goalType"] for t in templates] == ["sport", "sparen", "anders"]


def test_the_page_lists_the_same_goal_types_and_units_as_python():
    html = (WEB_DIR / "index.html").read_text(encoding="utf-8")
    found = re.findall(r'\{ id: "(\w+)", label: "\w+", unit: (null|"[^"]+")', html)
    in_page = {goal_type: None if unit == "null" else unit.strip('"') for goal_type, unit in found}
    assert in_page == domain.GOAL_TYPES


def test_the_page_shows_the_goal_type_and_the_filled_in_moment():
    html = (WEB_DIR / "index.html").read_text(encoding="utf-8")
    for text in ("Soort doel", "Ingevuld op", "Afgevinkt op"):
        assert text in html
