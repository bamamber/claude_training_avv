"""SQLite storage for goals, milestones, steps and progress.

Every public method runs in one transaction, so saving a goal together with the milestones and
steps of a template either succeeds completely or not at all (NFR-003).

The schema is versioned with `PRAGMA user_version`. A database made by an older version of the
app is upgraded in place when it is opened, without losing any data.
"""

from __future__ import annotations

import sqlite3
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date, datetime
from pathlib import Path
from typing import Any

from doelolingo.domain import DEFAULT_PLANNING_PERIOD_DAYS

SCHEMA = f"""
CREATE TABLE IF NOT EXISTS goals (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    reason TEXT NOT NULL,
    end_date TEXT,
    planning_period_days INTEGER NOT NULL DEFAULT {DEFAULT_PLANNING_PERIOD_DAYS},
    template_id TEXT,
    client_token TEXT UNIQUE,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS milestones (
    id TEXT PRIMARY KEY,
    goal_id TEXT NOT NULL REFERENCES goals(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    target_date TEXT,
    position INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS steps (
    id TEXT PRIMARY KEY,
    milestone_id TEXT NOT NULL REFERENCES milestones(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    position INTEGER NOT NULL,
    planned_date TEXT,
    planned_date_is_manual INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_milestones_goal ON milestones(goal_id);
CREATE INDEX IF NOT EXISTS idx_steps_milestone ON steps(milestone_id);
"""

# Version 1 is SCHEMA above (spec 001). Each later version lists the statements that upgrade the
# previous one. Amounts are stored as whole hundredths so sums are exact.
MIGRATIONS = {
    2: (  # spec 002: progress
        "ALTER TABLE goals ADD COLUMN unit TEXT",
        "ALTER TABLE goals ADD COLUMN target_hundredths INTEGER",
        "ALTER TABLE steps ADD COLUMN completed_at TEXT",
        """CREATE TABLE progress_entries (
            id TEXT PRIMARY KEY,
            goal_id TEXT NOT NULL REFERENCES goals(id) ON DELETE CASCADE,
            step_id TEXT REFERENCES steps(id) ON DELETE SET NULL,
            entry_date TEXT NOT NULL,
            value_hundredths INTEGER,
            note TEXT,
            mood TEXT,
            created_at TEXT NOT NULL
        )""",
        "CREATE INDEX idx_progress_goal ON progress_entries(goal_id, entry_date)",
    ),
    3: (  # the kind of goal decides the unit; existing goals become "anders" and keep their unit
        "ALTER TABLE goals ADD COLUMN goal_type TEXT NOT NULL DEFAULT 'anders'",
    ),
}
LATEST_VERSION = max(MIGRATIONS)


def _date(value: str | None) -> date | None:
    return date.fromisoformat(value) if value else None


def _iso(value: date | None) -> str | None:
    return value.isoformat() if value else None


def _new_id() -> str:
    return str(uuid.uuid4())


class Repository:
    def __init__(self, path: str | Path) -> None:
        self.path = str(path)
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self._migrate()

    def _migrate(self) -> None:
        with self._transaction() as conn:
            conn.executescript(SCHEMA)  # version 1; does nothing on an existing database
            version = conn.execute("PRAGMA user_version").fetchone()[0]
        for target in sorted(v for v in MIGRATIONS if v > version):
            with self._transaction() as conn:
                conn.execute("BEGIN IMMEDIATE")
                if conn.execute("PRAGMA user_version").fetchone()[0] >= target:
                    continue  # another process upgraded the database in the meantime
                for statement in MIGRATIONS[target]:
                    conn.execute(statement)
                conn.execute(f"PRAGMA user_version = {target}")

    @contextmanager
    def _transaction(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        try:
            yield conn
            conn.commit()
        except BaseException:
            conn.rollback()
            raise
        finally:
            conn.close()

    # --- goals ---------------------------------------------------------------------------------

    def create_goal(self, data: dict[str, Any]) -> tuple[str, bool]:
        """Store a validated goal. Returns (goal id, created).

        A repeated `client_token` returns the existing goal instead of creating a second one,
        so a double click on "Opslaan" produces exactly one goal (EC-3).
        """
        with self._transaction() as conn:
            if data["client_token"]:
                row = conn.execute(
                    "SELECT id FROM goals WHERE client_token = ?", (data["client_token"],)
                ).fetchone()
                if row:
                    return row["id"], False
            goal_id = _new_id()
            conn.execute(
                "INSERT INTO goals (id, title, reason, end_date, template_id, goal_type, unit,"
                " client_token, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    goal_id,
                    data["title"],
                    data["reason"],
                    _iso(data["end_date"]),
                    data["template_id"],
                    data["goal_type"],
                    data["unit"],
                    data["client_token"],
                    datetime.now().isoformat(timespec="seconds"),
                ),
            )
            for m_pos, milestone in enumerate(data["milestones"], start=1):
                milestone_id = _new_id()
                conn.execute(
                    "INSERT INTO milestones (id, goal_id, title, target_date, position)"
                    " VALUES (?, ?, ?, ?, ?)",
                    (
                        milestone_id,
                        goal_id,
                        milestone["title"],
                        _iso(milestone["target_date"]),
                        m_pos,
                    ),
                )
                for s_pos, step_title in enumerate(milestone["steps"], start=1):
                    conn.execute(
                        "INSERT INTO steps (id, milestone_id, title, position) VALUES (?, ?, ?, ?)",
                        (_new_id(), milestone_id, step_title, s_pos),
                    )
            return goal_id, True

    def get_goal(self, goal_id: str) -> dict[str, Any] | None:
        """The goal with its milestones and steps, in order."""
        with self._transaction() as conn:
            row = conn.execute("SELECT * FROM goals WHERE id = ?", (goal_id,)).fetchone()
            if row is None:
                return None
            goal = {
                "id": row["id"],
                "title": row["title"],
                "reason": row["reason"],
                "end_date": _date(row["end_date"]),
                "planning_period_days": row["planning_period_days"],
                "template_id": row["template_id"],
                "created_at": row["created_at"],
                "goal_type": row["goal_type"],
                "unit": row["unit"],
                "target_hundredths": row["target_hundredths"],
                "milestones": [],
                "entries": [],
                "logged_hundredths": 0,
            }
            milestones = {}
            for m in conn.execute(
                "SELECT * FROM milestones WHERE goal_id = ? ORDER BY position", (goal_id,)
            ):
                milestone = {
                    "id": m["id"],
                    "goal_id": m["goal_id"],
                    "title": m["title"],
                    "target_date": _date(m["target_date"]),
                    "position": m["position"],
                    "steps": [],
                }
                milestones[m["id"]] = milestone
                goal["milestones"].append(milestone)
            for s in conn.execute(
                "SELECT steps.* FROM steps JOIN milestones ON milestones.id = steps.milestone_id"
                " WHERE milestones.goal_id = ? ORDER BY steps.position",
                (goal_id,),
            ):
                milestones[s["milestone_id"]]["steps"].append(
                    {
                        "id": s["id"],
                        "milestone_id": s["milestone_id"],
                        "title": s["title"],
                        "position": s["position"],
                        "planned_date": _date(s["planned_date"]),
                        "planned_date_is_manual": bool(s["planned_date_is_manual"]),
                        "completed_at": s["completed_at"],
                    }
                )
            for e in conn.execute(
                "SELECT progress_entries.*, steps.title AS step_title FROM progress_entries"
                " LEFT JOIN steps ON steps.id = progress_entries.step_id"
                " WHERE progress_entries.goal_id = ?"
                " ORDER BY entry_date DESC, progress_entries.created_at DESC,"
                " progress_entries.rowid DESC",
                (goal_id,),
            ):
                goal["entries"].append(
                    {
                        "id": e["id"],
                        "step_id": e["step_id"],
                        "step_title": e["step_title"],
                        "entry_date": _date(e["entry_date"]),
                        "value_hundredths": e["value_hundredths"],
                        "note": e["note"],
                        "mood": e["mood"],
                        "created_at": e["created_at"],  # when it was filled in
                    }
                )
                goal["logged_hundredths"] += e["value_hundredths"] or 0
            return goal

    def list_goals(self) -> list[dict[str, Any]]:
        with self._transaction() as conn:
            rows = conn.execute(
                "SELECT goals.*,"
                " (SELECT COUNT(*) FROM milestones WHERE goal_id = goals.id) AS milestone_count,"
                " (SELECT COUNT(*) FROM steps JOIN milestones ON milestones.id = steps.milestone_id"
                "  WHERE milestones.goal_id = goals.id) AS step_count,"
                " (SELECT COUNT(*) FROM steps JOIN milestones ON milestones.id = steps.milestone_id"
                "  WHERE milestones.goal_id = goals.id AND steps.completed_at IS NOT NULL)"
                "  AS done_step_count"
                " FROM goals ORDER BY created_at DESC, rowid DESC"
            ).fetchall()
            return [
                {
                    "id": r["id"],
                    "title": r["title"],
                    "reason": r["reason"],
                    "end_date": _date(r["end_date"]),
                    "milestone_count": r["milestone_count"],
                    "step_count": r["step_count"],
                    "done_step_count": r["done_step_count"],
                }
                for r in rows
            ]

    def set_planning_period(self, goal_id: str, days: int) -> None:
        with self._transaction() as conn:
            conn.execute("UPDATE goals SET planning_period_days = ? WHERE id = ?", (days, goal_id))

    # --- progress (spec 002) -------------------------------------------------------------------

    def set_tracking(
        self, goal_id: str, goal_type: str, unit: str | None, target_hundredths: int | None
    ) -> None:
        with self._transaction() as conn:
            conn.execute(
                "UPDATE goals SET goal_type = ?, unit = ?, target_hundredths = ? WHERE id = ?",
                (goal_type, unit, target_hundredths, goal_id),
            )

    def count_logged_values(self, goal_id: str) -> int:
        """How many logged numbers a goal has. Decides whether changing the unit needs a warning."""
        with self._transaction() as conn:
            return conn.execute(
                "SELECT COUNT(*) FROM progress_entries"
                " WHERE goal_id = ? AND value_hundredths IS NOT NULL",
                (goal_id,),
            ).fetchone()[0]

    def mark_step_done(self, step_id: str) -> None:
        """Mark a step done. A step that is already done keeps its original moment (EC-1)."""
        with self._transaction() as conn:
            conn.execute(
                "UPDATE steps SET completed_at = ? WHERE id = ? AND completed_at IS NULL",
                (datetime.now().isoformat(timespec="seconds"), step_id),
            )

    def mark_step_open(self, step_id: str) -> None:
        """Undo "done". Progress entries with a note or mood stay in the history."""
        with self._transaction() as conn:
            conn.execute("UPDATE steps SET completed_at = NULL WHERE id = ?", (step_id,))

    def is_step_done(self, step_id: str) -> bool:
        with self._transaction() as conn:
            row = conn.execute("SELECT completed_at FROM steps WHERE id = ?", (step_id,)).fetchone()
            return bool(row and row["completed_at"])

    def add_entry(self, goal_id: str, step_id: str | None, entry: dict[str, Any]) -> str:
        with self._transaction() as conn:
            entry_id = _new_id()
            conn.execute(
                "INSERT INTO progress_entries (id, goal_id, step_id, entry_date, value_hundredths,"
                " note, mood, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    entry_id,
                    goal_id,
                    step_id,
                    _iso(entry["entry_date"]),
                    entry["value_hundredths"],
                    entry["note"],
                    entry["mood"],
                    datetime.now().isoformat(timespec="seconds"),
                ),
            )
            return entry_id

    # --- lookups -------------------------------------------------------------------------------

    def goal_id_of_milestone(self, milestone_id: str) -> str | None:
        with self._transaction() as conn:
            row = conn.execute(
                "SELECT goal_id FROM milestones WHERE id = ?", (milestone_id,)
            ).fetchone()
            return row["goal_id"] if row else None

    def goal_id_of_step(self, step_id: str) -> str | None:
        with self._transaction() as conn:
            row = conn.execute(
                "SELECT milestones.goal_id FROM steps"
                " JOIN milestones ON milestones.id = steps.milestone_id WHERE steps.id = ?",
                (step_id,),
            ).fetchone()
            return row["goal_id"] if row else None

    # --- milestones ----------------------------------------------------------------------------

    def add_milestone(self, goal_id: str, title: str, target_date: date | None) -> str:
        with self._transaction() as conn:
            position = conn.execute(
                "SELECT COALESCE(MAX(position), 0) + 1 FROM milestones WHERE goal_id = ?",
                (goal_id,),
            ).fetchone()[0]
            milestone_id = _new_id()
            conn.execute(
                "INSERT INTO milestones (id, goal_id, title, target_date, position)"
                " VALUES (?, ?, ?, ?, ?)",
                (milestone_id, goal_id, title, _iso(target_date), position),
            )
            return milestone_id

    def update_milestone(self, milestone_id: str, fields: dict[str, Any]) -> None:
        with self._transaction() as conn:
            if "title" in fields:
                conn.execute(
                    "UPDATE milestones SET title = ? WHERE id = ?", (fields["title"], milestone_id)
                )
            if "target_date" in fields:
                conn.execute(
                    "UPDATE milestones SET target_date = ? WHERE id = ?",
                    (_iso(fields["target_date"]), milestone_id),
                )

    def delete_milestone(self, milestone_id: str) -> None:
        """Deletes the milestone and, through the cascade, its steps."""
        with self._transaction() as conn:
            row = conn.execute(
                "SELECT goal_id FROM milestones WHERE id = ?", (milestone_id,)
            ).fetchone()
            conn.execute("DELETE FROM milestones WHERE id = ?", (milestone_id,))
            if row:
                self._renumber(conn, "milestones", "goal_id", row["goal_id"])

    def milestone_ids(self, goal_id: str) -> list[str]:
        with self._transaction() as conn:
            rows = conn.execute(
                "SELECT id FROM milestones WHERE goal_id = ? ORDER BY position", (goal_id,)
            )
            return [r["id"] for r in rows]

    def reorder_milestones(self, goal_id: str, order: list[str]) -> None:
        with self._transaction() as conn:
            for position, milestone_id in enumerate(order, start=1):
                conn.execute(
                    "UPDATE milestones SET position = ? WHERE id = ? AND goal_id = ?",
                    (position, milestone_id, goal_id),
                )

    # --- steps ---------------------------------------------------------------------------------

    def add_step(self, milestone_id: str, title: str) -> str:
        with self._transaction() as conn:
            position = conn.execute(
                "SELECT COALESCE(MAX(position), 0) + 1 FROM steps WHERE milestone_id = ?",
                (milestone_id,),
            ).fetchone()[0]
            step_id = _new_id()
            conn.execute(
                "INSERT INTO steps (id, milestone_id, title, position) VALUES (?, ?, ?, ?)",
                (step_id, milestone_id, title, position),
            )
            return step_id

    def update_step_title(self, step_id: str, title: str) -> None:
        with self._transaction() as conn:
            conn.execute("UPDATE steps SET title = ? WHERE id = ?", (title, step_id))

    def delete_step(self, step_id: str) -> None:
        with self._transaction() as conn:
            row = conn.execute("SELECT milestone_id FROM steps WHERE id = ?", (step_id,)).fetchone()
            conn.execute("DELETE FROM steps WHERE id = ?", (step_id,))
            if row:
                self._renumber(conn, "steps", "milestone_id", row["milestone_id"])

    def step_ids(self, milestone_id: str) -> list[str]:
        with self._transaction() as conn:
            rows = conn.execute(
                "SELECT id FROM steps WHERE milestone_id = ? ORDER BY position", (milestone_id,)
            )
            return [r["id"] for r in rows]

    def reorder_steps(self, milestone_id: str, order: list[str]) -> None:
        with self._transaction() as conn:
            for position, step_id in enumerate(order, start=1):
                conn.execute(
                    "UPDATE steps SET position = ? WHERE id = ? AND milestone_id = ?",
                    (position, step_id, milestone_id),
                )

    def set_manual_date(self, step_id: str, planned_date: date | None) -> None:
        """Store a manual date. None resets the step to the proposed date."""
        with self._transaction() as conn:
            conn.execute(
                "UPDATE steps SET planned_date = ?, planned_date_is_manual = ? WHERE id = ?",
                (_iso(planned_date), 1 if planned_date else 0, step_id),
            )

    @staticmethod
    def _renumber(conn: sqlite3.Connection, table: str, parent_column: str, parent_id: str) -> None:
        """Close the gap after a delete so positions stay 1..n."""
        # `table` and `parent_column` are constants passed by this class, never user input.
        rows = conn.execute(
            f"SELECT id FROM {table} WHERE {parent_column} = ? ORDER BY position", (parent_id,)
        ).fetchall()
        for position, row in enumerate(rows, start=1):
            conn.execute(f"UPDATE {table} SET position = ? WHERE id = ?", (position, row["id"]))
