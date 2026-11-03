"""Persistencia de contactos, conversaciones y mensajes (la memoria del bot)."""
from datetime import timedelta

from sqlalchemy.orm import Session

from app.config import settings
from app.db.session import utcnow
from app.models.contacts import TelegramContact
from app.models.conversation import Conversation
from app.models.message import Message
from app.services.data_service import messages_to_llm_format


def get_or_create_contact(db: Session, username: str | None = None, first_name: str | None = None, last_name: str | None = None, telegram_id: int | None = None):
    """Devuelve el contacto con ese nombre de usuario; lo crea si es la primera vez que escribe."""

    contact = db.query(TelegramContact).filter(TelegramContact.telegram_id == telegram_id).first()
    if contact is None:
        contact = TelegramContact(username=username, first_name=first_name, last_name=last_name, telegram_id=telegram_id)
        db.add(contact)
    elif username and contact.username != username:
        contact.username = username

    db.commit()
    db.refresh(contact)
    return contact


def get_or_create_conversation(db: Session, contact: TelegramContact) -> Conversation:
    """Devuelve la conversación activa del contacto o abre una nueva si pasó el tiempo de inactividad.

    Las conversaciones caducadas se marcan como 'closed'. La comparación de fechas se hace en SQL
    para evitar problemas de zonas horarias entre SQLite y PostgreSQL.
    """
    cutoff = utcnow() - timedelta(hours=settings.CONVERSATION_TIMEOUT_HOURS)

    db.query(Conversation).filter(
        Conversation.telegram_contact_id == contact.id,
        Conversation.status == "active",
        Conversation.updated_at < cutoff,
    ).update({"status": "closed"})

    conversation = (
        db.query(Conversation)
        .filter(Conversation.telegram_contact_id == contact.id, Conversation.status == "active")
        .order_by(Conversation.updated_at.desc())
        .first()
    )

    if conversation is None:
        conversation = Conversation(telegram_contact_id=contact.id)
        db.add(conversation)

    db.commit()
    db.refresh(conversation)
    return conversation


def message_exists(db: Session, message_id: str) -> bool:
    """Indica si ya procesamos un mensaje con ese ID """
    return db.query(Message.id).filter(Message.message_id == str(message_id)).first() is not None


def save_message(
    db: Session,
    conversation_id: int,
    role: str,
    content: str,
    message_id: str | None = None,
) -> Message:
    """Guarda un mensaje y actualiza la marca de actividad de la conversación."""

    print(f"MENSAJEEEEEEEEEEEEEEEE: {message_id}")
    message = Message(
        conversation_id=conversation_id, role=role, content=content, message_id=message_id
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
