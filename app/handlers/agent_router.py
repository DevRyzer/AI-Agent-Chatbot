import logging

from aiogram import Router, types, F
from aiogram.enums import ChatAction

from app.services.telegram_service import handle_incoming_message

agent_router = Router()
logger = logging.getLogger(__name__)

@agent_router.message(F.text)
async def get_response(message: types.Message):
    """Send a message."""
    reply = await handle_incoming_message(message)

    await message.bot.send_chat_action(chat_id=message.chat.id, action=ChatAction.TYPING)

    await message.answer(reply)
