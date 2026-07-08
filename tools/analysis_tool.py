from typing import Any

import pandas as pd
from langchain_core.messages import HumanMessage, SystemMessage

from graph.state import AnalystState
from prompts.analysis_prompt import ANALYSIS_PROMPT


class AnalysisTool:
    """Generate natural-language insights from a DataFrame."""

    def __init__(self, llm: Any) -> None:
        self.llm = llm

    def __call__(self, state: AnalystState) -> AnalystState:
        dataframe = state.get("dataframe")
        if dataframe is None or dataframe.empty:
            return {"analysis": "No rows were returned, so there is no data to analyze."}

        summary = self._dataframe_summary(dataframe)
        result = self.llm.invoke(
            [
                SystemMessage(content=ANALYSIS_PROMPT),
                HumanMessage(
                    content=(
                        f"User question: {state['user_query']}\n\n"
                        f"DataFrame summary:\n{summary}"
                    )
                ),
            ]
        )
        return {"analysis": str(result.content)}

    @staticmethod
    def _dataframe_summary(dataframe: pd.DataFrame) -> str:
        numeric_summary = dataframe.describe(include="number").to_markdown()
        sample_rows = dataframe.head(10).to_markdown(index=False)
        columns = ", ".join(f"{col} ({dtype})" for col, dtype in dataframe.dtypes.items())
        return (
            f"Rows: {len(dataframe)}\n"
            f"Columns: {columns}\n\n"
            f"Numeric summary:\n{numeric_summary}\n\n"
            f"Sample rows:\n{sample_rows}"
        )
