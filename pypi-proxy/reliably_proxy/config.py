from functools import lru_cache

from pydantic import BaseSettings, HttpUrl, PostgresDsn

__all__ = ["get_settings", "Settings"]


class Settings(BaseSettings):
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

    # Database settings
    DATABASE_URL: PostgresDsn
    DATABASE_WITH_SSL: bool = False
    DATABASE_SSL_CLIENT_CERT_FILE: str | None
    DATABASE_SSL_CLIENT_KEY_FILE: str | None
    DATABASE_SSL_SERVER_CA_FILE: str | None
    DATABASE_HOSTADDR: str | None

    PUBLIC_BASE_URL: HttpUrl = HttpUrl("http://localhost:8091", scheme="http")

    GCP_LOCATION: str = "europe-west1"
    GCP_PROJECT_ID: str | None
    GCP_ACCESS_TOKEN: str | None
    REGISTRY_URL: str


@lru_cache()
def get_settings(env_file_path: str = ".env") -> Settings:  # pragma: no cover
    """
    Read settings from the default `.env` file or from the process
    environment variables.
    """
    return Settings(_env_file=env_file_path)  # type: ignore
