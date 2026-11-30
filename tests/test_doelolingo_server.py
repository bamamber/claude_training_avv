import json
import re
import threading
import urllib.error
import urllib.request
from datetime import date, timedelta
from pathlib import Path

import pytest

from doelolingo.repository import Repository
from doelolingo.server import WEB_DIR, make_server
from doelolingo.service import GoalService

TODAY = date(2026, 11, 30)
INDEX_HTML = WEB_DIR / "index.html"


@pytest.fixture
def base_url(tmp_path):
    service = GoalService(Repository(tmp_path / "test.db"), today=lambda: TODAY)
    server = make_server(service)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()
    server.server_close()
    thread.join(timeout=5)


def call(base_url, method, path, body=None, raw=None):
    data = raw if raw is not None else (None if body is None else json.dumps(body).encode())
    request = urllib.request.Request(base_url + path, data=data, method=method)
    request.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(request) as response:
            return response.status, json.loads(response.read() or b"null")
    except urllib.error.HTTPError as error:
        return error.code, json.loads(error.read() or b"null")


def new_goal(base_url, **overrides):
    body = {
        "title": "Dertig keer zwemmen",
        "reason": "Fitter worden",
        "endDate": (TODAY + timedelta(days=60)).isoformat(),
        "milestones": [{"title": "Tien keer", "steps": [{"title": "Eerste"}, {"title": "Tweede"}]}],
        **overrides,
    }
    return call(base_url, "POST", "/api/goals", body)


def test_home_page_is_served(base_url):
    with urllib.request.urlopen(base_url + "/") as response:
        html = response.read().decode()
        assert response.status == 200
        assert response.headers["Content-Type"].startswith("text/html")
    assert "<title>Doelolingo</title>" in html


def test_create_and_read_a_goal(base_url):  # SC-001
    status, goal = new_goal(base_url)
    assert status == 201
    status, same = call(base_url, "GET", f"/api/goals/{goal['id']}")
    assert status == 200 and same == goal
    status, goals = call(base_url, "GET", "/api/goals")
    assert status == 200 and [g["title"] for g in goals] == ["Dertig keer zwemmen"]


def test_invalid_goal_returns_field_errors(base_url):  # SC-002, SC-003, SC-005
    status, body = new_goal(
        base_url, title=" ", reason="", endDate=(TODAY - timedelta(days=1)).isoformat()
    )
    assert status == 400
    assert set(body["errors"]) == {"title", "reason", "endDate"}
    assert call(base_url, "GET", "/api/goals") == (200, [])


def test_same_form_submitted_twice_returns_the_same_goal(base_url):  # EC-3
    status_1, first = new_goal(base_url, clientToken="abc")
    status_2, second = new_goal(base_url, clientToken="abc")
    assert (status_1, status_2) == (201, 200)
    assert first["id"] == second["id"]
    assert len(call(base_url, "GET", "/api/goals")[1]) == 1


def test_templates_endpoint(base_url):  # SC-015
    status, templates = call(base_url, "GET", "/api/templates")
    assert status == 200
    assert [t["name"] for t in templates] == ["Sportdoel", "Spaardoel", "Studie"]


def test_milestone_and_step_lifecycle(base_url):  # SC-008 to SC-012
    _, goal = new_goal(base_url)
    goal_id = goal["id"]
    milestone_id = goal["milestones"][0]["id"]

    status, goal = call(
        base_url, "POST", f"/api/goals/{goal_id}/milestones", {"title": "Twintig keer"}
    )
    assert status == 201 and len(goal["milestones"]) == 2

    status, goal = call(
        base_url, "POST", f"/api/milestones/{milestone_id}/steps", {"title": "Derde"}
    )
    assert status == 201 and len(goal["milestones"][0]["steps"]) == 3

    step_id = goal["milestones"][0]["steps"][0]["id"]
    status, goal = call(base_url, "PATCH", f"/api/steps/{step_id}", {"title": "Anders"})
    assert status == 200 and goal["milestones"][0]["steps"][0]["title"] == "Anders"

    ids = [m["id"] for m in goal["milestones"]]
    status, goal = call(
        base_url, "POST", f"/api/goals/{goal_id}/milestones/reorder", {"order": ids[::-1]}
    )
    assert status == 200 and [m["id"] for m in goal["milestones"]] == ids[::-1]

    status, goal = call(base_url, "DELETE", f"/api/milestones/{milestone_id}")
    assert status == 200 and [m["title"] for m in goal["milestones"]] == ["Twintig keer"]


def test_step_without_title_is_rejected(base_url):  # SC-010
    _, goal = new_goal(base_url)
    status, body = call(
        base_url, "POST", f"/api/milestones/{goal['milestones'][0]['id']}/steps", {"title": ""}
    )
    assert status == 400 and "title" in body["errors"]


def test_plan_and_manual_dates(base_url):  # SC-019, SC-021, SC-022
    _, goal = new_goal(base_url)
    status, plan = call(base_url, "GET", f"/api/goals/{goal['id']}/plan")
    assert status == 200 and len(plan["steps"]) == 2

    step_id = plan["steps"][0]["id"]
    chosen = (TODAY + timedelta(days=5)).isoformat()
    status, plan = call(base_url, "PUT", f"/api/steps/{step_id}/planned-date", {"date": chosen})
    assert status == 200 and plan["steps"][0]["plannedDate"] == chosen

    late = (TODAY + timedelta(days=61)).isoformat()
    status, body = call(base_url, "PUT", f"/api/steps/{step_id}/planned-date", {"date": late})
    assert status == 400 and "date" in body["errors"]


def test_planning_period_endpoint(base_url):  # SC-026
    _, goal = new_goal(base_url, endDate=None)
    status, plan = call(base_url, "PUT", f"/api/goals/{goal['id']}/planning-period", {"days": 42})
    assert status == 200 and plan["days"] == 42


def test_unknown_goal_and_unknown_path_return_404(base_url):
    assert call(base_url, "GET", "/api/goals/00000000-0000-0000-0000-000000000000")[0] == 404
    assert call(base_url, "GET", "/api/niets")[0] == 404
    assert call(base_url, "DELETE", "/api/goals")[0] == 404


def test_broken_json_returns_400_and_stores_nothing(base_url):  # NFR-004
    status, body = call(base_url, "POST", "/api/goals", raw=b"{kapot")
    assert status == 400 and "error" in body
    assert call(base_url, "GET", "/api/goals") == (200, [])


def test_oversized_body_is_refused(base_url):
    status, _ = call(base_url, "POST", "/api/goals", raw=b" " * 1_000_001)
    assert status == 413


def test_non_object_body_is_a_validation_error(base_url):
    status, body = call(base_url, "POST", "/api/goals", raw=b'["geen", "object"]')
    assert status == 400 and "errors" in body


def test_unicode_survives_the_round_trip(base_url):
    status, goal = new_goal(base_url, title="Café ☕ ontbijt", reason="Één nieuwe gewoonte")
    assert status == 201
    assert call(base_url, "GET", f"/api/goals/{goal['id']}")[1]["title"] == "Café ☕ ontbijt"


# --- the page itself ------------------------------------------------------------------------


def test_page_never_writes_user_text_as_html():  # NFR-005
    html = INDEX_HTML.read_text(encoding="utf-8")
    script = html[html.index("<script>") :]
    assert not re.search(r"innerHTML|outerHTML|insertAdjacentHTML|document\.write", script)


def test_page_content_is_only_replaced_through_the_null_safe_helper():
    # Passing null to replaceChildren writes the text "null" on the page, so only render() may
    # call it, and render() filters the empty slots out.
    html = INDEX_HTML.read_text(encoding="utf-8")
    assert html.count("app.replaceChildren(") == 1
    assert "nodes.filter(" in html[html.index("function render(") :][:300]


def test_page_covers_the_spec_screens():
    html = Path(INDEX_HTML).read_text(encoding="utf-8")
    for text in (
        "Nieuw doel",
        "Begin met een sjabloon",
        "Einddatum (optioneel)",
        "Planning",
        "Mijlpalen en stappen",
    ):
        assert text in html
