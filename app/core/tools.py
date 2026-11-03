"""Definición (esquema JSON) de las herramientas que el LLM puede invocar."""

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_properties",
            "description": (
                "Busca inmuebles disponibles en el catálogo según los criterios del cliente. "
                "Úsala siempre que el cliente quiera buscar, recomendar o filtrar propiedades. "
                "Incluye solo los parámetros que el cliente haya indicado; omite el resto."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "zone": {
                        "type": "string",
                        "description": "Barrio o zona solicitada por el cliente (ej. 'Teatinos').",
                    },
                    "max_price": {
                        "type": "number",
                        "description": (
                            "Precio máximo en euros. En alquiler es euros al mes; en venta, el total."
                        ),
                    },
                    "habitaciones_min": {
                        "type": ["integer", "null"],
                        "description": "Número mínimo de habitaciones. puede ser null si el cliente no lo especifica.",
                    },
                    "tipo_operacion": {
                        "type": "string",
                        "enum": ["venta", "alquiler"],
                        "description": "Si el cliente quiere comprar (venta) o alquilar (alquiler).",
                    },
                },
            },
        },
    }
]
