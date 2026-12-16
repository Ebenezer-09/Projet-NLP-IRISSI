"""Store and aggregate a fixed set of anonymous UI events in SQLite."""

import argparse
import os
import sqlite3
from contextlib import closing
from datetime import datetime, timedelta, timezone
from pathlib import Path
from statistics import median
from uuid import NAMESPACE_URL, UUID, uuid5


ROOT = Path(__file__).resolve().parents[1]
EVENTS = {"search_submitted", "result_clicked", "no_results", "emotion_filter_used", "agent_run", "tool_called", "feedback_submitted"}
EMOTIONS = {"colere", "degout", "joie", "neutre", "peur", "surprise", "tristesse"}
TOOLS = {"plan", "search_documents", "predict_emotion", "summarize_documents"}
STATUSES = {"searched", "classified", "answered", "combined", "clarify", "out", "insufficient", "partial", "tool_error", "ok", "error"}
COMPLETED = {"searched", "classified", "answered", "combined"}


def database_path():
    return Path(os.environ.get("SMART_DOCUMENT_DB", ROOT / ".local/analytics.sqlite3"))


class EventStore:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def connect(self):
        connection = sqlite3.connect(self.path, timeout=5)
        connection.row_factory = sqlite3.Row
        return connection

    def initialize(self):
        with closing(self.connect()) as db, db:
            db.execute("""CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY,
                created_at TEXT NOT NULL,
                origin TEXT NOT NULL,
                event TEXT NOT NULL,
                session_id TEXT NOT NULL,
                operation_id TEXT NOT NULL,
                detail_key TEXT NOT NULL,
                emotion TEXT,
                rank INTEGER,
                tool TEXT,
                status TEXT,
                duration_ms INTEGER,
                rating INTEGER,
                UNIQUE (origin, event, session_id, operation_id, detail_key)
            )""")

    def record(self, event, session_id, operation_id, *, origin="local", emotion=None, rank=None,
               tool=None, status=None, duration_ms=None, rating=None, step=None, created_at=None):
        if event not in EVENTS or origin not in {"local", "demo"}:
            raise ValueError("Type d’événement ou origine inconnus.")
        if emotion is not None and emotion not in EMOTIONS:
            raise ValueError("Émotion inconnue.")
        if tool is not None and tool not in TOOLS or status is not None and status not in STATUSES:
            raise ValueError("Outil ou statut inconnu.")
        if rank is not None and (type(rank) is not int or not 1 <= rank <= 20):
            raise ValueError("Position invalide.")
        if rating is not None and (type(rating) is not int or rating not in (0, 1)):
            raise ValueError("Avis invalide.")
        if step is not None and (type(step) is not int or not 0 <= step <= 20):
            raise ValueError("Étape invalide.")
        if duration_ms is not None and (type(duration_ms) is not int or duration_ms < 0):
            raise ValueError("Durée invalide.")
        # Accept only UUIDs and enumerations. This API has no field for query text, input text or IPs.
        session, operation = str(UUID(str(session_id))), str(UUID(str(operation_id)))
        when = (created_at or datetime.now(timezone.utc)).isoformat(timespec="seconds")
        detail = str(rank) if rank is not None else str(step) if step is not None else ""
        with closing(self.connect()) as db, db:
            db.execute("""INSERT INTO events (
                created_at, origin, event, session_id, operation_id, detail_key,
                emotion, rank, tool, status, duration_ms, rating
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT (origin, event, session_id, operation_id, detail_key) DO NOTHING""",
                       (when, origin, event, session, operation, detail, emotion, rank, tool, status, duration_ms, rating))

    def overview(self, origin):
        with closing(self.connect()) as db:
            counts = db.execute("""SELECT
                COUNT(DISTINCT session_id) AS sessions,
                COUNT(CASE WHEN event='search_submitted' THEN 1 END) AS searches,
                COUNT(CASE WHEN event='no_results' THEN 1 END) AS empty_searches,
                COUNT(DISTINCT CASE WHEN event='result_clicked' THEN operation_id END) AS searches_with_click,
                COUNT(CASE WHEN event='agent_run' THEN 1 END) AS agent_runs,
                COUNT(CASE WHEN event='agent_run' AND status IN ('searched','classified','answered','combined') THEN 1 END) AS completed_runs,
                COUNT(CASE WHEN event='feedback_submitted' THEN 1 END) AS feedback,
                COUNT(CASE WHEN event='feedback_submitted' AND rating=1 THEN 1 END) AS positive_feedback
                FROM events WHERE origin=?""", (origin,)).fetchone()
            times = [row[0] for row in db.execute("SELECT duration_ms FROM events WHERE origin=? AND event='agent_run' AND duration_ms IS NOT NULL", (origin,))]
            emotions = db.execute("""SELECT emotion AS name, COUNT(*) AS count FROM events
                WHERE origin=? AND event='emotion_filter_used' AND emotion IS NOT NULL
                GROUP BY emotion ORDER BY count DESC, emotion""", (origin,)).fetchall()
            tools = db.execute("""SELECT tool AS name, COUNT(*) AS count FROM events
                WHERE origin=? AND event='tool_called' AND tool IS NOT NULL
                GROUP BY tool ORDER BY count DESC, tool""", (origin,)).fetchall()
            dates = db.execute("""SELECT substr(created_at,1,10) AS day, COUNT(*) AS count FROM events
                WHERE origin=? AND event='search_submitted' GROUP BY day ORDER BY day""", (origin,)).fetchall()
        return dict(counts, median_duration_ms=median(times) if times else None,
                    emotions=[dict(row) for row in emotions], tools=[dict(row) for row in tools],
                    dates=[dict(row) for row in dates])

    def operation_exists(self, session_id, operation_id, event):
        with closing(self.connect()) as db:
            return db.execute("""SELECT 1 FROM events WHERE origin='local' AND event=? AND session_id=?
                AND operation_id=? LIMIT 1""", (event, str(session_id), str(operation_id))).fetchone() is not None


def seed_demo(store):
    start = datetime(2026, 12, 10, 12, tzinfo=timezone.utc)
    emotions = ("peur", "joie", "peur", None, "surprise", "tristesse", None, "neutre", "joie")
    for i in range(42):
        session = uuid5(NAMESPACE_URL, f"sde-demo-session-{i % 9}")
        search = uuid5(NAMESPACE_URL, f"sde-demo-search-{i}")
        when = start + timedelta(days=i // 7, minutes=i)
        kwargs = dict(origin="demo", created_at=when)
        store.record("search_submitted", session, search, duration_ms=6 + i % 7, **kwargs)
        if emotion := emotions[i % len(emotions)]:
            store.record("emotion_filter_used", session, search, emotion=emotion, **kwargs)
        if i % 7 == 0:
            store.record("no_results", session, search, **kwargs)
        elif i % 3 != 0:
            store.record("result_clicked", session, search, rank=1 + i % 3, **kwargs)
        if i % 4 == 0:
            run = uuid5(NAMESPACE_URL, f"sde-demo-agent-{i}")
            status = "insufficient" if i % 12 == 0 else "answered"
            store.record("agent_run", session, run, status=status, duration_ms=12_000 + i * 450, **kwargs)
            for step, tool in enumerate(("plan", "search_documents", "summarize_documents")):
                store.record("tool_called", session, run, tool=tool, step=step, status="ok", **kwargs)
            if i % 8 == 0:
                store.record("feedback_submitted", session, run, rating=int(status == "answered"), **kwargs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Charge une série d’événements simulés pour la démonstration.")
    parser.add_argument("--db", type=Path, default=database_path())
    args = parser.parse_args()
    store = EventStore(args.db)
    store.initialize()
    seed_demo(store)
    print(f"Démonstration disponible : {store.overview('demo')['searches']} recherches simulées")
