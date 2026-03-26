from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

# Engine regular para realizar consultas CRUD mediante SQLAlchemy
engine = create_engine(settings.DATABASE_URI)

# Fabrica de sesiones
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_session():
    """
    Dependencia de FastAPI para inyectar la sesión de DB a los endpoints.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
