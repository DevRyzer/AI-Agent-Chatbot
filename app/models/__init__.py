"""Importar todos los modelos aquí garantiza que SQLAlchemy los conozca al crear tablas."""
from app.models.contact import Contact
from app.models.conversation import Conversation
from app.models.message import Message
from app.models.property import Property
from app.models.property_search import PropertySearch

__all__ = ["Contact", "Conversation", "Message", "Property", "PropertySearch"]
