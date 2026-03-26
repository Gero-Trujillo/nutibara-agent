from fastapi import APIRouter
from app.api.endpoints import general_info, catalog, whatsapp

api_router = APIRouter()

api_router.include_router(general_info.router, prefix="/general-info", tags=["General Info"])
api_router.include_router(catalog.router, prefix="/catalog", tags=["Catalog"])
api_router.include_router(whatsapp.router, prefix="/whatsapp", tags=["WhatsApp Bot"])
