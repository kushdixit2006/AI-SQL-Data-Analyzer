from typing import Any, TypedDict

import pandas as pd
import plotly.graph_objects as go


class AnalystState(TypedDict, total=False):
    """Shared LangGraph state."""

    user_query: str
    next_node: str
    execution_plan: list[str]
    completed_nodes: list[str]
    sql_query: str
    dataframe: pd.DataFrame
    chart: go.Figure | None
    chart_type: str | None
    analysis: str
    answer: str
    metadata: dict[str, Any]
    error: str
