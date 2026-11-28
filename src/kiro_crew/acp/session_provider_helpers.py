"""Small compatibility helpers used by the ACP session-provider adapter.

Kept separate so the adapter module stays below the repository's file-size cap.
The original session_provider module re-exports these names for compatibility.
"""

from __future__ import annotations

from typing import Any


def _prompts_since(turn: tuple[Any, Any]) -> int:
    """Prompts written on *turn*'s handle since the turn began, or 0 when unknown."""
    handle, before = turn
    after = getattr(handle, "prompts_written", 0)
    if isinstance(before, int) and isinstance(after, int):
        return max(0, after - before)
    return 0


def _handle_str(name: str) -> property:
    """A read-only property forwarding the handle's str field *name*, see ``AcpSessionHandle``."""

    def read(self: Any) -> str:
        value = getattr(self._handle, name, "")
        return value if isinstance(value, str) else ""

    return property(read, doc=f"See ``AcpSessionHandle.{name}``.")

