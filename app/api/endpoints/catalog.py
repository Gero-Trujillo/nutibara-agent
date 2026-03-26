from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_session
from app.models.domain import Catalog
from app.schemas.domain import CatalogResponse

router = APIRouter()

@router.get("/", response_model=List[CatalogResponse])
def get_catalog(db: Session = Depends(get_session)):
    """
    Obtiene la lista completa de servicios del catálogo del negocio.
    """
    results = db.query(Catalog).all()
    return results
