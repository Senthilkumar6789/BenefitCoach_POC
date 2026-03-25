"""
Central configuration loaded from environment variables / .env file.
All services import settings from here — never read os.environ directly.
"""
from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # LLM
    openai_api_key: str = ""
    llm_model: str = "gpt-4o-mini"
    embedding_model: str = "text-embedding-3-small"

    # Vector store (required) - Qdrant Cloud
    qdrant_url: str = ""  # e.g., https://xyz-example.eu-central.aws.cloud.qdrant.io:6333
    qdrant_api_key: str = ""  # Qdrant Cloud API key
    qdrant_collection: str = "benefit_plans"
    qdrant_force_reindex: bool = False  # Set to True to force re-indexing on startup

    # Session store
    session_backend: str = "memory"   # "memory" | "redis"
    redis_url: str = "redis://localhost:6379"

    # Data
    data_dir: str = "./data"  # Relative to project root


settings = Settings()
