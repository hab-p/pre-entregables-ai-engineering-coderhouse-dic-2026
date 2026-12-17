import asyncio
from collections.abc import AsyncIterator

from base import BaseLLMClient
from schemas import ChatMessage, GenerationParams, ModelResponse

RESPUESTA = (
    "La entropía es una magnitud que mide el desorden de un sistema. "
    "En termodinámica, indica cuánta energía no puede convertirse en trabajo útil: "
    "cuanto mayor es la entropía, mayor es el desorden y menor la energía disponible."
)


class MockClient(BaseLLMClient):
    async def generate(
        self, messages: list[ChatMessage], params: GenerationParams
    ) -> ModelResponse:
        await asyncio.sleep(0.5)
        return ModelResponse(provider="mock", content=RESPUESTA)

    async def stream(
        self, messages: list[ChatMessage], params: GenerationParams
    ) -> AsyncIterator[str]:
        for palabra in RESPUESTA.split():
            await asyncio.sleep(0.1)
            yield palabra + " "
