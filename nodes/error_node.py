from graph.state import AnalystState


def error_node(state: AnalystState) -> AnalystState:
    """Return a user-facing error response."""
    return {"answer": state.get("error", "An unexpected error occurred.")}
