from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

agent_router = Router()

@agent_router.message(F.text)
async def handle_message(message: types.message, state:FSMContext):
    return