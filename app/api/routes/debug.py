"""Endpoint de pruebas: permite chatear con el bot sin WhatsApp (Swagger en /docs)."""
from uuid import uuid4

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.incoming_message import TwilioIncomingMessage
from app.services.whatsapp_service import message_process

router = APIRouter(prefix="/debug", tags=["debug"])


class DebugChatRequest(BaseModel):
    """Cuerpo de la petición de prueba."""

    message: str
    phone_number: str = "+34600000000"


@router.post("/chat")
async def debug_chat(payload: DebugChatRequest, db: Session = Depends(get_db)) -> dict:
    """Simula un mensaje entrante (misma lógica que WhatsApp, pero devuelve la respuesta en JSON)."""
    incoming = TwilioIncomingMessage(
        message_sid=f"debug-{uuid4().hex}",
        phone_number=payload.phone_number,
        text=payload.message,
    )
    reply = await message_process(db, incoming)
    return {"reply": reply}
