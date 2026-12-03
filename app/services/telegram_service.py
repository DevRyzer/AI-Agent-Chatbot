"""Flujo completo de un mensaje entrante: guardar -> recordar -> responder -> enviar."""
import asyncio
import logging

from sqlalchemy.orm import Session

from aiogram import types

from app.core.prompts import FALLBACK_REPLY, UNSUPPORTED_MEDIA_REPLY
from app.core.twilio_client import send_message

from app.config import settings

from app.db.session import SessionLocal
from app.schemas.incoming_message import TelegramIncomingMessage
from app.services import tel_conv_service as conv
from app.services.ai_service import generate_response


logger = logging.getLogger(__name__)


async def message_process(db: Session, data: types.Message) -> str | None:
    """Procesa un mensaje y devuelve la respuesta (o None si era un duplicado).

    Orden importante: el historial se lee ANTES de guardar el mensaje nuevo,
    para no enviárselo duplicado al LLM.
    """

    if conv.message_exists(db, data.message_id):
        logger.info("Mensaje duplicado ignorado: %s", data.message_id)
        return None

    contact = conv.get_or_create_contact(db, data.from_user.username, data.from_user.first_name, data.from_user.last_name, data.from_user.id)
    conversation = conv.get_or_create_conversation(db, contact)

    # Audios, imágenes, etc. (sin texto): respuesta fija, sin gastar tokens
    if not data.text:
        return UNSUPPORTED_MEDIA_REPLY

    history = conv.get_history(db=db, conversation_id=conversation.id, limit=settings.HISTORY_LIMIT)
    conv.save_message(db, conversation.id, "user", data.text, data.message_id)

    reply = await generate_response(db, conversation.id, data.text, history)

    conv.save_message(db, conversation.id, "assistant", reply)
    return reply


async def handle_incoming_message(data: types.Message) -> None:
    """Tarea en segundo plano: procesa el mensaje con su propia sesión de BD y envía la respuesta por Telegram."""
    db = SessionLocal()
    try:
        try:
            reply = await message_process(db, data)
        except Exception:
            logger.exception("Error procesando el mensaje %s", data.message_id)
            db.rollback()
            reply = FALLBACK_REPLY

    except Exception:
        logger.exception("No se pudo enviar la respuesta a %s", data.from_user.id
        )
    finally:
        db.close()

    return reply