from pydantic import BaseModel

"""
In this file we define the schemas for incoming messages from
diferents platforms (Telegram, Whatsapp, etc...)"
"""
class TwilioIncomingMessage(BaseModel):
    """Mensaje entrante ya normalizado (independiente del proveedor: hoy Twilio)."""

    message_sid: str
    phone_number: str  # sin el prefijo "whatsapp:"
    text: str = ""
    profile_name: str | None = None
    num_media: int = 0

class TelegramIncomingMessage(BaseModel):
    message_sid: str
    first_name: str | None = None
    last_name: str | None = None
    is_bot: bool
    text: str = ""