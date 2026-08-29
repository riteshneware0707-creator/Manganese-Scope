import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DB_PATH: str = "sqlite:///./manganese_scope.db"
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]
    MODEL_DIR: str = "./models"
    
    class Config:
        env_file = ".env"

settings = Settings()
os.makedirs(settings.MODEL_DIR, exist_ok=True)
