
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "IT Operations Incident Investigation Agent"
    app_env: str = "development"
    app_host: str = "127.0.0.1"
    app_port: int = 8001

    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.2:latest"

    database_url: str

    log_level: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
