"""
Backend del bot: recibe el webhook de Chatwoot cuando llega un mensaje de
WhatsApp, le pide una respuesta a Claude, y la publica de vuelta en Chatwoot.

Chatwoot firma cada webhook con HMAC-SHA256 usando el "Secret" que se ve al
crear/editar el webhook, y lo manda en el header X-Chatwoot-Signature junto
con X-Chatwoot-Timestamp. Validamos esa firma antes de procesar nada.

Para activarlo: Chatwoot > Settings > Integraciones > Webhooks > Add
  URL: https://tu-backend.up.railway.app/webhook/chatwoot
  Eventos: message_created
"""
import hashlib
import hmac
import json
import logging

from fastapi import FastAPI, HTTPException, Request

from .chatwoot_client import get_conversation_messages, send_message
from .claude_client import generate_reply
from .config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("whatsapp-bot")

app = FastAPI(title="WhatsApp CRM Bot")


@app.get("/health")
async def health():
    return {"status": "ok"}


def _verify_signature(raw_body: bytes, timestamp: str, signature: str) -> bool:
    if not (timestamp and signature and signature.startswith("sha256=")):
        return False
    expected = hmac.new(
        settings.CHATWOOT_WEBHOOK_SECRET.encode(),
        f"{timestamp}.{raw_body.decode()}".encode(),
        hashlib.sha256,
    ).hexdigest()
    return hmac.compare_digest(f"sha256={expected}", signature)


def _skip(reason: str) -> dict:
    logger.info("SKIP: %s", reason)
    return {"skipped": reason}


@app.post("/webhook/chatwoot")
async def chatwoot_webhook(request: Request):
    raw_body = await request.body()

    if settings.CHATWOOT_WEBHOOK_SECRET:
        signature = request.headers.get("x-chatwoot-signature", "")
        timestamp = request.headers.get("x-chatwoot-timestamp", "")
        if not _verify_signature(raw_body, timestamp, signature):
            logger.warning("Firma de webhook inválida")
            raise HTTPException(status_code=401, detail="invalid signature")

    payload = json.loads(raw_body)
    logger.info("Webhook recibido: event=%s", payload.get("event"))

    if payload.get("event") != "message_created":
        return _skip(f"event={payload.get('event')}")

    message_type = payload.get("message_type")
    is_private = payload.get("private", False)
    conversation = payload.get("conversation", {})
    conversation_id = conversation.get("id")

    if message_type != "incoming" or is_private or not conversation_id:
        return _skip(f"message_type={message_type} private={is_private} conv_id={conversation_id}")

    if settings.CHATWOOT_INBOX_ID:
        inbox_id = str(
            payload.get("inbox", {}).get("id")
            or conversation.get("inbox_id")
            or ""
        )
        if inbox_id != str(settings.CHATWOOT_INBOX_ID):
            return _skip(f"inbox {inbox_id!r} != CHATWOOT_INBOX_ID {settings.CHATWOOT_INBOX_ID!r}")

    labels = conversation.get("labels", [])
    if settings.BOT_PAUSE_LABEL in labels:
        return _skip("bot paused for this conversation")

    user_message = payload.get("content", "")
    if not user_message:
        return _skip("empty content")

    try:
        recent = await get_conversation_messages(conversation_id, limit=10)
        history = _to_claude_history(recent)

        logger.info("Pidiendo respuesta a Claude para conversación %s", conversation_id)
        reply = await generate_reply(history, user_message)
        logger.info("Respuesta de Claude: %r", reply)
        if reply:
            await send_message(conversation_id, reply)
            logger.info("Respuesta enviada a Chatwoot")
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
        role = "assistant" if m.get("message_type") == 1 else "user"
        history.append({"role": role, "content": content})
    return history
