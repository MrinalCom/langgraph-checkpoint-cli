from langgraph_checkpoint_cli.db import _sqlite_path, list_threads, open_saver


def test_sqlite_path_bare_path_passthrough():
    assert _sqlite_path("checkpoints.db") == "checkpoints.db"


def test_sqlite_path_relative_three_slashes():
    assert _sqlite_path("sqlite:///checkpoints.db") == "checkpoints.db"


def test_sqlite_path_absolute_four_slashes():
    assert _sqlite_path("sqlite:////Users/me/checkpoints.db") == "/Users/me/checkpoints.db"


def test_open_saver_lists_checkpoints(checkpoint_db):
    with open_saver(checkpoint_db) as saver:
        config = {"configurable": {"thread_id": "thread-1"}}
        tuples = list(saver.list(config))
    assert len(tuples) > 0


def test_list_threads_groups_by_thread(checkpoint_db):
    with open_saver(checkpoint_db) as saver:
        threads = list_threads(saver)
    assert set(threads) == {"thread-1", "thread-2"}
    assert threads["thread-1"]["count"] > 0
    assert threads["thread-2"]["count"] > 0
