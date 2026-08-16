from typer.testing import CliRunner

from langgraph_checkpoint_cli.cli import app

runner = CliRunner()


def test_threads_lists_both_threads(checkpoint_db):
    result = runner.invoke(app, ["threads", "--db", checkpoint_db])
    assert result.exit_code == 0
    assert "thread-1" in result.output
    assert "thread-2" in result.output


def test_threads_empty_db(tmp_path):
    empty_db = str(tmp_path / "empty.db")
    result = runner.invoke(app, ["threads", "--db", empty_db])
    assert result.exit_code == 0
    assert "No threads found" in result.output


def test_history_lists_checkpoints_for_thread(checkpoint_db):
    result = runner.invoke(app, ["history", "thread-1", "--db", checkpoint_db])
    assert result.exit_code == 0
    assert "thread-1" in result.output


def test_history_unknown_thread(checkpoint_db):
    result = runner.invoke(app, ["history", "does-not-exist", "--db", checkpoint_db])
    assert result.exit_code == 0
    assert "No checkpoints found" in result.output


def test_show_latest_checkpoint(checkpoint_db):
    result = runner.invoke(app, ["show", "thread-1", "--db", checkpoint_db])
    assert result.exit_code == 0
    assert "count" in result.output


def test_show_unknown_thread_exits_nonzero(checkpoint_db):
    result = runner.invoke(app, ["show", "does-not-exist", "--db", checkpoint_db])
    assert result.exit_code == 1


def test_diff_last_step(checkpoint_db):
    result = runner.invoke(app, ["diff", "thread-1", "--db", checkpoint_db])
    assert result.exit_code == 0
    assert "count" in result.output


def test_missing_db_option_is_required():
    result = runner.invoke(app, ["threads"])
    assert result.exit_code != 0
