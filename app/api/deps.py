"""Dependencias compartidas de la API."""
from fastapi import HTTPException, Request
from twilio.request_validator import RequestValidator

from app.config import settings


async def verify_twilio_signature(request: Request) -> None:
    """Comprueba la cabecera X-Twilio-Signature para asegurar que la petición viene de Twilio.

    Se activa con VALIDATE_TWILIO_SIGNATURE=true. Requiere PUBLIC_BASE_URL (la URL pública exacta, p. ej. ngrok).
    """
    if not settings.VALIDATE_TWILIO_SIGNATURE:
        return

    form = await request.form()
    signature = request.headers.get("X-Twilio-Signature", "")
    url = f"{settings.PUBLIC_BASE_URL}{request.url.path}"

    if not RequestValidator(settings.TWILIO_AUTH_TOKEN).validate(url, dict(form), signature):
        raise HTTPException(status_code=403, detail="Firma de Twilio inválida")
