from __future__ import annotations

from contextlib import contextmanager
from typing import Iterator

from langgraph.checkpoint.base import BaseCheckpointSaver

_SQLITE_PREFIX = "sqlite://"
_POSTGRES_SCHEMES = ("postgres://", "postgresql://")


def _sqlite_path(db: str) -> str:
    """Resolve a sqlite connection string to a filesystem path.

    Follows the SQLAlchemy convention: ``sqlite:///relative.db`` (three
    slashes) is relative to the current directory, ``sqlite:////abs/path.db``
    (four slashes) is absolute. A bare path with no ``sqlite://`` prefix is
    used as-is.
    """
    if not db.startswith(_SQLITE_PREFIX):
        return db
    rest = db[len(_SQLITE_PREFIX) :]
    if rest.startswith("//"):
        return rest[1:]
    return rest.lstrip("/")


@contextmanager
def open_saver(db: str) -> Iterator[BaseCheckpointSaver]:
    """Open a LangGraph checkpoint saver from a connection string.

    Supports ``sqlite:///path/to.db`` (or a bare filesystem path) and
    ``postgresql://user:pass@host/dbname``.
    """
    if db.startswith(_POSTGRES_SCHEMES):
        try:
            from langgraph.checkpoint.postgres import PostgresSaver
        except ImportError as exc:
            raise ImportError(
                'Postgres support requires the "postgres" extra: '
                'pip install "langgraph-checkpoint-cli[postgres]"'
            ) from exc
        with PostgresSaver.from_conn_string(db) as saver:
            yield saver
        return

    try:
        from langgraph.checkpoint.sqlite import SqliteSaver
    except ImportError as exc:
        raise ImportError(
            'SQLite support requires the "sqlite" extra: '
            'pip install "langgraph-checkpoint-cli[sqlite]"'
        ) from exc
    with SqliteSaver.from_conn_string(_sqlite_path(db)) as saver:
        yield saver


def list_threads(saver: BaseCheckpointSaver) -> dict[str, dict]:
    """Group every checkpoint the saver can see by thread_id.

    Uses the public ``.list(None)`` API (no thread filter) rather than
    querying the underlying table directly, so it works identically across
    the sqlite and postgres backends and isn't coupled to their schema.
    """
    threads: dict[str, dict] = {}
    for tup in saver.list(None):
        thread_id = tup.config["configurable"]["thread_id"]
        entry = threads.setdefault(thread_id, {"count": 0, "latest_ts": None, "latest_step": None})
        entry["count"] += 1
        ts = tup.checkpoint.get("ts")
        if entry["latest_ts"] is None or (ts and ts > entry["latest_ts"]):
            entry["latest_ts"] = ts
            entry["latest_step"] = tup.metadata.get("step") if tup.metadata else None
    return threads
