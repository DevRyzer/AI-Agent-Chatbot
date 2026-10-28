"""Puente entre las herramientas que pide el LLM y las funciones Python reales.

Para añadir una herramienta nueva (p. ej. agendar visita):
1) descríbela en app/core/tools.py, 2) escribe su handler aquí y 3) regístralo en TOOL_HANDLERS.
"""
import json
import logging
from typing import Any, Callable

from sqlalchemy.orm import Session

from app.services.data_service import sanitize_tool_args
from app.services.properties_service import search_properties

logger = logging.getLogger(__name__)

# Conversión de tipos de cada argumento de search_properties
SEARCH_ARG_CASTS: dict[str, Callable] = {
    "zone": str,
    "max_price": float,
    "habitaciones_min": lambda v: int(float(v)),
    "tipo_operacion": lambda v: str(v).strip().lower(),
}


def _search_properties_handler(db: Session, conversation_id: int, raw_args: Any) -> dict:
    """Limpia los argumentos del LLM y ejecuta la búsqueda de inmuebles."""
    args = sanitize_tool_args(raw_args, SEARCH_ARG_CASTS)
    return search_properties(db, conversation_id=conversation_id, **args)


# Registro nombre de tool -> función que la ejecuta
TOOL_HANDLERS: dict[str, Callable[[Session, int, Any], dict]] = {
    "search_properties": _search_properties_handler,
}


def execute_tool(db: Session, conversation_id: int, name: str, arguments_json: str) -> str:
    """Ejecuta una tool y devuelve su resultado como JSON (texto) para devolvérselo al LLM. Nunca lanza excepciones."""
    handler = TOOL_HANDLERS.get(name)
    if handler is None:
        return json.dumps({"error": f"Herramienta desconocida: {name}"})

    try:
        raw_args = json.loads(arguments_json or "{}")
    except json.JSONDecodeError:
        return json.dumps({"error": "Argumentos con JSON inválido"})

    try:
        result = handler(db, conversation_id, raw_args)
    except Exception:
        logger.exception("Error ejecutando la tool %s", name)
        db.rollback()
        return json.dumps({"error": "Error interno al ejecutar la herramienta"})

    return json.dumps(result, ensure_ascii=False)
