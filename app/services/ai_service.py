"""Orquestación del LLM: prompt + historial + bucle de tool-calling."""
import logging

from sqlalchemy.orm import Session

from app.config import settings
from app.core.llm_client import client
from app.core.prompts import FALLBACK_REPLY, MAX_TOOL_ITERATIONS, build_system_prompt
from app.core.tools import TOOLS
from app.services.tool_executor import execute_tool

logger = logging.getLogger(__name__)


def _assistant_tool_message(msg) -> dict:
    """Convierte el mensaje del LLM (con tool_calls) en un dict serializable para añadirlo al contexto."""
    return {
        "role": "assistant",
        "content": msg.content or "",
        "tool_calls": [
            {
                "id": tc.id,
                "type": "function",
                "function": {"name": tc.function.name, "arguments": tc.function.arguments},
            }
            for tc in msg.tool_calls
        ],
    }


async def generate_response(
    db: Session,
    conversation_id: int,
    message: str,
    history: list[dict],
) -> str:
    """Genera la respuesta del bot usando el historial y, si hace falta, llamando a herramientas.

    Bucle: el LLM responde -> si pide tools las ejecutamos -> le devolvemos el resultado -> repite
    hasta que responda con texto o se agoten MAX_TOOL_ITERATIONS.
    """
    messages = [
        {"role": "system", "content": build_system_prompt()},
        *history,
        {"role": "user", "content": message},
    ]

    for _ in range(MAX_TOOL_ITERATIONS):
        response = await client.chat.completions.create(
            model=settings.AI_MODEL,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
            temperature=0.3,
        )
        msg = response.choices[0].message

        # Sin tool_calls = respuesta final para el cliente
        if not msg.tool_calls:
            return (msg.content or "").strip() or FALLBACK_REPLY

        messages.append(_assistant_tool_message(msg))

        for tool_call in msg.tool_calls:
            result = execute_tool(
                db, conversation_id, tool_call.function.name, tool_call.function.arguments
            )
            messages.append(
                {"role": "tool", "tool_call_id": tool_call.id, "content": result}
            )

    logger.warning("Se superó MAX_TOOL_ITERATIONS en la conversación %s", conversation_id)
    return FALLBACK_REPLY
