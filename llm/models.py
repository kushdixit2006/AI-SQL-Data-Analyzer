from dataclasses import dataclass


@dataclass(frozen=True)
class LLMConfig:
    """LLM construction parameters."""

    api_key: str
    model: str
    temperature: float = 0.0
    streaming: bool = False
