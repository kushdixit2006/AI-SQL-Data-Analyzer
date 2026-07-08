import logging
import re
from typing import Any

import pandas as pd
from langchain_community.agent_toolkits import SQLDatabaseToolkit
from langchain_community.utilities import SQLDatabase
from langchain_core.messages import HumanMessage, SystemMessage
from sqlalchemy.engine import Engine

from config.constants import READ_ONLY_SQL_PREFIXES
from database.schema import describe_schema
from graph.state import AnalystState
from prompts.sql_prompt import SQL_ANSWER_PROMPT, SQL_GENERATION_PROMPT

LOGGER = logging.getLogger(__name__)


class SQLTool:
    """Generate safe SQL, execute it, and summarize the result."""

    def __init__(self, engine: Engine, llm: Any) -> None:
        self.engine = engine
        self.llm = llm
        self.database = SQLDatabase(engine)
        self.toolkit = SQLDatabaseToolkit(db=self.database, llm=llm)

    def __call__(self, state: AnalystState) -> AnalystState:
        user_query = state["user_query"]
        schema = describe_schema(self.engine)
        sql_query = self._generate_sql(user_query, schema)
        self._validate_read_only(sql_query)
        dataframe = pd.read_sql(sql_query, self.engine)
        answer = self._summarize(user_query, sql_query, dataframe)

        LOGGER.info("Executed SQL query: %s", sql_query)
        return {
            "sql_query": sql_query,
            "dataframe": dataframe,
            "answer": answer,
            "metadata": {
                **state.get("metadata", {}),
                "row_count": len(dataframe),
                "column_count": len(dataframe.columns),
            },
        }

    def _generate_sql(self, user_query: str, schema: str) -> str:
        result = self.llm.invoke(
            [
                SystemMessage(content=SQL_GENERATION_PROMPT),
                HumanMessage(
                    content=(
                        f"Schema:\n{schema}\n\n"
                        f"Question:\n{user_query}\n\n"
                        "SQL:"
                    )
                ),
            ]
        )
        return self._clean_sql(result.content)

    def _summarize(
        self,
        user_query: str,
        sql_query: str,
        dataframe: pd.DataFrame,
    ) -> str:
        preview = dataframe.head(20).to_markdown(index=False)
        result = self.llm.invoke(
            [
                SystemMessage(content=SQL_ANSWER_PROMPT),
                HumanMessage(
                    content=(
                        f"Question: {user_query}\n"
                        f"SQL: {sql_query}\n"
                        f"Rows returned: {len(dataframe)}\n"
                        f"Result preview:\n{preview}"
                    )
                ),
            ]
        )
        return str(result.content)

    @staticmethod
    def _clean_sql(content: str) -> str:
        sql = re.sub(r"```(?:sql)?|```", "", content, flags=re.IGNORECASE).strip()
        sql = sql.rstrip(";")
        return sql

    @staticmethod
    def _validate_read_only(sql_query: str) -> None:
        normalized = sql_query.strip().lower()
        if not normalized.startswith(READ_ONLY_SQL_PREFIXES):
            raise ValueError("Only read-only SQL queries are allowed.")
        blocked = re.search(
            r"\b(insert|update|delete|drop|alter|truncate|create|replace|grant|revoke)\b",
            normalized,
        )
        if blocked:
            raise ValueError("Generated SQL contains a blocked write operation.")
