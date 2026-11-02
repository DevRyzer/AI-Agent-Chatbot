"""Persistencia de contactos, conversaciones y mensajes (la memoria del bot)."""
from datetime import timedelta

from sqlalchemy.orm import Session

from app.config import settings
from app.db.session import utcnow
from app.models.contacts import WhatsappContact
from app.models.conversation import Conversation
from app.models.message import Message
from app.services.data_service import messages_to_llm_format


def get_or_create_contact(db: Session, phone_number: str | None = None, profile_name: str | None = None):
    """Devuelve el contacto con ese teléfono; lo crea si es la primera vez que escribe."""

    contact = db.query(WhatsappContact).filter(WhatsappContact.phone_number == phone_number).first()
    if contact is None:
        contact = WhatsappContact(phone_number=phone_number, profile_name=profile_name)
        db.add(contact)
    elif profile_name and contact.profile_name != profile_name:
        contact.profile_name = profile_name

    db.commit()
    db.refresh(contact)
    return contact


def get_or_create_conversation(db: Session, contact: WhatsappContact) -> Conversation:
    """Devuelve la conversación activa del contacto o abre una nueva si pasó el tiempo de inactividad.

    Las conversaciones caducadas se marcan como 'closed'. La comparación de fechas se hace en SQL
    para evitar problemas de zonas horarias entre SQLite y PostgreSQL.
    """
    cutoff = utcnow() - timedelta(hours=settings.CONVERSATION_TIMEOUT_HOURS)

    db.query(Conversation).filter(
        Conversation.contact_id == contact.id,
        Conversation.status == "active",
        Conversation.updated_at < cutoff,
    ).update({"status": "closed"})

    conversation = (
        db.query(Conversation)
        .filter(Conversation.contact_id == contact.id, Conversation.status == "active")
        .order_by(Conversation.updated_at.desc())
        .first()
    )

    if conversation is None:
        conversation = Conversation(contact_id=contact.id)
        db.add(conversation)

    db.commit()
    db.refresh(conversation)
    return conversation


def message_exists(db: Session, twilio_sid: str) -> bool:
    """Indica si ya procesamos un mensaje con ese SID (Twilio reintenta si el webhook falla)."""
    return db.query(Message.id).filter(Message.twilio_sid == twilio_sid).first() is not None


def save_message(
    db: Session,
    conversation_id: int,
    role: str,
    content: str,
    twilio_sid: str | None = None,
) -> Message:
    """Guarda un mensaje y actualiza la marca de actividad de la conversación."""
    message = Message(
        conversation_id=conversation_id, role=role, content=content, twilio_sid=twilio_sid
    )
    db.add(message)
    db.query(Conversation).filter(Conversation.id == conversation_id).update(
        {"updated_at": utcnow()}
    )
    db.commit()
    db.refresh(message)
    return message


def get_history(db: Session, conversation_id: int, limit: int | None = None) -> list[dict]:
    """Devuelve los últimos N mensajes (orden cronológico) en formato {role, content} para el LLM."""
    limit = limit or settings.HISTORY_LIMIT
    rows = (
        db.query(Message)
        .filter(Message.conversation_id == conversation_id)
        .order_by(Message.id.desc())
        .limit(limit)
        .all()
    )
    return messages_to_llm_format(reversed(rows))
