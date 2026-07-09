import os
from pydantic_settings import BaseSettings

# Resolve path of the .env file relative to the config directory
config_dir = os.path.dirname(os.path.abspath(__file__))
backend_dir = os.path.dirname(config_dir)
env_path = os.path.join(backend_dir, ".env")

class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/crm_db"
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "gemma2-9b-it"
    PORT: int = 8000
    HOST: str = "127.0.0.1"

    class Config:
        env_file = env_path
        extra = "ignore"

settings = Settings()
