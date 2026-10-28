"""Búsqueda de inmuebles en el catálogo y registro de las búsquedas."""
from sqlalchemy.orm import Session

from app.models.property import Property
from app.models.property_search import PropertySearch
from app.services.data_service import properties_to_dicts

# Máximo de inmuebles que se devuelven al LLM (ahorra tokens y evita mensajes enormes)
MAX_RESULTS = 5


def log_search(
    db: Session,
    conversation_id: int | None,
    filters: dict,
    results_count: int,
) -> None:
    """Guarda en property_searches qué se buscó y cuántos resultados hubo (analítica del lead)."""
    db.add(
        PropertySearch(
            conversation_id=conversation_id,
            zona=filters.get("zone"),
            tipo_operacion=filters.get("tipo_operacion"),
            max_price=filters.get("max_price"),
            habitaciones_min=filters.get("habitaciones_min"),
            results_count=results_count,
        )
    )
    db.commit()


def search_properties(
    db: Session,
    zone: str | None = None,
    max_price: float | None = None,
    habitaciones_min: int | None = None,
    tipo_operacion: str | None = None,
    conversation_id: int | None = None,
) -> dict:
    """Busca inmuebles disponibles aplicando solo los filtros recibidos y devuelve total + primeros resultados."""
    query = db.query(Property).filter(Property.disponible.is_(True))

    if zone:
        query = query.filter(Property.zona.ilike(f"%{zone}%"))
    if max_price is not None:
        query = query.filter(Property.precio <= max_price)
    if habitaciones_min is not None:
        query = query.filter(Property.habitaciones >= habitaciones_min)
    if tipo_operacion in ("venta", "alquiler"):
        query = query.filter(Property.tipo_operacion == tipo_operacion)

    total = query.count()
    rows = query.order_by(Property.precio.asc()).limit(MAX_RESULTS).all()

    log_search(
        db,
        conversation_id,
        {
            "zone": zone,
            "max_price": max_price,
            "habitaciones_min": habitaciones_min,
            "tipo_operacion": tipo_operacion,
        },
        total,
    )

    return {"total_found": total, "showing": len(rows), "properties": properties_to_dicts(rows)}
