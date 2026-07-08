from graph.conditional_edges import advance_plan
from graph.state import AnalystState
from tools.registry import ToolRegistry


def build_visualization_node(registry: ToolRegistry):
    """Create visualization node. Nodes only delegate to tools."""

    def node(state: AnalystState) -> AnalystState:
        result = registry.get("visualization")(state)
        return {**result, **advance_plan({**state, **result}, "visualization")}

    return node
