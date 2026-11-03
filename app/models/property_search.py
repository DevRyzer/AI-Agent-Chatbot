from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String

from app.db.session import Base, utcnow


class PropertySearch(Base):
    """Registro de cada búsqueda que hace el bot: sirve para analítica y para detectar intereses."""

    __tablename__ = "property_search"

    id = Column(Integer, primary_key=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"), nullable=True, index=True)
    zone = Column(String)
    operation_type = Column(String)
    max_price = Column(Float)
    min_rooms = Column(Integer)
    results_count = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
