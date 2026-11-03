"""Funciones puras de transformación de datos (sin acceso a BD ni a APIs externas)."""
from typing import Any, Callable, Iterable

from app.models.message import Message
from app.models.property import Property
from app.schemas.incoming_message import TwilioIncomingMessage, TelegramIncomingMessage

# Valores que algunos modelos devuelven como texto cuando quieren decir "sin valor"
_NULL_LIKE = {"", "null", "none", "undefined", "n/a"}


def parse_twilio_form(form: dict) -> TwilioIncomingMessage:
    """Convierte el form-data que envía Twilio en un IncomingMessage. Lanza ValueError si faltan campos."""
    sid = form.get("MessageSid") or form.get("SmsMessageSid")
    sender = form.get("From")
    if not sid or not sender:
        raise ValueError("Faltan MessageSid o From en la petición de Twilio")

    return TwilioIncomingMessage(
        message_sid=sid,
        phone_number=str(sender).removeprefix("whatsapp:"),
        text=(form.get("Body") or "").strip(),
        profile_name=form.get("ProfileName"),
        num_media=int(form.get("NumMedia") or 0),
    )

def parse_telegram_form(form: dict) -> TelegramIncomingMessage:
    """Converts the JSON data sent by telegram into a TelegramIncomingMessage. Raises ValueError if required fields are missing."""
    message_id = form.get("message_id")
    text = form.get("text")
    if not message_id or not text:
        raise ValueError("Faltan campos requeridos en la petición de Telegram")

    return TelegramIncomingMessage(
        message_id=message_id,
        first_name=form.get("first_name"),
        last_name=form.get("last_name"),
        is_bot=form.get("is_bot", False),
        text=text.strip(),
    )

def messages_to_llm_format(messages: Iterable[Message]) -> list[dict]:
    """Transforma filas de la tabla messages al formato {role, content} que espera el LLM."""
    return [{"role": m.role, "content": m.content} for m in messages]


def properties_to_dicts(properties: Iterable[Property]) -> list[dict]:
    """Transforma inmuebles de la BD en diccionarios ligeros para devolver al LLM como resultado de tool."""
    return [
        {
            "id": p.id,
            "direccion": p.direccion,
            "zona": p.zona,
            "operacion": p.tipo_operacion,
            "precio_eur": p.precio,
            "metros": p.metros_cuadrados,
            "habitaciones": p.habitaciones,
            "descripcion": p.descripcion,
        }
        for p in properties
    ]


def sanitize_tool_args(raw: Any, casts: dict[str, Callable]) -> dict:
    """Limpia los argumentos de una tool: ignora claves desconocidas, nulos disfrazados ('null') y valores no convertibles."""
    if not isinstance(raw, dict):
        return {}

    clean = {}
    for key, cast in casts.items():
        value = raw.get(key)
        if value is None or (isinstance(value, str) and value.strip().lower() in _NULL_LIKE):
            continue
        try:
            clean[key] = cast(value)
        except (TypeError, ValueError):
            continue
    return clean
