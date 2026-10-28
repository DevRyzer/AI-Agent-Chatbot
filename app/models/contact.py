from sqlalchemy import Column, DateTime, Integer, String
from sqlalchemy.orm import relationship

from app.db.session import Base, utcnow


class Contact(Base):
    """Persona que escribe al bot (identificada por su teléfono). Es el 'lead'."""

    __tablename__ = "contacts"

    id = Column(Integer, primary_key=True)
    phone_number = Column(String, nullable=False, unique=True, index=True)  # formato +34...
    profile_name = Column(String)  # nombre de perfil de WhatsApp (puede venir vacío)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)

    conversations = relationship("Conversation", back_populates="contact")
