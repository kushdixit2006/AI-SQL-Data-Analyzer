from graph.state import AnalystState


def route_next(state: AnalystState) -> str:
    """Return the next node chosen by the supervisor/executor."""
    return state.get("next_node", "response")
