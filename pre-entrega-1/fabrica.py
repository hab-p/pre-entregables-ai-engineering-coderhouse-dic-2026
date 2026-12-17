import asyncio

import anthropic
import openai

from base import BaseLLMClient
from cliente_anthropic import AnthropicClient
from cliente_mock import MockClient
from cliente_openai import OpenAIClient
from config import settings
from schemas import ChatMessage, GenerationParams, ModelResponse

ERRORES_TEMPORALES = (
    TimeoutError,
    openai.RateLimitError,
    openai.APITimeoutError,
    openai.APIConnectionError,
    openai.InternalServerError,
    anthropic.RateLimitError,
    anthropic.APITimeoutError,
    anthropic.APIConnectionError,
    anthropic.InternalServerError,
)

ERRORES_PROVEEDOR = (openai.APIError, anthropic.APIError)


def crear_cliente() -> BaseLLMClient:
    proveedor = settings.llm_provider.strip().lower()
    if proveedor == "openai":
        if not settings.openai_api_key:
            raise ValueError("Falta OPENAI_API_KEY en el .env")
        return OpenAIClient()
    if proveedor == "anthropic":
        if not settings.anthropic_api_key:
            raise ValueError("Falta ANTHROPIC_API_KEY en el .env")
        return AnthropicClient()
    if proveedor == "mock":
        return MockClient()
    raise ValueError(f"Proveedor desconocido: {proveedor}")


async def generar_con_reintentos(
    cliente: BaseLLMClient,
    messages: list[ChatMessage],
    params: GenerationParams,
    intentos: int = 3,
) -> ModelResponse | None:
    for intento in range(1, intentos + 1):
        try:
            async with asyncio.timeout(30):
                return await cliente.generate(messages, params)
        except ERRORES_TEMPORALES as error:
            print(
                f"Error temporal: {error}. Intento {intento} de {intentos}",
                flush=True,
            )
            if intento < intentos:
                await asyncio.sleep(2**intento)
        except ERRORES_PROVEEDOR as error:
            print(f"Error del proveedor: {error}", flush=True)
            return None
    return None
