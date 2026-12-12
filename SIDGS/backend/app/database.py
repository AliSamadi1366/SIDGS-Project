"""SQLite storage of events, image records and image requests (shared part).

Every function opens its own short connection, so it can be used from the
background thread that creates the images.
"""
import sqlite3
from contextlib import closing
from datetime import datetime

from app.event_management.context import Context
from app.event_management.event import Event
from app.settings import get_settings

CONTEXT_FIELDS = ("weather", "season", "landmarks", "environment", "lighting")

SCHEMA = """
CREATE TABLE IF NOT EXISTS events (
    event_id TEXT PRIMARY KEY, category TEXT, description TEXT, location TEXT,
    date TEXT, time TEXT, weather TEXT DEFAULT '', season TEXT DEFAULT '',
    landmarks TEXT DEFAULT '', environment TEXT DEFAULT '', lighting TEXT DEFAULT ''
);
CREATE TABLE IF NOT EXISTS image_records (
    record_id INTEGER PRIMARY KEY AUTOINCREMENT, event_id TEXT, grp TEXT,
    prompt TEXT, image_file TEXT, context_used TEXT DEFAULT '',
    feedback TEXT DEFAULT '', source_record INTEGER, revision_number INTEGER DEFAULT 0,
    created_at TEXT
);
CREATE TABLE IF NOT EXISTS requests (
    request_id INTEGER PRIMARY KEY AUTOINCREMENT, event_id TEXT, grp TEXT,
    status TEXT, message TEXT DEFAULT '', record_id INTEGER, created_at TEXT
);
CREATE TABLE IF NOT EXISTS image_usage (
    used_at TEXT, model TEXT
);
"""


def _connect() -> sqlite3.Connection:
    """Open the database; rows can be read like dictionaries."""
    connection = sqlite3.connect(get_settings().db_path)
    connection.row_factory = sqlite3.Row
    return connection


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def init_db() -> None:
    """Create the tables if they do not exist yet."""
    with closing(_connect()) as db, db:
        db.executescript(SCHEMA)


# ---------------- events ----------------

def save_event(event: Event) -> None:
    """Insert or replace one event (its context is kept if it has one)."""
    context = event.context or Context()
    with closing(_connect()) as db, db:
        db.execute(
            "INSERT OR REPLACE INTO events VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (event.event_id, event.category, event.description, event.location,
             event.date, event.time, *(getattr(context, f) for f in CONTEXT_FIELDS)),
        )


def _to_event(row: sqlite3.Row) -> Event:
    context = Context(**{f: row[f] or "" for f in CONTEXT_FIELDS})
    has_context = any(getattr(context, f) for f in CONTEXT_FIELDS)
    return Event(row["event_id"], row["category"], row["description"], row["location"],
                 row["date"], row["time"], context if has_context else None)


def get_event(event_id: str) -> Event | None:
    """Return one event, or None if it is not loaded."""
    with closing(_connect()) as db:
        row = db.execute("SELECT * FROM events WHERE event_id=?", (event_id,)).fetchone()
    return _to_event(row) if row else None


def list_events() -> list[Event]:
    """Return all loaded events, ordered by ID."""
    with closing(_connect()) as db:
        rows = db.execute("SELECT * FROM events ORDER BY event_id").fetchall()
    return [_to_event(row) for row in rows]


def save_context(event_id: str, context: Context) -> None:
    """Save the context of one event."""
    with closing(_connect()) as db, db:
        db.execute(
            "UPDATE events SET weather=?, season=?, landmarks=?, environment=?, lighting=? "
            "WHERE event_id=?",
            (*(getattr(context, f) for f in CONTEXT_FIELDS), event_id),
        )


# ---------------- image records ----------------

def save_record(event_id: str, group: str, prompt: str, image_file: str,
                context_used: str = "", feedback: str = "",
                source_record: int | None = None, revision_number: int = 0) -> int:
    """Save one image record and return its record ID."""
    with closing(_connect()) as db, db:
        cursor = db.execute(
            "INSERT INTO image_records (event_id, grp, prompt, image_file, context_used, "
            "feedback, source_record, revision_number, created_at) VALUES (?,?,?,?,?,?,?,?,?)",
            (event_id, group, prompt, image_file, context_used, feedback,
             source_record, revision_number, _now()),
        )
        return cursor.lastrowid


def get_record(record_id: int) -> dict | None:
    """Return one image record as a dictionary, or None."""
    with closing(_connect()) as db:
        row = db.execute("SELECT * FROM image_records WHERE record_id=?",
                         (record_id,)).fetchone()
    return dict(row) if row else None


def all_records() -> list[dict]:
    """Return every image record with the category of its event."""
    with closing(_connect()) as db:
        rows = db.execute(
            "SELECT r.*, e.category FROM image_records r "
            "LEFT JOIN events e ON e.event_id = r.event_id ORDER BY r.record_id"
        ).fetchall()
    return [dict(row) for row in rows]


def update_image_file(record_id: int, image_file: str) -> None:
    """Change the file name of a record (used after converting an image)."""
    with closing(_connect()) as db, db:
        db.execute("UPDATE image_records SET image_file=? WHERE record_id=?",
                   (image_file, record_id))


# ---------------- image requests ----------------

def create_request(event_id: str, group: str) -> int:
    """Create a request with the status 'waiting' and return its ID."""
    with closing(_connect()) as db, db:
        cursor = db.execute(
            "INSERT INTO requests (event_id, grp, status, created_at) VALUES (?,?,?,?)",
            (event_id, group, "waiting", _now()),
        )
        return cursor.lastrowid


def update_request(request_id: int, status: str, message: str = "",
                   record_id: int | None = None) -> None:
    """Set the status (running, finished or failed) of a request."""
    with closing(_connect()) as db, db:
        db.execute("UPDATE requests SET status=?, message=?, record_id=? WHERE request_id=?",
                   (status, message, record_id, request_id))


def list_requests(event_id: str | None = None) -> list[dict]:
    """Return the requests (of one event, if given), newest first, with the image file."""
    sql = ("SELECT q.*, r.image_file FROM requests q "
           "LEFT JOIN image_records r ON r.record_id = q.record_id")
    params: tuple = ()
    if event_id:
        sql += " WHERE q.event_id=?"
        params = (event_id,)
    with closing(_connect()) as db:
        rows = db.execute(sql + " ORDER BY q.request_id DESC", params).fetchall()
    return [dict(row) for row in rows]


# ---------------- real image usage (team limit) ----------------

def add_image_use(model: str) -> None:
    """Count one image that the real image model created."""
    with closing(_connect()) as db, db:
        db.execute("INSERT INTO image_usage VALUES (?,?)", (_now(), model))


def images_used() -> int:
    """Return how many real images were created on this computer."""
    with closing(_connect()) as db:
        return db.execute("SELECT COUNT(*) FROM image_usage").fetchone()[0]
