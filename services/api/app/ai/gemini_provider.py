import google.generativeai as genai

from app.ai.provider import AIProvider, ChatMessage, ChatResponse
from app.config import settings


class GeminiProvider(AIProvider):
    def __init__(self):
        genai.configure(api_key=settings.gemini_api_key)
        self._model = genai.GenerativeModel("gemini-2.0-flash")

    async def chat(
        self,
        messages: list[ChatMessage],
        system_prompt: str,
        user_context: dict | None = None,
    ) -> ChatResponse:
        history = []
        for msg in messages[:-1]:
            history.append(
                {
                    "role": "user" if msg.role == "user" else "model",
                    "parts": [msg.content],
                }
            )

        chat = self._model.start_chat(history=history)

        # Build the prompt with system context
        current_message = messages[-1].content if messages else ""
        full_prompt = f"{system_prompt}\n\n{current_message}"

        response = await chat.send_message_async(full_prompt)
        return ChatResponse(content=response.text, provider="gemini")

    async def is_available(self) -> bool:
        return bool(settings.gemini_api_key)
