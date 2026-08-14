# WhatsApp CRM Bot — Railway

Backend que conecta Chatwoot (en Railway) con Claude para responder
mensajes de WhatsApp automáticamente.

## Variables de entorno (Railway > tu servicio > Variables)

- CHATWOOT_BASE_URL: URL pública de tu servicio chatwoot-web en Railway.
- CHATWOOT_ACCOUNT_ID: normalmente 1.
- CHATWOOT_API_ACCESS_TOKEN: Profile Settings > Access Token en Chatwoot.
- CHATWOOT_INBOX_ID: ID del inbox de WhatsApp (Settings > Inboxes > tu inbox, revisa la URL).
- ANTHROPIC_API_KEY: tu API key de console.anthropic.com.
- SYSTEM_PROMPT: personalidad y reglas del bot.

## Deploy en Railway (vía GitHub)

1. Sube esta carpeta a un repo de GitHub.
2. En Railway: New → Deploy from GitHub repo → selecciona el repo. Railway detecta el Dockerfile automáticamente.
3. En el servicio creado, pestaña Variables, agrega todas las de arriba.
4. Cuando termine el deploy, Railway te da una URL pública (Settings > Networking > Generate Domain si no la tiene).
5. En Chatwoot: Settings > Integrations > Webhooks > Add webhook
   URL: https://<tu-servicio>.up.railway.app/webhook/chatwoot
   Evento: Message Created

## Pausar el bot en un chat puntual

Etiqueta la conversación con `bot-pausado` en Chatwoot y el bot deja de responder ahí.

## Guardar datos de CRM automáticamente

`chatwoot_client.update_contact_attributes()` escribe en los custom_attributes
del contacto (defínelos antes en Settings > Custom Attributes).
