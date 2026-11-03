"""Definición (esquema JSON) de las herramientas que el LLM puede invocar."""

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_properties",
            "description": (
                "Busca inmuebles disponibles según los criterios del cliente. "
                "Úsala cuando tengas información suficiente para buscar. "
                "Incluye los filtros conocidos y omite los que no se hayan especificado."
                "Los parámetros opcionales pueden ser null"
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "zone": {
                        "type": ["string", "null"],
                        "description": "Barrio o zona solicitada. Null si no hay zona especificada",
                    },
                    "max_price": {
                        "type": ["number", "null"],
                        "description": (
                            "Precio máximo en euros. Null si no se ha especificado"
                        ),
                    },
                    "min_rooms": {
                        "type": ["integer", "null"],
                        "description": "Número mínimo de habitaciones. Null si no se ha especificado.",
                    },
                    "operation_type": {
                        "type": ["string", "null"],
                        "description": "Venta o alquiler. Null si no se ha especificado.",
                    },
                },
            },
        },
    }
]
