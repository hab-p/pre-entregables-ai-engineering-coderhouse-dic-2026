from abc import ABC, abstractmethod
from collections.abc import AsyncIterator

from schemas import ChatMessage, GenerationParams, ModelResponse


class BaseLLMClient(ABC):
    @abstractmethod
    async def generate(
        self, messages: list[ChatMessage], params: GenerationParams
    ) -> ModelResponse: ...

    @abstractmethod
    def stream(
        self, messages: list[ChatMessage], params: GenerationParams
    ) -> AsyncIterator[str]: ...
