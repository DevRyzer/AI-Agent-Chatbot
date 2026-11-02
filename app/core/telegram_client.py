from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from app.handlers.agent import agent_router
from app.config import settings


bot = Bot(token=settings.TELEGRAM_BOT_TOKEN)

dp = Dispatcher(storage=MemoryStorage())
dp.include_router(agent_router)