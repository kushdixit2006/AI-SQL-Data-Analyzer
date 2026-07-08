from graph.state import AnalystState
from visualization.chart_factory import ChartFactory


class VisualizationTool:
    """Create Plotly visualizations from a DataFrame."""

    def __init__(self, chart_factory: ChartFactory | None = None) -> None:
        self.chart_factory = chart_factory or ChartFactory()

    def __call__(self, state: AnalystState) -> AnalystState:
        dataframe = state.get("dataframe")
        if dataframe is None or dataframe.empty:
            return {"chart": None, "chart_type": None}

        chart_type, chart = self.chart_factory.create(
            user_query=state["user_query"],
            dataframe=dataframe,
            requested_type=state.get("chart_type"),
        )
        return {"chart": chart, "chart_type": chart_type}
