import json
import logging
import re
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage

from config.constants import SUPPORTED_CHART_TYPES
from graph.state import AnalystState
from prompts.supervisor_prompt import SUPERVISOR_PROMPT

LOGGER = logging.getLogger(__name__)


class SupervisorPlanner:
    """Plan graph execution without performing work."""

    def __init__(self, llm: Any, available_nodes: list[str]) -> None:
        self.llm = llm
        self.available_nodes = set(available_nodes)

    def plan(self, state: AnalystState) -> dict[str, Any]:
        user_query = state["user_query"]
        try:
            result = self.llm.invoke(
                [
                    SystemMessage(content=SUPERVISOR_PROMPT),
                    HumanMessage(content=f"User question: {user_query}"),
                ]
            )
            payload = json.loads(self._json_text(result.content))
            plan = self._validate_plan(payload.get("plan", []))
            chart_type = payload.get("chart_type")
        except Exception as exc:
            LOGGER.warning("LLM supervisor fallback used: %s", exc)
            plan = self._heuristic_plan(user_query)
            chart_type = self._explicit_chart_type(user_query)

        return {
            "execution_plan": plan,
            "completed_nodes": [],
            "next_node": plan[0],
            "chart_type": chart_type if chart_type in SUPPORTED_CHART_TYPES else None,
            "metadata": {
                **state.get("metadata", {}),
                "available_nodes": sorted(self.available_nodes),
            },
        }

    def _validate_plan(self, plan: list[str]) -> list[str]:
        valid = [step for step in plan if step in self.available_nodes]
        if "sql" not in valid:
            valid.insert(0, "sql")
        if "response" not in valid:
            valid.append("response")
        if valid.index("response") != len(valid) - 1:
            valid = [step for step in valid if step != "response"] + ["response"]
        return valid

    def _heuristic_plan(self, query: str) -> list[str]:
        lowered = query.lower()
        plan = ["sql"]
        if self._explicit_chart_type(lowered) or any(
            token in lowered for token in ("chart", "plot", "graph", "visualize")
        ):
            plan.append("visualization")
        if any(
            token in lowered
            for token in (
                "insight",
                "trend",
                "anomaly",
                "analyze",
                "highest",
                "lowest",
                "growth",
                "compare",
                "explain",
            )
        ):
            plan.append("analysis")
        plan.append("response")
        return [step for step in plan if step in self.available_nodes]

    @staticmethod
    def _explicit_chart_type(query: str) -> str | None:
        for chart_type in SUPPORTED_CHART_TYPES:
            if re.search(rf"\b{chart_type}\b", query):
                return chart_type
        return None

    @staticmethod
    def _json_text(content: str) -> str:
        match = re.search(r"\{.*\}", content, flags=re.DOTALL)
        return match.group(0) if match else content
