"""
Cliente de Claude con prompt caching para abaratar el costo por mensaje.
"""
from anthropic import AsyncAnthropic

from .config import settings

_client = AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)


async def generate_reply(history: list[dict], user_message: str) -> str:
    messages = history + [{"role": "user", "content": user_message}]

    response = await _client.messages.create(
        model=settings.CLAUDE_MODEL,
        max_tokens=settings.MAX_TOKENS,
        system=[
            {
                "type": "text",
                "text": settings.SYSTEM_PROMPT,
                "cache_control": {"type": "ephemeral"},
            }
        ],
        messages=messages,
    )

    return "".join(block.text for block in response.content if block.type == "text").strip()
