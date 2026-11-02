"""Flujo completo de un mensaje entrante: guardar -> recordar -> responder -> enviar."""
import asyncio
import logging

from sqlalchemy.orm import Session

from app.core.prompts import FALLBACK_REPLY, UNSUPPORTED_MEDIA_REPLY
from app.core.twilio_client import send_message
from app.db.session import SessionLocal
from app.schemas.incoming_message import TelegramIncomingMessage
from app.services import tel_conv_service as conv
from app.services.ai_service import generate_response

logger = logging.getLogger(__name__)


async def message_process(db: Session, incoming: TelegramIncomingMessage) -> str | None:
    """Procesa un mensaje y devuelve la respuesta (o None si era un duplicado).

    Orden importante: el historial se lee ANTES de guardar el mensaje nuevo,
    para no enviárselo duplicado al LLM.
    """
    if conv.message_exists(db, incoming.message_sid):
        logger.info("Mensaje duplicado ignorado: %s", incoming.message_sid)
        return None

    contact = conv.get_or_create_contact(db, incoming.username, incoming.first_name, incoming.last_name, incoming.telegram_id)
    conversation = conv.get_or_create_conversation(db, contact)

    # Audios, imágenes, etc. (sin texto): respuesta fija, sin gastar tokens
    if not incoming.text:
        return UNSUPPORTED_MEDIA_REPLY

    history = conv.get_history(db, conversation.id)
    conv.save_message(db, conversation.id, "user", incoming.text, twilio_sid=incoming.message_sid)

    reply = await generate_response(db, conversation.id, incoming.text, history)

    conv.save_message(db, conversation.id, "assistant", reply)
    return reply


async def handle_incoming_message(incoming: TelegramIncomingMessage) -> None:
    """Tarea en segundo plano: procesa el mensaje con su propia sesión de BD y envía la respuesta por Telegram."""
    db = SessionLocal()
    try:
        try:
            reply = await message_process(db, incoming)
        except Exception:
            logger.exception("Error procesando el mensaje %s", incoming.message_sid)
            db.rollback()
            reply = FALLBACK_REPLY

        if reply:
            # El cliente de Twilio es síncrono: lo ejecutamos en un hilo para no bloquear el event loop
            await asyncio.to_thread(send_message, incoming.phone_number, reply)
    except Exception:
        logger.exception("No se pudo enviar la respuesta a %s", incoming.phone_number)
    finally:
        db.close()
