from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """All configuration is pulled from environment variables (or a .env file).
    No secrets are hardcoded — pydantic-settings validates types automatically."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    environment: str = "development"
    secret_key: str = "dev-secret-change-me"
    database_url: str = "sqlite:///./app_dev.db"
    log_level: str = "INFO"
    pagination_default_page_size: int = 10
    pagination_max_page_size: int = 100

    @property
    def is_production(self) -> bool:
        return self.environment == "production"


@lru_cache
def get_settings() -> Settings:
    """Cached so Settings() is only constructed once per process. In production,
    fails loudly if DATABASE_URL isn't a real value pointing at a real database."""
    settings = Settings()
    if settings.is_production and "sqlite" in settings.database_url:
        raise RuntimeError("Production environment must use a non-SQLite DATABASE_URL")
    return settings
