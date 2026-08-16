from __future__ import annotations

import json
import re
from typing import Any

_MAX_VALUE_LENGTH = 120
_WHITESPACE_RE = re.compile(r"\s+")


def format_value(value: Any) -> str:
    """Render an arbitrary state value as a single-line, human-scannable string."""
    if isinstance(value, str):
        text = value
    else:
        try:
            text = json.dumps(value, default=str)
        except TypeError:
            text = str(value)

    text = _WHITESPACE_RE.sub(" ", text).strip()
    if len(text) > _MAX_VALUE_LENGTH:
        return f"{text[:_MAX_VALUE_LENGTH]}…"
    return text
