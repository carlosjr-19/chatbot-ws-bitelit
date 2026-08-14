"""
Cliente delgado para la API de Chatwoot.
Docs: https://www.chatwoot.com/developers/api/
"""
import httpx

from .config import settings

_BASE = f"{settings.CHATWOOT_BASE_URL}/api/v1/accounts/{settings.CHATWOOT_ACCOUNT_ID}"
_HEADERS = {"api_access_token": settings.CHATWOOT_API_ACCESS_TOKEN}


async def send_message(conversation_id: int, content: str, private: bool = False) -> dict:
    """Envía un mensaje saliente a una conversación (lo que el cliente ve en WhatsApp)."""
    url = f"{_BASE}/conversations/{conversation_id}/messages"
    payload = {"content": content, "message_type": "outgoing", "private": private}
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.post(url, json=payload, headers=_HEADERS)
        r.raise_for_status()
        return r.json()


async def get_conversation(conversation_id: int) -> dict:
    """Trae la conversación completa, incluyendo labels y assignee."""
    url = f"{_BASE}/conversations/{conversation_id}"
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.get(url, headers=_HEADERS)
        r.raise_for_status()
        return r.json()


async def get_conversation_messages(conversation_id: int, limit: int = 10) -> list[dict]:
    """Trae el historial reciente para dar contexto a Claude."""
    url = f"{_BASE}/conversations/{conversation_id}/messages"
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.get(url, headers=_HEADERS)
        r.raise_for_status()
        data = r.json()
        payload = data.get("payload", data)
        return payload[-limit:]


async def update_contact_attributes(contact_id: int, attributes: dict) -> dict:
    """
    Guarda información del CRM en el contacto (custom_attributes), por ejemplo:
    {"presupuesto": "5000-8000", "producto_interes": "Plan Pro", "etapa": "negociacion"}
    """
    url = f"{_BASE}/contacts/{contact_id}"
    payload = {"custom_attributes": attributes}
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.put(url, json=payload, headers=_HEADERS)
        r.raise_for_status()
        return r.json()


async def toggle_bot_label(conversation_id: int, label: str, add: bool) -> None:
    """Agrega o quita una etiqueta (ej. 'bot-pausado') para que una asesora
    pueda tomar control manual del chat sin que el bot le pise las respuestas."""
    url = f"{_BASE}/conversations/{conversation_id}/labels"
    async with httpx.AsyncClient(timeout=15) as client:
        current = await client.get(url, headers=_HEADERS)
        current.raise_for_status()
        labels = set(current.json().get("payload", []))
        if add:
            labels.add(label)
        else:
            labels.discard(label)
        r = await client.post(url, json={"labels": list(labels)}, headers=_HEADERS)
        r.raise_for_status()
