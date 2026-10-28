"""Envía una plantilla de WhatsApp de prueba. Uso: python -m scripts.send_template_test
Destino y plantilla se leen del .env (TEST_WHATSAPP_TO, TEST_TEMPLATE_SID): no dejes teléfonos en el código."""
import json

from pydantic_settings import BaseSettings, SettingsConfigDict

from app.config import settings
from app.core.twilio_client import _get_client


class _TestSettings(BaseSettings):
    """Variables extra que solo usa este script."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    TEST_WHATSAPP_TO: str
    TEST_TEMPLATE_SID: str


def main() -> None:
    """Manda la plantilla con variables de ejemplo e imprime el SID y el estado."""
    cfg = _TestSettings()
    message = _get_client().messages.create(
        from_=settings.TWILIO_WHATSAPP_NUMBER,
        to=cfg.TEST_WHATSAPP_TO,
        content_sid=cfg.TEST_TEMPLATE_SID,
        content_variables=json.dumps({"1": "29 September 2026", "2": "20:30"}),
    )
    print("SID:", message.sid)
    print("STATUS:", message.status)


if __name__ == "__main__":
    main()
