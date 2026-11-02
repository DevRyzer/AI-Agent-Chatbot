from email import message


from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext


agent_router = Router()

@agent_router.message(F.text)
async def message_process(message: types.Message):
    """Send a message."""
    
    
    return message.answer