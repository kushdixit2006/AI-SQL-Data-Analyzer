from langgraph.graph import END, START, StateGraph
from sqlalchemy.engine import Engine

from graph.router import route_next
from graph.state import AnalystState
from graph.supervisor import SupervisorPlanner
from llm.factory import create_chat_model
from nodes.analysis_node import build_analysis_node
from nodes.response_node import build_response_node
from nodes.sql_node import build_sql_node
from nodes.visualization_node import build_visualization_node
from tools import AnalysisTool, ResponseTool, SQLTool, VisualizationTool
from tools.registry import ToolRegistry


def build_tool_registry(engine: Engine) -> ToolRegistry:
    """Register all available workflow tools."""
    llm = create_chat_model()
    registry = ToolRegistry()
    registry.register("sql", SQLTool(engine=engine, llm=llm))
    registry.register("visualization", VisualizationTool())
    registry.register("analysis", AnalysisTool(llm=llm))
    registry.register("response", ResponseTool())
    return registry


def build_graph(engine: Engine):
    """Build and compile the AI Data Analyst LangGraph."""
    registry = build_tool_registry(engine)
    llm = create_chat_model()
    supervisor = SupervisorPlanner(llm=llm, available_nodes=registry.names())

    graph = StateGraph(AnalystState)
    graph.add_node("supervisor", supervisor.plan)
    graph.add_node("sql", build_sql_node(registry))
    graph.add_node("visualization", build_visualization_node(registry))
    graph.add_node("analysis", build_analysis_node(registry))
    graph.add_node("response", build_response_node(registry))

    graph.add_edge(START, "supervisor")
    graph.add_conditional_edges(
        "supervisor",
        route_next,
        {
            "sql": "sql",
            "visualization": "visualization",
            "analysis": "analysis",
            "response": "response",
        },
    )

    for node_name in ("sql", "visualization", "analysis"):
        graph.add_conditional_edges(
            node_name,
            route_next,
            {
                "sql": "sql",
                "visualization": "visualization",
                "analysis": "analysis",
                "response": "response",
            },
        )

    graph.add_edge("response", END)
    return graph.compile()
