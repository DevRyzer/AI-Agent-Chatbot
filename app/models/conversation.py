from sqlalchemy import Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.db.session import Base, utcnow


class Conversation(Base):
    """Sesión de chat de un contacto. Se abre una nueva tras X horas de inactividad."""

    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True)
    whatsapp_contact_id = Column(Integer, ForeignKey("whatsapp_contacts.id"), nullable=True, index=True)
    telegram_contact_id = Column(Integer, ForeignKey("telegram_contacts.id"), nullable=True, index=True)
    status = Column(String, nullable=False, default="active")  # active | closed | handoff
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)

    whatsapp_contact = relationship("WhatsappContact", back_populates="conversations", foreign_keys=[whatsapp_contact_id])
    telegram_contact = relationship("TelegramContact", back_populates="conversations", foreign_keys=[telegram_contact_id])
    messages = relationship("Message", back_populates="conversation", order_by="Message.id")
