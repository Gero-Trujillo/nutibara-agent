from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
from app.services.ai_agent import query_database_via_ia
from app.core.config import settings
from app.api.router import api_router

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="API que conecta un modelo de Inteligencia Artificial (LLM) a PostgreSQL para consultas en lenguaje natural.",
    version="1.0.0"
)

# Conectamos nuestras rutas de CRUD (Endpoints regulares) a la aplicación principal
app.include_router(api_router, prefix=settings.API_V1_STR)

class QueryRequest(BaseModel):
    prompt: str

class QueryResponse(BaseModel):
    pregunta: str
    respuesta: str

@app.post(f"{settings.API_V1_STR}/ask", response_model=QueryResponse)
def ask_database(request: QueryRequest):
    """
    Recibe un prompt en lenguaje natural, lo envia al Agente de IA para que formule y ejecute la consulta SQL, y responde con datos de PostgreSQL.
    """
    try:
        respuesta = query_database_via_ia(request.prompt)
        return QueryResponse(pregunta=request.prompt, respuesta=respuesta)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error consultando el Agente: {str(e)}")

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

