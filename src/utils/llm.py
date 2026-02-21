
"""
Unified LLM and Embeddings factory.
API key and base_url configured in one place.
"""
import os
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from .config_loader import get_config


def get_llm(temperature: float | None = None, max_tokens: int | None = None) -> ChatOpenAI:
    cfg = get_config()["llm"]
    return ChatOpenAI(
        model=cfg["model"],
        api_key=_key(),
        base_url=cfg["base_url"],
        temperature=temperature if temperature is not None else cfg["temperature"],
        max_tokens=max_tokens or cfg["max_tokens"],
    )


def get_embeddings() -> OpenAIEmbeddings:
    cfg = get_config()["embeddings"]
    return OpenAIEmbeddings(
        model=cfg["model"],
        api_key=_key(),
        base_url=cfg["base_url"],
    )


def _key() -> str:
    k = os.getenv("OPENAI_API_KEY") or os.getenv("CMU_API_KEY")
    if not k:
        raise EnvironmentError("Set OPENAI_API_KEY or CMU_API_KEY in your environment.")
    return k
