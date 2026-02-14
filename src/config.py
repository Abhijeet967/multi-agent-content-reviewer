import os

from crewai import LLM


def get_llm() -> LLM:
    """Return the configured LLM instance.

    Reads from environment variables so the model is never hard-coded.
    Defaults to gpt-4o via OpenAI, but any OpenAI-compatible endpoint works.
    """
    return LLM(
        model=os.getenv("OPENAI_MODEL", "openai/gpt-4o"),
        temperature=float(os.getenv("LLM_TEMPERATURE", "0.2")),
    )
