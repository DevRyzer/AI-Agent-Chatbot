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
            zone=filters.get("zone"),
            operation_type=filters.get("operation_type"),
            max_price=filters.get("max_price"),
            min_rooms=filters.get("min_rooms"),
            results_count=results_count,
        )
    )
    db.commit()


def search_properties(
    db: Session,
    zone: str | None = None,
    max_price: float | None = None,
    min_rooms: int | None = None,
    operation_type: str | None = None,
    conversation_id: int | None = None,
) -> dict:
    """Busca inmuebles disponibles aplicando solo los filtros recibidos y devuelve total + primeros resultados."""
    query = db.query(Property).filter(Property.available.is_(True))
    print(f"{zone}, {max_price}, {min_rooms}, {operation_type}]")
    if zone:
        query = query.filter(Property.zone.ilike(f"%{zone}%"))
    if max_price is not None:
        query = query.filter(Property.price <= max_price)
    if min_rooms is not None:
        query = query.filter(Property.rooms >= min_rooms)
    if operation_type == "venta" or operation_type == "alquiler":
        query = query.filter(Property.operation_type == operation_type)

    print(f"SQL ESSSSSSSSSSSSSSSSSSSSSSSSQL ESSSSSSSSSSSSSSSSSSSSSSSSQL ESSSSSSSSSSSSSSSSSSSSSSSSQL ESSSSSSSSSSSSSSSSSSSSSSSSQL ESSSSSSSSSSSSSSSSSSSSSSSSQL ESSSSSSSSSSSSSSSSSSSSSSSSQL ESSSSSSSSSSSSSSSSSSSSSSSSQL ESSSSSSSSSSSSSSSSSSSSSSSSQL ESSSSSSSSSSSSSSSSSSSSSSSSQL ESSSSSSSSSSSSSSSSSSSSSSS {query}")
    total = query.count()
    rows = query.order_by(Property.price.asc()).limit(MAX_RESULTS).all()

    log_search(
        db,
        conversation_id,
        {
            "zone": zone,
            "max_price": max_price,
            "min_rooms": min_rooms,
            "operation_type": operation_type,
        },
        total,
    )

    return {"total_found": total, "showing": len(rows), "properties": properties_to_dicts(rows)}
