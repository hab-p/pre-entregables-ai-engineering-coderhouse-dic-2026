from collections.abc import AsyncIterator

from openai import AsyncOpenAI

from base import BaseLLMClient
from config import settings
from schemas import ChatMessage, GenerationParams, ModelResponse


class OpenAIClient(BaseLLMClient):
    def __init__(self) -> None:
        base_url = (settings.openai_base_url or "").strip() or None
        self.client = AsyncOpenAI(
            api_key=settings.openai_api_key.get_secret_value(),
            base_url=base_url,
        )
        self.model = settings.openai_model

    @staticmethod
    def _formatear(messages: list[ChatMessage]) -> list[dict[str, str]]:
        return [{"role": m.role, "content": m.content} for m in messages]

    async def generate(
        self, messages: list[ChatMessage], params: GenerationParams
    ) -> ModelResponse:
        resp = await self.client.chat.completions.create(
            model=self.model,
            messages=self._formatear(messages),
            temperature=params.temperature,
            max_tokens=params.max_tokens,
        )
        contenido = resp.choices[0].message.content or ""
        return ModelResponse(provider="openai", content=contenido)

    async def stream(
        self, messages: list[ChatMessage], params: GenerationParams
    ) -> AsyncIterator[str]:
        respuesta = await self.client.chat.completions.create(
            model=self.model,
            messages=self._formatear(messages),
            temperature=params.temperature,
            max_tokens=params.max_tokens,
            stream=True,
        )
        async for chunk in respuesta:
            if chunk.choices and chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content
