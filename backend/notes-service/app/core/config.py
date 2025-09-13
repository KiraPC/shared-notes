"""
Configuration for Notes Service
"""

import os
from pathlib import Path
from pydantic_settings import BaseSettings
from pydantic import ConfigDict
from typing import List, Optional

def read_secret_file(file_path: str) -> Optional[str]:
    try:
        path = Path(file_path)
        if path.exists() and path.is_file():
            content = path.read_text().strip()
            return content if content else None
    except Exception as e:
        print(f"Error reading secret file {file_path}: {e}")
    return None

def load_secret_or_env(env_var: str, secret_file_var: str = None, default: str = None) -> str:
    if secret_file_var:
        secret_file_path = os.getenv(secret_file_var)
        if secret_file_path:
            secret_value = read_secret_file(secret_file_path)
            if secret_value:
                print(f"Loaded {env_var} from secret file: {secret_file_path}")
                return secret_value

    env_value = os.getenv(env_var)
    if env_value:
        return env_value
    
    if default is not None:
        return default
    
    raise ValueError(f"{env_var} not found")

class Settings(BaseSettings):
    """Application configuration"""
    
    model_config = ConfigDict(env_file=".env")
    
    def __init__(self, **kwargs):
        # Load secrets before initializing Pydantic
        secrets_config = {}
        
        # Database URL - can be constructed from components or read from secret
        database_url = load_secret_or_env(
            "DATABASE_URL", 
            "DATABASE_URL_FILE",
            ""
        )
        
        if not database_url:
            postgres_user = load_secret_or_env("POSTGRES_USER", "POSTGRES_USER_FILE", "postgres")
            postgres_password = load_secret_or_env("POSTGRES_PASSWORD", "POSTGRES_PASSWORD_FILE", "password")
            postgres_host = os.getenv("POSTGRES_HOST", "localhost")
            postgres_port = os.getenv("POSTGRES_PORT", "5432")
            postgres_db = os.getenv("POSTGRES_DB", "sharednotes_notes")
            
            database_url = f"postgresql+psycopg://{postgres_user}:{postgres_password}@{postgres_host}:{postgres_port}/{postgres_db}"
            print(f"🔗 DATABASE_URL costruito dai componenti")
        
        secrets_config["DATABASE_URL"] = database_url
        
        # JWT Secret Key
        secrets_config["JWT_SECRET_KEY"] = load_secret_or_env(
            "JWT_SECRET_KEY", 
            "JWT_SECRET_KEY_FILE",
            "your-super-secret-jwt-key-change-in-production"
        )

        kwargs.update(secrets_config)
        super().__init__(**kwargs)
    
    # Database
    DATABASE_URL: str
    
    # JWT Settings (for token verification)
    JWT_SECRET_KEY: str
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
