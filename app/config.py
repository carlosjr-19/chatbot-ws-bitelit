"""
Configuración del bot. Todo se carga desde variables de entorno (.env / Railway Variables).
"""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

_BASE_INSTRUCTIONS = (
    "Eres un asistente de ventas por WhatsApp. Responde breve, claro y "
    "en español neutro, usando SOLO la información del negocio que se te da "
    "abajo. Si te preguntan algo que no está ahí, dilo honestamente y ofrece "
    "pasar la conversación con una asesora en vez de inventar una respuesta. "
    "Si el cliente pide hablar con una persona, dilo y deja de responder "
    "automáticamente."
)


def _load_knowledge() -> str:
    """
    Lee knowledge/negocio.md (info de la empresa: catálogo, precios, FAQs,
    políticas) y lo agrega al system prompt. Edita ese archivo para
    actualizar lo que el bot sabe — no hace falta tocar código.
    """
    path = Path(__file__).resolve().parent.parent / "knowledge" / "negocio.md"
    if not path.exists():
        return ""
    content = path.read_text(encoding="utf-8").strip()
    return f"\n\n--- Información del negocio ---\n{content}" if content else ""


class Settings:
    # --- Chatwoot ---
    CHATWOOT_BASE_URL: str = os.environ["CHATWOOT_BASE_URL"].rstrip("/")
    CHATWOOT_ACCOUNT_ID: str = os.environ["CHATWOOT_ACCOUNT_ID"]
    CHATWOOT_API_ACCESS_TOKEN: str = os.environ["CHATWOOT_API_ACCESS_TOKEN"]
    CHATWOOT_WEBHOOK_SECRET: str = os.environ.get("CHATWOOT_WEBHOOK_SECRET", "")

    CHATWOOT_INBOX_ID: str = os.environ.get("CHATWOOT_INBOX_ID", "")

    # --- Anthropic / Claude ---
    ANTHROPIC_API_KEY: str = os.environ["ANTHROPIC_API_KEY"]
    CLAUDE_MODEL: str = os.environ.get("CLAUDE_MODEL", "claude-haiku-4-5-20251001")
    MAX_TOKENS: int = int(os.environ.get("CLAUDE_MAX_TOKENS", "500"))

    # --- Comportamiento del bot ---
    BOT_PAUSE_LABEL: str = os.environ.get("BOT_PAUSE_LABEL", "bot-pausado")

    # Prompt de sistema = instrucciones base + lo que definas en
    # knowledge/negocio.md. Si prefieres controlarlo todo por variable de
    # entorno en vez del archivo, define SYSTEM_PROMPT y esa reemplaza todo.
    SYSTEM_PROMPT: str = os.environ.get(
        "SYSTEM_PROMPT", _BASE_INSTRUCTIONS + _load_knowledge()
    )


settings = Settings()
