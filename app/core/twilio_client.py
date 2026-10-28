"""Cliente de Twilio: envío de mensajes de WhatsApp y respuestas TwiML."""
from functools import lru_cache

from twilio.rest import Client
from twilio.twiml.messaging_response import MessagingResponse

from app.config import settings

# Límite de caracteres por mensaje de WhatsApp en Twilio
MAX_WHATSAPP_LENGTH = 1600


@lru_cache
def _get_client() -> Client:
    """Crea el cliente de Twilio la primera vez que se necesita (así /debug/chat funciona sin credenciales)."""
    return Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)


def to_whatsapp_address(phone_number: str) -> str:
    """Añade el prefijo 'whatsapp:' si falta (Twilio lo exige para WhatsApp)."""
    return phone_number if phone_number.startswith("whatsapp:") else f"whatsapp:{phone_number}"


def send_message(to: str, message: str) -> str:
    """Envía un WhatsApp activo (vía API REST) y devuelve el SID del mensaje. Es una llamada bloqueante."""
    sent = _get_client().messages.create(
        from_=settings.TWILIO_WHATSAPP_NUMBER,
        to=to_whatsapp_address(to),
        body=message[:MAX_WHATSAPP_LENGTH],
    )
    return sent.sid


def empty_response() -> str:
    """TwiML vacío: confirma a Twilio que recibimos el mensaje sin responder en la misma petición."""
    return str(MessagingResponse())
