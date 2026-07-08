from graph.conditional_edges import advance_plan
from graph.state import AnalystState
from tools.registry import ToolRegistry


def build_sql_node(registry: ToolRegistry):
    """Create SQL node. Nodes only delegate to tools."""

    def node(state: AnalystState) -> AnalystState:
        result = registry.get("sql")(state)
        return {**result, **advance_plan({**state, **result}, "sql")}

    return node
