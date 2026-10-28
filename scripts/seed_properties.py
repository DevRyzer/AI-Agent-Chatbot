"""Carga un catálogo de ejemplo (Málaga) para la demo.  Uso: python -m scripts.seed_properties"""
from app.db.init_db import init_db
from app.db.session import SessionLocal, engine, Base
from app.models.property import Property

# (direccion, zona, operacion, precio, m2, habitaciones, descripcion)
SAMPLE = [
    ("Calle Larios 12, 3ºA", "Centro", "alquiler", 1450, 70, 2, "Piso reformado con balcón en pleno centro histórico."),
    ("Calle Granada 8, 1ºB", "Centro", "venta", 385000, 85, 3, "Luminoso, techos altos y ascensor. A 2 min de la Catedral."),
    ("Av. de Europa 5, 4ºC", "Teatinos", "alquiler", 950, 80, 3, "Cerca de la Universidad, con garaje y piscina comunitaria."),
    ("Calle Severo Ochoa 21, 2ºD", "Teatinos", "venta", 225000, 90, 3, "Ideal familias: zonas verdes, colegios y metro cercanos."),
    ("Calle Playa Pedregalejo 3", "Pedregalejo", "venta", 450000, 95, 2, "A 100 m de la playa, reformado, con terraza."),
    ("Paseo Marítimo El Pedregal 30", "Pedregalejo", "alquiler", 1800, 85, 2, "Primera línea de playa, amueblado."),
    ("Calle Cervantes 14, 1ºA", "El Palo", "venta", 310000, 75, 2, "Ambiente de barrio marinero, cerca de chiringuitos."),
    ("Calle Almería 2, 5ºB", "El Palo", "alquiler", 1100, 65, 2, "Vistas al mar, aire acondicionado y ascensor."),
    ("Av. Juan XXIII 18, 6ºA", "Cruz de Humilladero", "venta", 165000, 78, 3, "Buena inversión, bien comunicado con el centro."),
    ("Calle Camino de Antequera 44", "Cruz de Humilladero", "alquiler", 780, 70, 2, "Piso exterior y tranquilo, junto a la estación."),
    ("Calle Alameda Principal 9", "Soho", "alquiler", 1250, 60, 1, "Loft moderno en el barrio de las artes."),
    ("Urbanización Los Pinos 7", "Churriana", "venta", 520000, 180, 4, "Adosado con jardín privado y piscina."),
    ("Calle Cuarteles 22, 2ºA", "Huelin", "venta", 195000, 70, 2, "Reformado, cerca del Paseo Marítimo de Poniente."),
    ("Calle Victoria 40, Ático", "Limonar", "venta", 640000, 130, 4, "Ático con terraza de 50 m² y vistas a la ciudad."),
]


def seed() -> None:
    """Inserta los inmuebles de ejemplo solo si la tabla está vacía (se puede ejecutar varias veces)."""
    #init_db()
    db = SessionLocal()
    try:
        if db.query(Property).count() > 0:
            print("El catálogo ya tiene datos; no se inserta nada.")
            return
        for direction, zone, operation_type, price, square_meters, rooms, description in SAMPLE:
            db.add(
                Property(
                    direction=direction, zone=zone, operation_type=operation_type, price=price,
                    square_meters=square_meters, rooms=rooms, description=description, available=True,
                )
            )
        db.commit()
        print(f"{len(SAMPLE)} inmuebles insertados.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
