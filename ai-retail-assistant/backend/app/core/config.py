"""
Centralized application configuration.

All environment-dependent values are loaded here and nowhere else.
Every other module imports `settings` from this file instead of
reading environment variables directly. This keeps configuration
a single source of truth and makes testing (via overrides) simple.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Application
    app_name: str = "AI Retail Assistant"
    app_env: str = "development"
    debug: bool = True

    # Database
    db_host: str
    db_port: int = 5432
    db_name: str
    db_user: str
    db_password: str

    # JWT
    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 60

    # LLM
    llm_api_key: str = ""
    llm_api_base_url: str = ""
    llm_model_name: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @property
    def database_url(self) -> str:
        """
        Builds the SQLAlchemy connection string from discrete fields.
        Kept as a computed property so individual DB fields remain
        independently testable and overridable.
        """
        return (
            f"postgresql+psycopg2://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
        )


@lru_cache
def get_settings() -> Settings:
    """
    Returns a cached Settings instance.
    lru_cache ensures the .env file is parsed only once per process,
    while still allowing dependency-injection style access via
    Depends(get_settings) in FastAPI routes if ever needed.
    """
    return Settings()


settings = get_settings()
