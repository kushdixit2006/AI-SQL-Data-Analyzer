from langchain_groq import ChatGroq

from config.settings import get_settings
from llm.models import LLMConfig


def create_chat_model(config: LLMConfig | None = None) -> ChatGroq:
    """Create a ChatGroq model instance."""
    settings = get_settings()
    llm_config = config or LLMConfig(
        api_key=settings.groq_api_key,
        model=settings.groq_model,
        temperature=settings.temperature,
    )
    if not llm_config.api_key:
        raise ValueError("GROQ_API_KEY is required.")

    return ChatGroq(
        model=llm_config.model,
        api_key=llm_config.api_key,
        temperature=llm_config.temperature,
        streaming=llm_config.streaming,
    )
