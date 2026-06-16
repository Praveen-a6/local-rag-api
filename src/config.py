# src/config.py
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # Points exactly to our working database on port 5499
    DATABASE_URL: str = "postgresql://postgres:fresh_password_123@localhost:5499/postgres"
    
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()