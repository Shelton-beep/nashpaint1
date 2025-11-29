import os
from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Nash Paints AI Assistant Backend"
    backend_cors_origins: list[str] = Field(
        default_factory=lambda: [
            # Common Next.js dev ports
            "http://localhost:3000",
            "http://localhost:3001",
            "http://localhost:3002",
            "http://localhost:3003",
        ]
    )

    database_url: str = Field(
        default="postgresql+psycopg2://postgres:postgres@localhost:5432/nashpaints"
    )

    chroma_persist_dir: str = Field(default="backend/chroma_data")

    openai_api_key: str | None = Field(default=None)
    openai_model: str = Field(default="gpt-4o-mini")
    hf_api_token: str | None = Field(default=None)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
