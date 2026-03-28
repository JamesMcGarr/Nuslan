from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class ChatMessage:
    role: str  # "user" or "assistant"
    content: str


@dataclass
class ChatResponse:
    content: str
    provider: str


class AIProvider(ABC):
    """Abstract AI provider interface.

    Implement this to add a new AI provider (Gemini, Anthropic, self-hosted, etc.).
    Swap providers via NUSLAN_AI_PROVIDER environment variable.
    """

    @abstractmethod
    async def chat(
        self,
        messages: list[ChatMessage],
        system_prompt: str,
        user_context: dict | None = None,
    ) -> ChatResponse:
        ...

    @abstractmethod
    async def is_available(self) -> bool:
        ...
