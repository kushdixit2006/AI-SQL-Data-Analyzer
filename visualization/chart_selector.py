import re

import pandas as pd

from config.constants import SUPPORTED_CHART_TYPES
from visualization.utils import categorical_columns, datetime_columns, numeric_columns


class ChartSelector:
    """Infer the best chart type from a question and DataFrame schema."""

    def select(
        self,
        user_query: str,
        dataframe: pd.DataFrame,
        requested_type: str | None = None,
    ) -> str:
        if requested_type in SUPPORTED_CHART_TYPES:
            return requested_type

        lowered = user_query.lower()
        for chart_type in SUPPORTED_CHART_TYPES:
            if re.search(rf"\b{chart_type}\b", lowered):
                return chart_type

        numeric = numeric_columns(dataframe)
        categorical = categorical_columns(dataframe)
        datetimes = datetime_columns(dataframe)

        if datetimes and numeric:
            return "line"
        if len(numeric) >= 2:
            return "scatter"
        if categorical and numeric:
            return "bar"
        if numeric:
            return "histogram"
        return "bar"
