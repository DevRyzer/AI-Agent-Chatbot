"""Cliente asíncrono del proveedor de LLM (Groq). Cambiar de proveedor solo afecta a este archivo."""
from groq import AsyncGroq

from app.config import settings

client = AsyncGroq(api_key=settings.GROQ_API_KEY)
