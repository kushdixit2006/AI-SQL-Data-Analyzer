from dataclasses import dataclass


@dataclass(frozen=True)
class AnalystRequest:
    """User request accepted by the graph."""

    user_query: str
