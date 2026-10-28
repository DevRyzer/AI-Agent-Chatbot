from pydantic import BaseModel


class IncomingMessage(BaseModel):
    """Mensaje entrante ya normalizado (independiente del proveedor: hoy Twilio)."""

    message_sid: str
    phone_number: str  # sin el prefijo "whatsapp:"
    text: str = ""
    profile_name: str | None = None
    num_media: int = 0
