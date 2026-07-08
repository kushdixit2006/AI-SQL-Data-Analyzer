from graph.state import AnalystState
from tools.registry import ToolRegistry


def build_response_node(registry: ToolRegistry):
    """Create response node. Nodes only delegate to tools."""

    def node(state: AnalystState) -> AnalystState:
        return registry.get("response")(state)

    return node
