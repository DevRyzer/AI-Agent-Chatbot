"""Webhooks de Twilio para WhatsApp."""
import logging

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, Response

from app.api.deps import verify_twilio_signature
from app.core.twilio_client import empty_response
from app.services.data_service import parse_twilio_form
from app.services.whatsapp_service import handle_incoming_message

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/webhook/whatsapp", dependencies=[Depends(verify_twilio_signature)])
async def whatsapp_webhook(request: Request, background_tasks: BackgroundTasks) -> Response:
    """Recibe un mensaje de WhatsApp, lo encola para procesarlo y responde a Twilio de inmediato (<15 s)."""
    form = dict(await request.form())

    try:
        incoming = parse_twilio_form(form)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    

    background_tasks.add_task(handle_incoming_message, incoming)
    return Response(content=empty_response(), media_type="application/xml")


@router.post("/webhook/whatsapp/status", dependencies=[Depends(verify_twilio_signature)])
async def whatsapp_status(request: Request) -> Response:
    """Recibe los cambios de estado de los mensajes enviados (queued, sent, delivered, read, failed)."""
    form = await request.form()
    logger.info(
        "Estado %s | SID %s | error %s",
        form.get("MessageStatus"),
        form.get("MessageSid"),
        form.get("ErrorCode"),
    )
    return Response(status_code=204)
