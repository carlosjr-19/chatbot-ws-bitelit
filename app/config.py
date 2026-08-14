"""
Configuración del bot. Todo se carga desde variables de entorno (.env / Railway Variables).
"""
import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    # --- Chatwoot ---
    CHATWOOT_BASE_URL: str = os.environ["CHATWOOT_BASE_URL"].rstrip("/")  # ej: https://chatwoot-web-production-f3xx.up.railway.app
    CHATWOOT_ACCOUNT_ID: str = os.environ["CHATWOOT_ACCOUNT_ID"]
    CHATWOOT_API_ACCESS_TOKEN: str = os.environ["CHATWOOT_API_ACCESS_TOKEN"]  # Profile Settings > Access Token
    CHATWOOT_WEBHOOK_SECRET: str = os.environ.get("CHATWOOT_WEBHOOK_SECRET", "")  # opcional, para validar origen

    # ID del inbox de WhatsApp al que debe responder el bot. Si se deja vacío,
    # el bot responde a mensajes de CUALQUIER inbox de la cuenta (no recomendado
    # si tienes más de un canal, ej. un inbox de Website además del de WhatsApp).
    CHATWOOT_INBOX_ID: str = os.environ.get("CHATWOOT_INBOX_ID", "")

    # --- Anthropic / Claude ---
    ANTHROPIC_API_KEY: str = os.environ["ANTHROPIC_API_KEY"]
    CLAUDE_MODEL: str = os.environ.get("CLAUDE_MODEL", "claude-haiku-4-5-20251001")
    MAX_TOKENS: int = int(os.environ.get("CLAUDE_MAX_TOKENS", "500"))

    # --- Comportamiento del bot ---
    # Etiqueta/atributo que usamos para "apagar" el bot en una conversación
    # cuando una asesora toma el chat manualmente.
    BOT_PAUSE_LABEL: str = os.environ.get("BOT_PAUSE_LABEL", "bot-pausado")

    # Prompt de sistema del bot (personalidad, reglas, catálogo, etc.)
    SYSTEM_PROMPT: str = os.environ.get(
        "SYSTEM_PROMPT",
        "Eres un asistente de ventas por WhatsApp. Responde breve, claro y "
        "en español neutro. Si el cliente pide hablar con una persona, dilo "
        "y deja de responder automáticamente.",
    )


settings = Settings()
