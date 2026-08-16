from __future__ import annotations

from typing import TypedDict

import pytest
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph


class _State(TypedDict):
    count: int


def _build_app(saver):
    graph = StateGraph(_State)
    graph.add_node("increment", lambda s: {"count": s["count"] + 1})
    graph.add_edge(START, "increment")
    graph.add_edge("increment", END)
    return graph.compile(checkpointer=saver)


@pytest.fixture
def checkpoint_db(tmp_path) -> str:
    """A small sqlite checkpoint database with two threads, built by actually
    running a compiled LangGraph app — not hand-crafted rows — so tests exercise
    the real on-disk format."""
    db_path = tmp_path / "checkpoints.db"
    with SqliteSaver.from_conn_string(str(db_path)) as saver:
        app = _build_app(saver)
        app.invoke({"count": 0}, {"configurable": {"thread_id": "thread-1"}})
        app.invoke({"count": 5}, {"configurable": {"thread_id": "thread-1"}})
        app.invoke({"count": 100}, {"configurable": {"thread_id": "thread-2"}})
    return str(db_path)
