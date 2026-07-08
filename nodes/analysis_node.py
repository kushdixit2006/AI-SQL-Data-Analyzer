from graph.conditional_edges import advance_plan
from graph.state import AnalystState
from tools.registry import ToolRegistry


def build_analysis_node(registry: ToolRegistry):
    """Create analysis node. Nodes only delegate to tools."""

    def node(state: AnalystState) -> AnalystState:
        result = registry.get("analysis")(state)
        return {**result, **advance_plan({**state, **result}, "analysis")}

    return node
