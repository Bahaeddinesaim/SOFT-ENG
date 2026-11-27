from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Lire la configuration SOENFO depuis l'environnement ou le fichier .env."""

    model_config = SettingsConfigDict(
        env_file=".env", env_prefix="SOENFO_", extra="ignore", hide_input_in_errors=True
    )

    api_key: SecretStr = Field(min_length=1)
    model_path: str = "models/classifier.joblib"
    rate_limit: int = Field(default=5, gt=0)
    window_seconds: int = Field(default=60, gt=0)


@lru_cache
def get_settings() -> Settings:
    """Réutiliser la configuration validée pendant la vie du processus."""
    return Settings()
