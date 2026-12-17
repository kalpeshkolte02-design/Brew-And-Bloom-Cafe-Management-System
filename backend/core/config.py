"""Application settings loaded from environment variables (.env)."""
import os
from urllib.parse import quote_plus
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # MySQL Settings
    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_USER: str = "root"
    DB_PASSWORD: str = "YOUR_PASSWORD"
    DB_NAME: str = "brew_and_bloom"

    # Optional direct override (used primarily for automated tests)
    DATABASE_URL: str | None = None

    # Security / JWT
    SECRET_KEY: str = "dev-secret-key-please-override-in-env-file"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 720

    # Server
    BACKEND_HOST: str = "127.0.0.1"
    BACKEND_PORT: int = 8000
    API_BASE_URL: str = "http://127.0.0.1:8000"
    WS_BASE_URL: str = "ws://127.0.0.1:8000"

    # Cafe Business Rules
    TAX_RATE: float = 0.05
    MAX_TABLES: int = 12
    APP_ENV: str = "development"
    LOG_LEVEL: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def is_db_configured(self) -> bool:
        if self.DATABASE_URL:
            return True
        return bool(self.DB_PASSWORD and self.DB_PASSWORD != "YOUR_PASSWORD")

    @property
    def database_url(self) -> str:
        if self.DATABASE_URL:
            return self.DATABASE_URL
        encoded_user = quote_plus(self.DB_USER)
        encoded_pass = quote_plus(self.DB_PASSWORD)
        return (
            f"mysql+pymysql://{encoded_user}:{encoded_pass}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}?charset=utf8mb4"
        )

    @property
    def server_base_url(self) -> str:
        """MySQL server URL without database name (used by init_db to create schema)."""
        encoded_user = quote_plus(self.DB_USER)
        encoded_pass = quote_plus(self.DB_PASSWORD)
        return (
            f"mysql+pymysql://{encoded_user}:{encoded_pass}"
            f"@{self.DB_HOST}:{self.DB_PORT}/?charset=utf8mb4"
        )


settings = Settings()
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
