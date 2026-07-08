import pandas as pd
import plotly.graph_objects as go

from visualization.chart_selector import ChartSelector
from visualization.plotly_builder import PlotlyBuilder


class ChartFactory:
    """Select and build charts."""

    def __init__(
        self,
        selector: ChartSelector | None = None,
        builder: PlotlyBuilder | None = None,
    ) -> None:
        self.selector = selector or ChartSelector()
        self.builder = builder or PlotlyBuilder()

    def create(
        self,
        user_query: str,
        dataframe: pd.DataFrame,
        requested_type: str | None = None,
    ) -> tuple[str, go.Figure]:
        chart_type = self.selector.select(user_query, dataframe, requested_type)
        return chart_type, self.builder.build(dataframe, chart_type)
