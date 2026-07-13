from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Single source of truth for runtime configuration. Values are read from
    environment variables / a `.env` file (see `.env.example`). Nothing here
    should be hardcoded elsewhere in the app — inject `Settings` via
    `get_settings()` instead.
    """

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # --- Database ---
    database_url: str = (
        "postgresql+asyncpg://twinops:twinops_dev_password@localhost:5432/twinops"
    )

    # --- Auth ---
    jwt_secret_key: str = "change_me_in_production"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 1440

    # --- AI / Groq (unused until Milestone 3, kept here so config is centralized) ---
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"

    # --- Vector DB (unused until Milestone 3) ---
    chroma_host: str = "localhost"
    chroma_port: int = 8001
    chroma_collection: str = "twinops_knowledge"

    # --- App ---
    environment: str = "development"
    cors_origins: str = "http://localhost:5173"

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
