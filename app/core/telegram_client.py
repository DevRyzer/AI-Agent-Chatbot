from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from app.handlers.agent_router import agent_router
from app.handlers.commands_router import commands_router
from app.config import settings


bot = Bot(token=settings.TELEGRAM_BOT_TOKEN)

dp = Dispatcher(storage=MemoryStorage())
dp.include_router(commands_router)
dp.include_router(agent_router)
