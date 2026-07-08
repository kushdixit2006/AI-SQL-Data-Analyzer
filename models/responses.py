from dataclasses import dataclass
from typing import Any

import pandas as pd
import plotly.graph_objects as go


@dataclass(frozen=True)
class AnalystResponse:
    """Graph response consumed by Streamlit."""

    answer: str
    sql_query: str | None = None
    dataframe: pd.DataFrame | None = None
    chart: go.Figure | None = None
    analysis: str | None = None
    metadata: dict[str, Any] | None = None
