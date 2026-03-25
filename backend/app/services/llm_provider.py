"""
Pluggable LLM provider abstraction.
Swap out the implementation without touching any other service.
Currently backed by OpenAI — add Anthropic / Bedrock / local by subclassing.
"""
import logging
from abc import ABC, abstractmethod
from openai import AsyncOpenAI

from app.config import settings

logger = logging.getLogger(__name__)


class BaseLLMProvider(ABC):
    @abstractmethod
    async def chat(self, messages: list[dict], **kwargs) -> str:
        ...

    @abstractmethod
    async def embed(self, text: str) -> list[float]:
        ...


class OpenAIProvider(BaseLLMProvider):
    def __init__(self):
        self._client = AsyncOpenAI(api_key=settings.openai_api_key)

    async def chat(self, messages: list[dict], temperature: float = 0.3, **kwargs) -> str:
        response = await self._client.chat.completions.create(
            model=settings.llm_model,
            messages=messages,
            temperature=temperature,
            **kwargs,
        )
        return response.choices[0].message.content or ""

    async def embed(self, text: str) -> list[float]:
        response = await self._client.embeddings.create(
            model=settings.embedding_model,
            input=text,
        )
        return response.data[0].embedding


# Singleton — swap class here to change provider globally
_provider: BaseLLMProvider | None = None


def get_llm_provider() -> BaseLLMProvider:
    global _provider
    if _provider is None:
        _provider = OpenAIProvider()
        logger.info("LLM provider: OpenAI (%s)", settings.llm_model)
    return _provider
