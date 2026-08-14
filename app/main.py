"""
Backend del bot: recibe el webhook de Chatwoot cuando llega un mensaje de
WhatsApp, le pide una respuesta a Claude, y la publica de vuelta en Chatwoot.

Para activarlo: Chatwoot > Settings > Integrations > Webhooks > Add
  URL: https://tu-backend.up.railway.app/webhook/chatwoot
  Eventos: message_created
"""
import logging

from fastapi import FastAPI, Request

from .chatwoot_client import get_conversation_messages, send_message
from .claude_client import generate_reply
from .config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("whatsapp-bot")

app = FastAPI(title="WhatsApp CRM Bot")


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/webhook/chatwoot")
async def chatwoot_webhook(request: Request):
    payload = await request.json()

    if payload.get("event") != "message_created":
        return {"skipped": "not message_created"}

    message_type = payload.get("message_type")
    is_private = payload.get("private", False)
    conversation = payload.get("conversation", {})
    conversation_id = conversation.get("id")

    if message_type != "incoming" or is_private or not conversation_id:
        return {"skipped": "not an incoming customer message"}

    # Si configuraste CHATWOOT_INBOX_ID, ignoramos mensajes de cualquier
    # otro inbox (ej. un inbox de Website que tengas en la misma cuenta).
    if settings.CHATWOOT_INBOX_ID:
        inbox_id = str(
            payload.get("inbox", {}).get("id")
            or conversation.get("inbox_id")
            or ""
        )
        if inbox_id != str(settings.CHATWOOT_INBOX_ID):
            return {"skipped": f"inbox {inbox_id} != {settings.CHATWOOT_INBOX_ID}"}

    # Si una asesora ya está atendiendo el chat manualmente, el bot se calla.
    labels = conversation.get("labels", [])
    if settings.BOT_PAUSE_LABEL in labels:
        logger.info("Bot pausado en conversación %s, no respondo", conversation_id)
        return {"skipped": "bot paused for this conversation"}

    user_message = payload.get("content", "")
    if not user_message:
        return {"skipped": "empty content"}

    try:
        recent = await get_conversation_messages(conversation_id, limit=10)
        history = _to_claude_history(recent)

        reply = await generate_reply(history, user_message)
        if reply:
            await send_message(conversation_id, reply)
    except Exception:
        logger.exception("Error generando/enviando respuesta para conversación %s", conversation_id)
        return {"error": "internal"}

    return {"ok": True}


def _to_claude_history(chatwoot_messages: list[dict]) -> list[dict]:
    history = []
    for m in chatwoot_messages:
        content = (m.get("content") or "").strip()
        if not content:
            continue
        role = "assistant" if m.get("message_type") == 1 else "user"  # 1 = outgoing
        history.append({"role": role, "content": content})
    return history
