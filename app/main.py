"""Punto de entrada de la aplicación FastAPI."""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import debug, whatsapp, telegram
from app.config import settings
from app.db.init_db import init_db

#logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Al arrancar, crea las tablas si no existen."""
    init_db()
    yield


app = FastAPI(title=f"Bot WhatsApp - {settings.AGENCY_NAME}", lifespan=lifespan)

app.include_router(whatsapp.router)
app.include_router(telegram.router)
if settings.DEBUG_ENDPOINTS:
    app.include_router(debug.router)


@app.get("/health")
def health() -> dict:
    """Comprobación de estado para despliegues y monitorización."""
    return {"status": "ok"}
