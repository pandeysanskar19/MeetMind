
from pydantic import SecretStr
from pathlib import Path
from typing import Literal


from pydantic_settings import BaseSettings, SettingsConfigDict


# Locate the backend directory independently of the terminal's working directory.
BACKEND_DIR = Path(__file__).resolve().parents[3]

class Settings(BaseSettings):
    """
    Central application configuration.

    Values can come from environment variables or a local .env file.
    """

    APP_NAME: str = "MeetMind API"
    APP_VERSION: str = "0.1.0"

    ENVIRONMENT: Literal["development", "testing", "production"] = "development"

    DEBUG: bool = True

    LOG_LEVEL: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"

    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_NAME: str = "meetmind"
    DB_USER: str = "postgres"
    DB_PASSWORD: SecretStr = SecretStr("")

    JWT_SECRET_KEY: SecretStr  | None = None
    JWT_ALGORITHM: Literal["HS256"] = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15

settings = Settings()