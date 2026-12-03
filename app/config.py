"""Configuración central. Todo se lee de variables de entorno / archivo .env."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Ajustes de la aplicación (validados al arrancar)."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Base de datos
    DATABASE_URL: str

    # IA
    GROQ_API_KEY: str
    AI_MODEL: str

    # Twilio
    TWILIO_ACCOUNT_SID: str
    TWILIO_AUTH_TOKEN: str
    TWILIO_WHATSAPP_NUMBER: str
    PUBLIC_BASE_URL: str = "https://rendition-gander-padded.ngrok-free.dev"
    VALIDATE_TWILIO_SIGNATURE: bool = False

    # Negocio / comportamiento
    AGENCY_NAME: str = "Inmobiliaria Horizonte"
    HISTORY_LIMIT: int = 10
    CONVERSATION_TIMEOUT_HOURS: int = 24000
    DEBUG_ENDPOINTS: bool = False
    HISTORY_LIMIT: int = 15

    # Telegram

    TELEGRAM_BOT_TOKEN: str


settings = Settings()
