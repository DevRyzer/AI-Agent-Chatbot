import logging

from aiogram import Router, types
from aiogram.filters import Command, CommandStart

from app.db.queries import clear_history

commands_router = Router()
logger = logging.getLogger(__name__)

@commands_router.message(Command("remove"))
async def remove_conversation(message: types.Message):
    """Borra el historial de la conversación con el usuario."""

    telegram_id = message.from_user.id
    try:
        await clear_history(telegram_id=telegram_id)
    except Exception as e:
        logger.exception("Error borrando el historial de la conversación para telegram_id=%s", telegram_id)
        return await message.answer("Ha ocurrido un error al borrar el historial. Por favor, inténtalo de nuevo más tarde.")

    return await message.answer("Se ha borrado el historial de la conversación. Puedes empezar de nuevo.")
