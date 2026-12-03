from app.db.session import SessionLocal
from app.models.message import Message
from app.models.conversation import Conversation 
from app.models.contacts import TelegramContact, WhatsappContact 

from sqlalchemy import delete, select


db = SessionLocal()

async def clear_history(telegram_id: int) -> None:
    """Borra el historial de la conversación."""
    subquery = (select(Conversation.id)
                .join(TelegramContact, Conversation.telegram_contact_id == TelegramContact.id)
                .where(TelegramContact.telegram_id == telegram_id)

    )
    stmt = (
        delete(Message)
        .where(Message.conversation_id.in_(subquery))
    )

    result = db.execute(stmt)
    db.commit()
    db.close()

    return

