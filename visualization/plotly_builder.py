import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from visualization.utils import categorical_columns, datetime_columns, numeric_columns


class PlotlyBuilder:
    """Build Plotly figures from DataFrames."""

    def build(self, dataframe: pd.DataFrame, chart_type: str) -> go.Figure:
        if dataframe.empty:
            raise ValueError("Cannot build a chart from an empty DataFrame.")

        numeric = numeric_columns(dataframe)
        categorical = categorical_columns(dataframe)
        datetimes = datetime_columns(dataframe)

        x_axis = (datetimes or categorical or dataframe.columns.tolist())[0]
        y_axis = numeric[0] if numeric else dataframe.columns[-1]

        builders = {
            "bar": lambda: px.bar(dataframe, x=x_axis, y=y_axis),
            "line": lambda: px.line(dataframe, x=x_axis, y=y_axis),
            "scatter": lambda: px.scatter(
                dataframe,
                x=numeric[0] if numeric else x_axis,
                y=numeric[1] if len(numeric) > 1 else y_axis,
            ),
            "pie": lambda: px.pie(
                dataframe,
                names=categorical[0] if categorical else x_axis,
                values=y_axis if numeric else None,
            ),
            "histogram": lambda: px.histogram(dataframe, x=numeric[0] if numeric else x_axis),
            "box": lambda: px.box(dataframe, y=y_axis, x=categorical[0] if categorical else None),
            "area": lambda: px.area(dataframe, x=x_axis, y=y_axis),
            "heatmap": lambda: px.imshow(dataframe[numeric].corr(numeric_only=True)),
        }
        figure = builders.get(chart_type, builders["bar"])()
        figure.update_layout(margin=dict(l=20, r=20, t=40, b=20))
        return figure
