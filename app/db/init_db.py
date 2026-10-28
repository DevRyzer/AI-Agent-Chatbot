"""Creación de tablas. Para producción lo ideal es migrar a Alembic."""
from app.db.session import Base, engine
import app.models  # noqa: F401  (importarlos registra las tablas en Base.metadata)


def init_db() -> None:
    """Crea todas las tablas que aún no existan."""
    Base.metadata.create_all(bind=engine)
