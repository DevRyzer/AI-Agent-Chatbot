from email import message

import logging

from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.enums import ChatAction

from app.services.telegram_service import message_process, handle_incoming_message
from app.services import tel_conv_service as conv
from app.services.ai_service import generate_response

agent_router = Router()
logger = logging.getLogger(__name__)

@agent_router.message(F.text)
async def get_response(message: types.Message):
    """Send a message."""
    reply = await handle_incoming_message(message)

    await message.bot.send_chat_action(chat_id=message.chat.id, action=ChatAction.TYPING)

    await message.answer(reply)
