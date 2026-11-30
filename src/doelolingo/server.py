"""Local web server: a small JSON API plus the single-page UI. Standard library only.

Start it with the `doelolingo` command. It only listens on 127.0.0.1, so the data stays on
this computer (NFR-006).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import webbrowser
from collections.abc import Callable
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from doelolingo.domain import ConfirmationRequired, NotFoundError, ValidationError
from doelolingo.repository import Repository
from doelolingo.service import GoalService

WEB_DIR = Path(__file__).with_name("web")
DEFAULT_DB = Path.home() / ".doelolingo" / "doelolingo.db"
MAX_BODY_BYTES = 1_000_000

ID = r"([0-9a-fA-F-]{36})"

# (method, path pattern, handler). A handler gets the service, the captured ids and the JSON body
# and returns (status, payload).
Handler = Callable[[GoalService, tuple[str, ...], Any], tuple[int, Any]]

ROUTES: list[tuple[str, re.Pattern[str], Handler]] = []


def route(method: str, pattern: str) -> Callable[[Handler], Handler]:
    def register(handler: Handler) -> Handler:
        ROUTES.append((method, re.compile(f"^{pattern}$"), handler))
        return handler

    return register


@route("GET", "/api/templates")
def _templates(svc: GoalService, ids: tuple[str, ...], body: Any) -> tuple[int, Any]:
    return 200, svc.templates()


@route("GET", "/api/goals")
def _list_goals(svc: GoalService, ids: tuple[str, ...], body: Any) -> tuple[int, Any]:
    return 200, svc.list_goals()


@route("POST", "/api/goals")
def _create_goal(svc: GoalService, ids: tuple[str, ...], body: Any) -> tuple[int, Any]:
    goal, created = svc.create_goal(body)
    return (201 if created else 200), goal


@route("GET", f"/api/goals/{ID}")
def _get_goal(svc: GoalService, ids: tuple[str, ...], body: Any) -> tuple[int, Any]:
    return 200, svc.get_goal(ids[0])


@route("GET", f"/api/goals/{ID}/plan")
def _plan(svc: GoalService, ids: tuple[str, ...], body: Any) -> tuple[int, Any]:
    return 200, svc.plan(ids[0])


@route("PUT", f"/api/goals/{ID}/planning-period")
def _planning_period(svc: GoalService, ids: tuple[str, ...], body: Any) -> tuple[int, Any]:
    return 200, svc.set_planning_period(ids[0], body)


@route("POST", f"/api/goals/{ID}/milestones")
def _add_milestone(svc: GoalService, ids: tuple[str, ...], body: Any) -> tuple[int, Any]:
    return 201, svc.add_milestone(ids[0], body)


@route("POST", f"/api/goals/{ID}/milestones/reorder")
def _reorder_milestones(svc: GoalService, ids: tuple[str, ...], body: Any) -> tuple[int, Any]:
    return 200, svc.reorder_milestones(ids[0], body)


@route("PATCH", f"/api/milestones/{ID}")
def _update_milestone(svc: GoalService, ids: tuple[str, ...], body: Any) -> tuple[int, Any]:
    return 200, svc.update_milestone(ids[0], body)


@route("DELETE", f"/api/milestones/{ID}")
def _delete_milestone(svc: GoalService, ids: tuple[str, ...], body: Any) -> tuple[int, Any]:
    return 200, svc.delete_milestone(ids[0])


@route("POST", f"/api/milestones/{ID}/steps")
def _add_step(svc: GoalService, ids: tuple[str, ...], body: Any) -> tuple[int, Any]:
    return 201, svc.add_step(ids[0], body)


@route("POST", f"/api/milestones/{ID}/steps/reorder")
def _reorder_steps(svc: GoalService, ids: tuple[str, ...], body: Any) -> tuple[int, Any]:
    return 200, svc.reorder_steps(ids[0], body)


@route("PATCH", f"/api/steps/{ID}")
def _update_step(svc: GoalService, ids: tuple[str, ...], body: Any) -> tuple[int, Any]:
    return 200, svc.update_step(ids[0], body)


@route("DELETE", f"/api/steps/{ID}")
def _delete_step(svc: GoalService, ids: tuple[str, ...], body: Any) -> tuple[int, Any]:
    return 200, svc.delete_step(ids[0])


@route("POST", f"/api/steps/{ID}/done")
def _step_done(svc: GoalService, ids: tuple[str, ...], body: Any) -> tuple[int, Any]:
    return 200, svc.mark_step_done(ids[0])


@route("DELETE", f"/api/steps/{ID}/done")
def _step_open(svc: GoalService, ids: tuple[str, ...], body: Any) -> tuple[int, Any]:
    return 200, svc.mark_step_open(ids[0])


@route("POST", f"/api/steps/{ID}/progress")
def _step_entry(svc: GoalService, ids: tuple[str, ...], body: Any) -> tuple[int, Any]:
    return 201, svc.add_step_entry(ids[0], body)


@route("POST", f"/api/goals/{ID}/progress")
def _log_progress(svc: GoalService, ids: tuple[str, ...], body: Any) -> tuple[int, Any]:
    return 201, svc.log_progress(ids[0], body)


@route("PUT", f"/api/goals/{ID}/tracking")
def _tracking(svc: GoalService, ids: tuple[str, ...], body: Any) -> tuple[int, Any]:
    return 200, svc.set_tracking(ids[0], body)


@route("PUT", f"/api/steps/{ID}/planned-date")
def _planned_date(svc: GoalService, ids: tuple[str, ...], body: Any) -> tuple[int, Any]:
    return 200, svc.set_planned_date(ids[0], body)


def make_handler(service: GoalService, index_html: Path) -> type[BaseHTTPRequestHandler]:
    class RequestHandler(BaseHTTPRequestHandler):
        server_version = "Doelolingo"

        def do_GET(self) -> None:  # noqa: N802 - name required by BaseHTTPRequestHandler
            if self.path.split("?")[0] in ("/", "/index.html"):
                self._send_bytes(200, index_html.read_bytes(), "text/html; charset=utf-8")
            else:
                self._dispatch("GET")

        def do_POST(self) -> None:  # noqa: N802
            self._dispatch("POST")

        def do_PUT(self) -> None:  # noqa: N802
            self._dispatch("PUT")

        def do_PATCH(self) -> None:  # noqa: N802
            self._dispatch("PATCH")

        def do_DELETE(self) -> None:  # noqa: N802
            self._dispatch("DELETE")

        def _dispatch(self, method: str) -> None:
            path = self.path.split("?")[0]
            for route_method, pattern, route_handler in ROUTES:
                match = pattern.match(path)
                if match and route_method == method:
                    handler = route_handler
                    break
            else:
                self._send_json(404, {"error": "Deze pagina bestaat niet."})
                return
            try:
                body = self._read_json() if method in ("POST", "PUT", "PATCH") else None
                status, payload = handler(service, match.groups(), body)
            except ValidationError as exc:
                self._send_json(400, {"errors": exc.errors})
            except NotFoundError as exc:
                self._send_json(404, {"error": str(exc)})
            except ConfirmationRequired as exc:
                self._send_json(409, {"needsConfirmation": str(exc)})
            except _BadRequest as exc:
                self._send_json(exc.status, {"error": exc.message})
            except Exception as exc:  # noqa: BLE001 - never leak internals to the browser
                print(f"Unexpected error: {exc!r}", file=sys.stderr)
                self._send_json(500, {"error": "Er ging iets mis. Probeer het opnieuw."})
            else:
                self._send_json(status, payload)

        def _read_json(self) -> Any:
            length = int(self.headers.get("Content-Length") or 0)
            if length > MAX_BODY_BYTES:
                raise _BadRequest(413, "De invoer is te groot.")
            raw = self.rfile.read(length) if length else b""
            if not raw:
                return {}
            try:
                return json.loads(raw)
            except ValueError:
                raise _BadRequest(400, "De invoer is geen geldige JSON.") from None

        def _send_json(self, status: int, payload: Any) -> None:
            self._send_bytes(
                status, json.dumps(payload, ensure_ascii=False).encode(), "application/json"
            )

        def _send_bytes(self, status: int, data: bytes, content_type: str) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
            pass  # keep the terminal quiet

    return RequestHandler


class _BadRequest(Exception):
    def __init__(self, status: int, message: str) -> None:
        super().__init__(message)
        self.status = status
        self.message = message


def make_server(
    service: GoalService,
    host: str = "127.0.0.1",
    port: int = 0,
    index_html: Path = WEB_DIR / "index.html",
) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), make_handler(service, index_html))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Doelolingo: split big goals into small steps")
    parser.add_argument("--port", type=int, default=8765, help="port (default 8765)")
    parser.add_argument(
        "--db",
        default=os.environ.get("DOELOLINGO_DB", str(DEFAULT_DB)),
        help="SQLite file (default ~/.doelolingo/doelolingo.db or $DOELOLINGO_DB)",
    )
    parser.add_argument("--no-browser", action="store_true", help="do not open the browser")
    args = parser.parse_args(argv)

    service = GoalService(Repository(args.db))
    try:
        server = make_server(service, port=args.port)
    except OSError as exc:
        print(f"Kan de server niet starten op poort {args.port}: {exc}", file=sys.stderr)
        print("Probeer een andere poort, bijvoorbeeld: doelolingo --port 8800", file=sys.stderr)
        return 1

    url = f"http://127.0.0.1:{server.server_address[1]}/"
    print(f"Doelolingo draait op {url}  (stoppen met Ctrl+C)")
    print(f"Gegevens: {args.db}")
    if not args.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nGestopt.")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
