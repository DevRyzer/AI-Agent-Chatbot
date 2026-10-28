from sqlalchemy import Boolean, Column, Float, Integer, String

from app.db.session import Base


class Property(Base):
    """Inmueble del catálogo de la inmobiliaria."""

    __tablename__ = "properties"

    id = Column(Integer, primary_key=True)
    direction = Column(String, nullable=False)
    zone = Column(String, nullable=False, index=True)
    operation_type = Column(String, nullable=False, default="venta")  # venta | alquiler
    price = Column(Float, nullable=False)  # euros (en alquiler: euros/mes)
    square_meters = Column(Integer)
    rooms = Column(Integer)
    available = Column(Boolean, nullable=False, default=True)
    description = Column(String)
