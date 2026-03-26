from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_session
from app.models.domain import GeneralInfo
from app.schemas.domain import GeneralInfoResponse

router = APIRouter()

@router.get("/", response_model=List[GeneralInfoResponse])
def get_general_info(db: Session = Depends(get_session)):
    """
    Obtiene toda la información general registrada del negocio.
    Usualmente debería ser solo un registro, pero retorna lista.
    """
    results = db.query(GeneralInfo).all()
    return results
