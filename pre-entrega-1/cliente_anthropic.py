from collections.abc import AsyncIterator

from anthropic import AsyncAnthropic

from base import BaseLLMClient
from config import settings
from schemas import ChatMessage, GenerationParams, ModelResponse


def separar_system(
    messages: list[ChatMessage],
) -> tuple[str | None, list[dict[str, str]]]:
    system = "\n".join(m.content for m in messages if m.role == "system") or None
    resto = [
        {"role": m.role, "content": m.content}
        for m in messages
        if m.role != "system"
    ]
    return system, resto


class AnthropicClient(BaseLLMClient):
    def __init__(self) -> None:
        self.client = AsyncAnthropic(
            api_key=settings.anthropic_api_key.get_secret_value()
        )
        self.model = settings.anthropic_model

    async def generate(
        self, messages: list[ChatMessage], params: GenerationParams
    ) -> ModelResponse:
        system, resto = separar_system(messages)
        kwargs: dict = {
            "model": self.model,
            "messages": resto,
            "max_tokens": params.max_tokens,
        }
        if system:
            kwargs["system"] = system
        resp = await self.client.messages.create(**kwargs)
        return ModelResponse(provider="anthropic", content=resp.content[0].text)

    async def stream(
        self, messages: list[ChatMessage], params: GenerationParams
    ) -> AsyncIterator[str]:
        system, resto = separar_system(messages)
        kwargs: dict = {
            "model": self.model,
            "messages": resto,
            "max_tokens": params.max_tokens,
        }
        if system:
            kwargs["system"] = system
        async with self.client.messages.stream(**kwargs) as respuesta:
            async for pedazo in respuesta.text_stream:
                yield pedazo
