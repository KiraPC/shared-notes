"""
Configuration for Notes Service
"""

from pydantic_settings import BaseSettings
from pydantic import ConfigDict
from typing import List

class Settings(BaseSettings):
    """Application configuration"""
    
    model_config = ConfigDict(env_file=".env")
    
    # Database
    DATABASE_URL: str = "postgresql+psycopg://postgres:password@localhost:5432/sharednotes_notes"
    
    # JWT Settings (for token verification)
    JWT_SECRET_KEY: str = "your-super-secret-jwt-key-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    
    # Auth Service
    AUTH_SERVICE_URL: str = "http://auth-service:8001"
    
    # OpenSearch
    OPENSEARCH_HOST: str = "opensearch"
    OPENSEARCH_PORT: int = 9200
    
    # Application Settings
    DEBUG: bool = True
    APP_NAME: str = "Notes Service"
    VERSION: str = "1.0.0"
    LOG_LEVEL: str = "INFO"
    
    # CORS
    ALLOWED_HOSTS: List[str] = ["*"]

# Global settings instance
settings = Settings()
