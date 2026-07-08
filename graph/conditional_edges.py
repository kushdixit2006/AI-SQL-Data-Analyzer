from graph.state import AnalystState


def advance_plan(state: AnalystState, completed_node: str) -> dict[str, object]:
    """Advance to the next planned node."""
    completed = [*state.get("completed_nodes", []), completed_node]
    plan = state.get("execution_plan", [])
    next_node = "response"

    for step in plan:
        if step not in completed:
            next_node = step
            break

    return {"completed_nodes": completed, "next_node": next_node}
