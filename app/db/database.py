from langchain_community.utilities import SQLDatabase
from sqlalchemy import create_engine
from app.core.config import settings

def get_db_connection() -> SQLDatabase:
    """
    Crea la conexión a la base de datos PostgreSQL utilizando SQLAlchemy y LangChain.
    """
    engine = create_engine(settings.DATABASE_URI)
    
    # SQLDatabase de LangChain facilita el esquema y las consultas al agente de IA
    db = SQLDatabase(engine)
    return db
