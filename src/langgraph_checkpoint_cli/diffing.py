from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal


@dataclass(frozen=True)
class FieldChange:
    kind: Literal["added", "changed", "removed"]
    key: str
    before: Any = None
    after: Any = None


def diff_state(before: dict[str, Any], after: dict[str, Any]) -> list[FieldChange]:
    """Shallow, one-level diff between two checkpoint ``channel_values`` dicts."""
    changes: list[FieldChange] = []
    for key in sorted(set(before) | set(after)):
        has_before, has_after = key in before, key in after
        if not has_before and has_after:
            changes.append(FieldChange("added", key, after=after[key]))
        elif has_before and not has_after:
            changes.append(FieldChange("removed", key, before=before[key]))
        elif before[key] != after[key]:
            changes.append(FieldChange("changed", key, before=before[key], after=after[key]))
    return changes
