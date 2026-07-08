from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from sqlalchemy.engine import Engine


@dataclass(frozen=True)
class ToolContext:
    """Dependencies shared by tools."""

    engine: Engine
    llm: Any


ToolCallable = Callable[[dict[str, Any]], dict[str, Any]]


class ToolRegistry:
    """Registry for workflow tools and node callables."""

    def __init__(self) -> None:
        self._tools: dict[str, ToolCallable] = {}

    def register(self, name: str, tool: ToolCallable) -> None:
        self._tools[name] = tool

    def get(self, name: str) -> ToolCallable:
        if name not in self._tools:
            raise KeyError(f"Tool is not registered: {name}")
        return self._tools[name]

    def names(self) -> list[str]:
        return list(self._tools)
