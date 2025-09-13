"""
Application configuration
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
                print(f"Caricato {env_var} da secret file: {secret_file_path}")
                return secret_value

    env_value = os.getenv(env_var)
    if env_value:
        return env_value

    if default is not None:
        return default
    
    raise ValueError(f"{env_var} not found")

class Settings(BaseSettings):
    """Application settings con supporto per secret files"""
    
    model_config = ConfigDict(
        env_file=".env",
        case_sensitive=True
    )
    
    # App Settings
    APP_NAME: str = "SharedNotes Auth Service"
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"
    
    def __init__(self, **kwargs):
        # Carica i secrets prima di inizializzare Pydantic
        secrets_config = {}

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
            postgres_db = os.getenv("POSTGRES_DB", "sharednotes_auth")
            
            database_url = f"postgresql+psycopg://{postgres_user}:{postgres_password}@{postgres_host}:{postgres_port}/{postgres_db}"
            print(f"🔗 DATABASE_URL costruito dai componenti")
        
        secrets_config["DATABASE_URL"] = database_url
        
        # JWT Secret Key
        secrets_config["SECRET_KEY"] = load_secret_or_env(
            "SECRET_KEY", 
            "SECRET_KEY_FILE",
            "your-secret-key-here-change-in-production"
        )
        
        # BCRYPT Rounds
        bcrypt_rounds = load_secret_or_env("BCRYPT_ROUNDS", "BCRYPT_ROUNDS_FILE", "12")
        try:
            secrets_config["BCRYPT_ROUNDS"] = int(bcrypt_rounds)
        except ValueError:
            print(f"⚠️  BCRYPT_ROUNDS non valido: {bcrypt_rounds}, uso default 12")
            secrets_config["BCRYPT_ROUNDS"] = 12

        kwargs.update(secrets_config)
        super().__init__(**kwargs)
    
    # Database
    DATABASE_URL: str
    
    # JWT Settings  
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # CORS
    ALLOWED_HOSTS: List[str] = ["*"]
    
    # Security
    BCRYPT_ROUNDS: int

# Global settings instance
settings = Settings()
