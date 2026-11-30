"""Tests for docs/specs/002-voortgang-bijhouden.md."""

import json
import sqlite3
import threading
import urllib.error
import urllib.request
from datetime import date, timedelta

import pytest

from doelolingo import domain
from doelolingo.domain import ConfirmationRequired, NotFoundError, ValidationError
from doelolingo.repository import LATEST_VERSION, SCHEMA, Repository
from doelolingo.server import make_server
from doelolingo.service import GoalService

TODAY = date(2026, 11, 30)
YESTERDAY = (TODAY - timedelta(days=1)).isoformat()
TOMORROW = (TODAY + timedelta(days=1)).isoformat()


# --- domain: numbers ------------------------------------------------------------------------


def amount(value):
    errors = {}
    result = domain.parse_amount(errors, "value", "Het getal", value)
    return result, errors


@pytest.mark.parametrize(
    "value, hundredths",
    [("12", 1200), (12, 1200), ("8,5", 850), ("8.5", 850), (8.5, 850), (" 3 ", 300), ("0,05", 5)],
)
def test_valid_amounts_become_hundredths(value, hundredths):  # SC-005, SC-006, EC-2
    assert amount(value) == (hundredths, {})


@pytest.mark.parametrize("value", [None, ""])
def test_empty_amount_is_no_amount(value):
    assert amount(value) == (None, {})


@pytest.mark.parametrize("value", ["veel", "1,2,3", "8 5", "nan", "inf", True, [1], {"a": 1}])
def test_non_numbers_are_rejected(value):  # SC-008
    result, errors = amount(value)
    assert result is None and "moet een getal zijn" in errors["value"]


@pytest.mark.parametrize("value", [0, "0", -3, "-0,5"])
def test_zero_and_negative_are_rejected(value):  # SC-009
    result, errors = amount(value)
    assert result is None and "groter zijn dan nul" in errors["value"]


def test_more_than_two_decimals_is_rejected_not_rounded():  # EC-3
    result, errors = amount("8,555")
    assert result is None and "twee decimalen" in errors["value"]


def test_amount_limit():  # EC-4
    assert amount(1_000_000)[0] == 100_000_000
    result, errors = amount("1000000,01")
    assert result is None and "1.000.000" in errors["value"]


@pytest.mark.parametrize(
    "hundredths, text",
    [(2050, "20.5"), (1200, "12"), (855, "8.55"), (5, "0.05"), (0, "0"), (None, None)],
)
def test_amounts_are_formatted_without_trailing_zeros(hundredths, text):
    assert domain.format_amount(hundredths) == text


def test_sums_have_no_floating_point_errors():  # NFR-005
    total = amount("0,1")[0] + amount("0,2")[0]
    assert domain.format_amount(total) == "0.3"  # 0.1 + 0.2 is 0.30000000000000004 as floats


# --- domain: tracking, entries, percentage --------------------------------------------------


def test_tracking_trims_the_unit_and_allows_no_unit():
    assert domain.validate_tracking({"unit": "  kilometers "})["unit"] == "kilometers"
    assert domain.validate_tracking({"unit": "   "})["unit"] is None
    assert domain.validate_tracking({})["unit"] is None


def test_target_value_needs_a_unit():
    with pytest.raises(ValidationError) as caught:
        domain.validate_tracking({"targetValue": 100})
    assert "targetValue" in caught.value.errors
    assert (
        domain.validate_tracking({"unit": "km", "targetValue": "100"})["target_hundredths"] == 10000
    )


def test_unit_must_be_text_and_not_too_long():
    for bad in (5, "x" * 51):
        with pytest.raises(ValidationError):
            domain.validate_tracking({"unit": bad})


def test_log_entry_defaults_to_today_and_allows_the_past():  # SC-005, SC-006
    assert domain.validate_log_entry({"value": 12}, TODAY)["entry_date"] == TODAY
    assert domain.validate_log_entry({"value": 12, "date": YESTERDAY}, TODAY)["entry_date"] == (
        TODAY - timedelta(days=1)
    )
    assert domain.validate_log_entry({"value": 12, "date": TODAY.isoformat()}, TODAY)


def test_log_entry_rejects_a_future_date():  # SC-007
    with pytest.raises(ValidationError) as caught:
        domain.validate_log_entry({"value": 5, "date": TOMORROW}, TODAY)
    assert "date" in caught.value.errors


def test_log_entry_needs_a_number():
    with pytest.raises(ValidationError) as caught:
        domain.validate_log_entry({"note": "alleen een notitie"}, TODAY)
    assert "value" in caught.value.errors


def test_note_and_mood_are_optional_on_a_log_entry():  # SC-014
    entry = domain.validate_log_entry({"value": 12}, TODAY)
    assert entry["note"] is None and entry["mood"] is None


def test_note_limits():  # SC-012, EC-8
    assert domain.validate_log_entry({"value": 1, "note": "x" * 500}, TODAY)["note"] == "x" * 500
    with pytest.raises(ValidationError):
        domain.validate_log_entry({"value": 1, "note": "x" * 501}, TODAY)
    assert domain.validate_log_entry({"value": 1, "note": "   "}, TODAY)["note"] is None


def test_mood_must_come_from_the_fixed_set():  # SC-013
    assert domain.MOODS == ("zeer slecht", "slecht", "neutraal", "goed", "zeer goed")
    assert domain.validate_log_entry({"value": 1, "mood": "goed"}, TODAY)["mood"] == "goed"
    with pytest.raises(ValidationError):
        domain.validate_log_entry({"value": 1, "mood": "fantastisch"}, TODAY)


def test_step_entry_needs_a_note_or_a_mood():  # EC-8, EC-9
    assert domain.validate_step_entry({"mood": "goed"}, TODAY)["note"] is None
    assert domain.validate_step_entry({"note": "Fijn"}, TODAY)["mood"] is None
    for empty in ({}, {"note": "   "}, {"note": "", "mood": ""}):
        with pytest.raises(ValidationError):
            domain.validate_step_entry(empty, TODAY)


@pytest.mark.parametrize(
    "done, total, percent",
    [(5, 20, 25), (6, 20, 30), (0, 0, 0), (1, 3, 33), (2, 3, 66), (3, 3, 100)],
)
def test_progress_is_rounded_down(done, total, percent):  # SC-016, SC-017, SC-018
    assert domain.progress_percent(done, total) == percent


# --- service --------------------------------------------------------------------------------


@pytest.fixture
def service(tmp_path):
    return GoalService(Repository(tmp_path / "test.db"), today=lambda: TODAY)


def make_goal(service, steps=2, **overrides):
    data = {
        "title": "Dertig keer zwemmen dit jaar",
        "reason": "Fitter worden",
        "milestones": [
            {"title": "Tien keer", "steps": [{"title": f"Stap {i}"} for i in range(steps)]}
        ],
        **overrides,
    }
    return service.create_goal(data)[0]


def step_ids(goal):
    return [s["id"] for m in goal["milestones"] for s in m["steps"]]


def test_a_new_goal_has_no_progress(service):  # SC-018
    goal = make_goal(service, steps=0)
    assert goal["progress"] == {
        "doneSteps": 0,
        "totalSteps": 0,
        "percent": 0,
        "loggedTotal": "0",
        "targetValue": None,
        "unit": None,
    }


def test_marking_a_step_done(service):  # SC-001
    goal = make_goal(service)
    updated = service.mark_step_done(step_ids(goal)[0])
    step = updated["milestones"][0]["steps"][0]
    assert step["done"] and step["completedAt"]
    assert updated["progress"]["doneSteps"] == 1
    assert not updated["milestones"][0]["steps"][1]["done"]


def test_marking_twice_keeps_one_moment(service, tmp_path):  # EC-1
    goal = make_goal(service)
    step_id = step_ids(goal)[0]
    service.mark_step_done(step_id)
    with sqlite3.connect(tmp_path / "test.db") as conn:
        conn.execute(
            "UPDATE steps SET completed_at = '2020-01-01T10:00:00' WHERE id = ?", (step_id,)
        )
    updated = service.mark_step_done(step_id)
    assert updated["milestones"][0]["steps"][0]["completedAt"] == "2020-01-01T10:00:00"


def test_undoing_done_keeps_the_notes(service):  # SC-002
    goal = make_goal(service)
    step_id = step_ids(goal)[0]
    service.mark_step_done(step_id)
    service.add_step_entry(step_id, {"note": "Lekker gezwommen", "mood": "goed"})
    updated = service.mark_step_open(step_id)
    step = updated["milestones"][0]["steps"][0]
    assert not step["done"] and step["completedAt"] is None
    assert [e["note"] for e in updated["entries"]] == ["Lekker gezwommen"]


def test_progress_follows_the_steps(service):  # SC-016, SC-017
    goal = make_goal(service, steps=20)
    ids = step_ids(goal)
    for step_id in ids[:5]:
        updated = service.mark_step_done(step_id)
    assert updated["progress"]["percent"] == 25
    assert service.mark_step_done(ids[5])["progress"]["percent"] == 30
    assert service.mark_step_open(ids[5])["progress"]["percent"] == 25


def test_all_steps_done_is_100_percent(service):  # EC-5, EC-6
    goal = make_goal(service, steps=2)
    for step_id in step_ids(goal):
        updated = service.mark_step_done(step_id)
    assert updated["progress"]["percent"] == 100
    grown = service.add_step(goal["milestones"][0]["id"], {"title": "Nog een"})
    assert grown["progress"]["percent"] == 66


def test_goal_list_shows_progress(service):  # SC-015
    goal = make_goal(service, steps=4)
    service.mark_step_done(step_ids(goal)[0])
    [summary] = service.list_goals()
    assert (summary["doneStepCount"], summary["stepCount"], summary["percent"]) == (1, 4, 25)


def test_note_and_mood_on_a_completed_step(service):  # SC-011, SC-013
    goal = make_goal(service)
    step_id = step_ids(goal)[0]
    service.mark_step_done(step_id)
    updated = service.add_step_entry(step_id, {"mood": "goed"})  # EC-9: a mood without a note
    [entry] = updated["entries"]
    assert entry["mood"] == "goed" and entry["note"] is None and entry["value"] is None
    assert entry["stepTitle"] == "Stap 0" and entry["date"] == TODAY.isoformat()


def test_note_on_an_open_step_is_refused(service):
    goal = make_goal(service)
    with pytest.raises(ValidationError) as caught:
        service.add_step_entry(step_ids(goal)[0], {"note": "te vroeg"})
    assert "step" in caught.value.errors


def test_setting_the_unit_and_target(service):  # SC-004
    goal = make_goal(service)
    updated = service.set_tracking(goal["id"], {"unit": "kilometers", "targetValue": 100})
    assert (updated["unit"], updated["targetValue"]) == ("kilometers", "100")
    assert updated["progress"]["unit"] == "kilometers"


def test_logging_numbers_and_the_total(service):  # SC-005, SC-006, SC-010
    goal = make_goal(service)
    service.set_tracking(goal["id"], {"unit": "kilometers", "targetValue": 100})
    service.log_progress(goal["id"], {"value": 12})
    updated = service.log_progress(goal["id"], {"value": "8,5", "date": YESTERDAY})
    assert updated["progress"]["loggedTotal"] == "20.5"
    assert updated["progress"]["targetValue"] == "100"
    assert [(e["value"], e["date"]) for e in updated["entries"]] == [
        ("12", TODAY.isoformat()),
        ("8.5", YESTERDAY),
    ]  # newest day first


def test_logged_numbers_do_not_change_the_percentage(service):  # FR-013
    goal = make_goal(service, steps=4)
    service.set_tracking(goal["id"], {"unit": "km", "targetValue": 10})
    updated = service.log_progress(goal["id"], {"value": 10})
    assert updated["progress"]["percent"] == 0


def test_a_log_entry_can_carry_a_note_and_mood(service):  # SC-011, SC-013
    goal = make_goal(service)
    service.set_tracking(goal["id"], {"unit": "km"})
    updated = service.log_progress(
        goal["id"], {"value": 12, "note": "Lekker tempo, wel zwaar tegenwind", "mood": "goed"}
    )
    entry = updated["entries"][0]
    assert entry["note"].startswith("Lekker tempo") and entry["mood"] == "goed"


@pytest.mark.parametrize(
    "bad",
    [{"value": 5, "date": TOMORROW}, {"value": "veel"}, {"value": 0}, {"value": -3}, {}],
)
def test_invalid_log_entries_are_not_stored(service, bad):  # SC-007, SC-008, SC-009
    goal = make_goal(service)
    service.set_tracking(goal["id"], {"unit": "km"})
    with pytest.raises(ValidationError):
        service.log_progress(goal["id"], bad)
    assert service.get_goal(goal["id"])["entries"] == []


def test_logging_needs_a_unit_first(service):  # SC-019
    goal = make_goal(service)
    with pytest.raises(ValidationError) as caught:
        service.log_progress(goal["id"], {"value": 5})
    assert "unit" in caught.value.errors
    assert service.get_goal(goal["id"])["entries"] == []


def test_changing_the_unit_with_logged_numbers_needs_confirmation(service):  # SC-020
    goal = make_goal(service)
    service.set_tracking(goal["id"], {"unit": "kilometers"})
    service.log_progress(goal["id"], {"value": "20,5"})
    with pytest.raises(ConfirmationRequired):
        service.set_tracking(goal["id"], {"unit": "mijl"})
    assert service.get_goal(goal["id"])["unit"] == "kilometers"  # nothing changed yet
    updated = service.set_tracking(goal["id"], {"unit": "mijl", "confirm": True})
    assert updated["unit"] == "mijl" and updated["progress"]["loggedTotal"] == "20.5"


def test_removing_the_unit_with_logged_numbers_needs_confirmation(service):
    goal = make_goal(service)
    service.set_tracking(goal["id"], {"unit": "km"})
    service.log_progress(goal["id"], {"value": 5})
    with pytest.raises(ConfirmationRequired):
        service.set_tracking(goal["id"], {})


def test_changing_the_unit_without_logged_numbers_needs_no_confirmation(service):
    goal = make_goal(service)
    service.set_tracking(goal["id"], {"unit": "kilometers"})
    assert service.set_tracking(goal["id"], {"unit": "mijl"})["unit"] == "mijl"


def test_changing_only_the_target_needs_no_confirmation(service):
    goal = make_goal(service)
    service.set_tracking(goal["id"], {"unit": "km", "targetValue": 50})
    service.log_progress(goal["id"], {"value": 5})
    assert (
        service.set_tracking(goal["id"], {"unit": "km", "targetValue": 80})["targetValue"] == "80"
    )


def test_deleting_a_done_step_keeps_its_notes(service):  # EC-7
    goal = make_goal(service, steps=2)
    step_id = step_ids(goal)[0]
    service.mark_step_done(step_id)
    service.add_step_entry(step_id, {"note": "Dit blijft staan"})
    updated = service.delete_step(step_id)
    assert updated["progress"]["totalSteps"] == 1 and updated["progress"]["doneSteps"] == 0
    [entry] = updated["entries"]
    assert entry["note"] == "Dit blijft staan" and entry["stepId"] is None


def test_deleting_a_milestone_keeps_the_notes_of_its_steps(service):
    goal = make_goal(service)
    step_id = step_ids(goal)[0]
    service.mark_step_done(step_id)
    service.add_step_entry(step_id, {"note": "Blijft"})
    updated = service.delete_milestone(goal["milestones"][0]["id"])
    assert [e["note"] for e in updated["entries"]] == ["Blijft"]


def test_unknown_ids_are_not_found(service):
    missing = "00000000-0000-0000-0000-000000000000"
    for call in (
        lambda: service.mark_step_done(missing),
        lambda: service.mark_step_open(missing),
        lambda: service.add_step_entry(missing, {"note": "x"}),
        lambda: service.log_progress(missing, {"value": 1}),
        lambda: service.set_tracking(missing, {"unit": "km"}),
    ):
        with pytest.raises(NotFoundError):
            call()


def test_markup_in_notes_is_stored_literally(service):  # NFR-004
    goal = make_goal(service)
    service.set_tracking(goal["id"], {"unit": "km"})
    nasty = '<img src=x onerror="alert(1)">'
    updated = service.log_progress(goal["id"], {"value": 1, "note": nasty})
    assert updated["entries"][0]["note"] == nasty


# --- upgrading a database from spec 001 -----------------------------------------------------


def test_a_fresh_database_has_the_latest_version(tmp_path):
    Repository(tmp_path / "new.db")
    with sqlite3.connect(tmp_path / "new.db") as conn:
        assert conn.execute("PRAGMA user_version").fetchone()[0] == LATEST_VERSION


def test_a_database_from_spec_001_is_upgraded_without_losing_data(tmp_path):
    path = tmp_path / "old.db"
    with sqlite3.connect(path) as conn:  # exactly what spec 001 created: version 0
        conn.executescript(SCHEMA)
        conn.execute(
            "INSERT INTO goals (id, title, reason, created_at)"
            " VALUES ('g1', 'Oud doel', 'Reden', 'x')"
        )
        conn.execute(
            "INSERT INTO milestones (id, goal_id, title, position)"
            " VALUES ('m1', 'g1', 'Mijlpaal', 1)"
        )
        conn.execute(
            "INSERT INTO steps (id, milestone_id, title, position) VALUES ('s1', 'm1', 'Stap', 1)"
        )
        assert conn.execute("PRAGMA user_version").fetchone()[0] == 0

    repo = Repository(path)
    service = GoalService(repo, today=lambda: TODAY)
    goal = service.get_goal("g1")
    assert goal["title"] == "Oud doel" and goal["unit"] is None
    assert goal["milestones"][0]["steps"][0]["done"] is False
    # the new features work on the old data
    assert service.mark_step_done("s1")["progress"]["percent"] == 100
    service.set_tracking("g1", {"unit": "km"})
    assert service.log_progress("g1", {"value": 3})["progress"]["loggedTotal"] == "3"
    with sqlite3.connect(path) as conn:
        assert conn.execute("PRAGMA user_version").fetchone()[0] == LATEST_VERSION


def test_opening_an_upgraded_database_again_is_harmless(tmp_path):
    path = tmp_path / "again.db"
    first = Repository(path)
    goal_id, _ = first.create_goal(
        {
            "title": "T",
            "reason": "R",
            "end_date": None,
            "template_id": None,
            "goal_type": "anders",
            "unit": None,
            "client_token": None,
            "milestones": [],
        }
    )
    assert Repository(path).get_goal(goal_id)["title"] == "T"


# --- HTTP API -------------------------------------------------------------------------------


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


@pytest.fixture
def goal(base_url):
    _, created = call(
        base_url,
        "POST",
        "/api/goals",
        {
            "title": "Zwemmen",
            "reason": "Fit",
            "milestones": [{"title": "M", "steps": [{"title": "A"}, {"title": "B"}]}],
        },
    )
    return created


def test_tick_and_untick_over_http(base_url, goal):  # SC-001, SC-002
    step_id = goal["milestones"][0]["steps"][0]["id"]
    status, ticked = call(base_url, "POST", f"/api/steps/{step_id}/done")
    assert status == 200 and ticked["progress"]["percent"] == 50
    status, open_again = call(base_url, "DELETE", f"/api/steps/{step_id}/done")
    assert status == 200 and open_again["progress"]["percent"] == 0


def test_step_entry_over_http(base_url, goal):  # SC-011, SC-013
    step_id = goal["milestones"][0]["steps"][0]["id"]
    status, body = call(base_url, "POST", f"/api/steps/{step_id}/progress", {"note": "Te vroeg"})
    assert status == 400 and "step" in body["errors"]
    call(base_url, "POST", f"/api/steps/{step_id}/done")
    status, body = call(
        base_url, "POST", f"/api/steps/{step_id}/progress", {"note": "Goed", "mood": "goed"}
    )
    assert status == 201 and body["entries"][0]["mood"] == "goed"


def test_tracking_and_logging_over_http(base_url, goal):  # SC-004, SC-005, SC-010, SC-019
    status, body = call(base_url, "POST", f"/api/goals/{goal['id']}/progress", {"value": 5})
    assert status == 400 and "unit" in body["errors"]

    status, body = call(
        base_url,
        "PUT",
        f"/api/goals/{goal['id']}/tracking",
        {"unit": "kilometers", "targetValue": 100},
    )
    assert status == 200 and body["unit"] == "kilometers"

    status, body = call(base_url, "POST", f"/api/goals/{goal['id']}/progress", {"value": "12"})
    assert status == 201
    status, body = call(
        base_url, "POST", f"/api/goals/{goal['id']}/progress", {"value": "8,5", "date": YESTERDAY}
    )
    assert body["progress"]["loggedTotal"] == "20.5"

    status, body = call(
        base_url, "POST", f"/api/goals/{goal['id']}/progress", {"value": 5, "date": TOMORROW}
    )
    assert status == 400 and "date" in body["errors"]


def test_unit_change_asks_for_confirmation_over_http(base_url, goal):  # SC-020
    path = f"/api/goals/{goal['id']}/tracking"
    call(base_url, "PUT", path, {"unit": "kilometers"})
    call(base_url, "POST", f"/api/goals/{goal['id']}/progress", {"value": 20.5})

    status, body = call(base_url, "PUT", path, {"unit": "mijl"})
    assert status == 409 and "niet omgerekend" in body["needsConfirmation"]

    status, body = call(base_url, "PUT", path, {"unit": "mijl", "confirm": True})
    assert status == 200 and body["unit"] == "mijl"


def test_goal_list_has_progress_over_http(base_url, goal):  # SC-015
    call(base_url, "POST", f"/api/steps/{goal['milestones'][0]['steps'][0]['id']}/done")
    status, goals = call(base_url, "GET", "/api/goals")
    assert status == 200 and goals[0]["percent"] == 50 and goals[0]["doneStepCount"] == 1


# --- the page -------------------------------------------------------------------------------


def test_page_has_the_progress_screens():
    from doelolingo.server import WEB_DIR

    html = (WEB_DIR / "index.html").read_text(encoding="utf-8")
    for text in ("Voortgang loggen", "progressbar", 'type: "checkbox"', "Stemming", "Notitie"):
        assert text in html
