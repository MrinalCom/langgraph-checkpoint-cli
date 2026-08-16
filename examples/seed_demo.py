"""Seeds demo.db with a couple of runs so the CLI has something to show.

    uv run python examples/seed_demo.py
"""

from pathlib import Path
from typing import TypedDict

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph

DB_PATH = Path(__file__).parent / "demo.db"


class State(TypedDict):
    docs: list[str]
    answer: str


def build():
    graph = StateGraph(State)
    graph.add_node("retrieve", lambda _: {"docs": ["Paris is the capital of France."]})
    graph.add_node("generate", lambda _: {"answer": "The capital of France is Paris."})
    graph.add_edge(START, "retrieve")
    graph.add_edge("retrieve", "generate")
    graph.add_edge("generate", END)
    return graph


if __name__ == "__main__":
    DB_PATH.unlink(missing_ok=True)
    with SqliteSaver.from_conn_string(str(DB_PATH)) as saver:
        app = build().compile(checkpointer=saver)
        app.invoke({}, {"configurable": {"thread_id": "support-question-1"}})
