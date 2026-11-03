from fastapi import APIRouter, Request, Response, BackgroundTasks, HTTPException
from aiogram.types import Update
from app.core.telegram_client import bot, dp
from app.services.telegram_service import handle_incoming_message
from app.services.data_service import parse_telegram_form

router = APIRouter()

@router.post("/webhook/telegram")
async def telegram_webhook(request: Request, background_tasks: BackgroundTasks) -> Response:
    """Enpoint que recibe un mensaje de telegram, lo manda a la base de datos
    y responde a telegram de inmediato (<15 s).
    """
    json_data = await request.json()

    update = Update.model_validate(json_data, context={"bot": bot})
    await dp.feed_update(bot, update)

    return Response(status_code=200)

