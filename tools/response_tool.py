from graph.state import AnalystState


class ResponseTool:
    """Compose the final response for the presentation layer."""

    def __call__(self, state: AnalystState) -> AnalystState:
        parts: list[str] = []

        if state.get("answer"):
            parts.append(state["answer"])
        if state.get("analysis"):
            parts.append(f"Insights:\n{state['analysis']}")
        if state.get("chart"):
            chart_type = state.get("chart_type") or "chart"
            parts.append(f"Generated a {chart_type} visualization.")

        answer = "\n\n".join(parts).strip()
        if not answer:
            answer = "I could not produce an answer for this request."

        return {"answer": answer}
