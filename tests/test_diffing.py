from langgraph_checkpoint_cli.diffing import FieldChange, diff_state


def test_added_key():
    assert diff_state({}, {"count": 1}) == [FieldChange("added", "count", after=1)]


def test_removed_key():
    assert diff_state({"count": 1}, {}) == [FieldChange("removed", "count", before=1)]


def test_changed_key():
    assert diff_state({"count": 1}, {"count": 2}) == [FieldChange("changed", "count", before=1, after=2)]


def test_no_change():
    assert diff_state({"count": 1}, {"count": 1}) == []


def test_multiple_changes_sorted_by_key():
    changes = diff_state({"a": 1}, {"a": 2, "b": 3})
    assert [c.key for c in changes] == ["a", "b"]
