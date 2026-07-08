from dataclasses import dataclass


@dataclass(frozen=True)
class QueryMetadata:
    """Execution metadata exposed to the UI."""

    row_count: int = 0
    column_count: int = 0
