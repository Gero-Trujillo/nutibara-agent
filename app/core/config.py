import os
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    PROJECT_NAME: str = "IA SQL Agent API"
    API_V1_STR: str = "/api/v1"
    
    # Base de datos
    DB_USER: str
    DB_PASSWORD: str
    DB_HOST: str
    DB_PORT: str
    DB_NAME: str
    
    # IA (OpenRouter)
    OPENROUTER_API_KEY: str
    OPENROUTER_BASE_URL: str = "https://openrouter.ai/api/v1"
    AI_MODEL_NAME: str = "nvidia/nemotron-3-nano-30b-a3b:free" # OpenRouter usa prefijos como 'openai/', 'anthropic/', 'meta-llama/', etc.

    # WhatsApp Cloud API
    WHATSAPP_TOKEN: str = ""
    WHATSAPP_VERIFY_TOKEN: str = ""
    WHATSAPP_PHONE_NUMBER_ID: str = ""

    @property
    def DATABASE_URI(self) -> str:
        # Crea la cadena de conexión compatible con SQLAlchemy (psycopg2) a partir de las variables
        return f"postgresql+psycopg2://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

settings = Settings()
