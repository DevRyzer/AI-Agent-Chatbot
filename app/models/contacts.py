from sqlalchemy import Column, DateTime, Integer, String
from sqlalchemy.orm import relationship

from app.db.session import Base, utcnow


class WhatsappContact(Base):
    """Persona que escribe al bot (identificada por su teléfono). Es el 'lead'."""

    __tablename__ = "whatsapp_contacts"

    id = Column(Integer, primary_key=True)
    phone_number = Column(String, nullable=False, unique=True, index=True)  # formato +34...
    profile_name = Column(String)  # nombre de perfil de WhatsApp (puede venir vacío)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)

    conversations = relationship("Conversation", back_populates="whatsapp_contact", foreign_keys="Conversation.whatsapp_contact_id")

class TelegramContact(Base):
    """User who writes to the bot (identified by their Telegram ID)."""
    __tablename__ = "telegram_contacts"

    id = Column(Integer, primary_key=True)
    telegram_id = Column(Integer, nullable=False, unique=True, index=True)  # Telegram user ID
    username = Column(String)  # Telegram username (can be empty)
    first_name = Column(String)  # Telegram first name
    last_name = Column(String)  # Telegram last name
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)

    conversations = relationship("Conversation", back_populates="telegram_contact", foreign_keys="Conversation.telegram_contact_id")