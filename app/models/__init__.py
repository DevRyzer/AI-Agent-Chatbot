"""Importar todos los modelos aquí garantiza que SQLAlchemy los conozca al crear tablas."""
from app.models.contacts import WhatsappContact
from app.models.contacts import TelegramContact
from app.models.conversation import Conversation
from app.models.message import Message
from app.models.property import Property
from app.models.property_search import PropertySearch

__all__ = ["WhatsappContact", "TelegramContact", "Conversation", "Message", "Property", "PropertySearch"]
