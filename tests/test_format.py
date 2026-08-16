from langgraph_checkpoint_cli.format import format_value


def test_short_string_passthrough():
    assert format_value("hello") == "hello"


def test_non_string_json_encoded():
    assert format_value([1, 2, 3]) == "[1, 2, 3]"


def test_collapses_whitespace():
    assert format_value("hello\n\n   world") == "hello world"


def test_truncates_long_values():
    long_value = "x" * 200
    result = format_value(long_value)
    assert result.endswith("…")
    assert len(result) == 121  # 120 chars + ellipsis
