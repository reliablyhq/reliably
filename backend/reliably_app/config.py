from pathlib import Path
from typing import List, Literal

from pydantic import AnyUrl, HttpUrl, PostgresDsn, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

__all__ = ["get_settings", "CommonSettings", "Settings"]


class CommonSettings(BaseSettings):
    # Log settings
    LOG_LEVEL: Literal["INFO", "DEBUG", "ERROR", "WARNING"] = "INFO"
    LOG_FORMAT: Literal["plain", "json"] = "plain"
    ACCESS_LOG_LOG_LEVEL: Literal["INFO", "DEBUG", "ERROR", "WARNING"] = "INFO"
    ACCESS_LOG_LOG_FORMAT: Literal["plain", "json"] = "plain"
    ACCESS_LOG_FILE: Path | None = None
    APPLICATION_LOG_FILE: Path | None = None
    APPLICATION_LOG_FILE_LEVEL: Literal[
        "INFO", "DEBUG", "ERROR", "WARNING"
    ] = "DEBUG"
    ACCESS_LOG_STDOUT: bool = True
    APPLICATION_LOG_STDOUT: bool = True

    RELIABLY_DOMAIN: str

    # Database settings
    DATABASE_URL: PostgresDsn
    DATABASE_WITH_SSL: bool = False
    DATABASE_SSL_CLIENT_CERT_FILE: str | None = None
    DATABASE_SSL_CLIENT_KEY_FILE: str | None = None
    DATABASE_SSL_SERVER_CA_FILE: str | None = None
    DATABASE_HOSTADDR: str | None = None

    # Configs of our observability stack
    OTEL_ENABLED: bool = False
    OTEL_EXPORTER_OTLP_ENDPOINT: AnyUrl | None = None
    OTEL_EXPORTER_OTLP_HEADERS: str | None = None
    OTEL_GCP_EXPORTER: bool = False
    OTEL_SERVICE_NAME: str = "reliably"

    ON_PREMISE: bool = False
    ON_PREMISE_ORGANIZATIONS: List[str] = []

    ENABLE_STATIC_SERVING: bool = False
    STATIC_DIRECTORY: Path | None = None
    STATIC_MOUNT_POINT: str = "/"

    DEPLOYMENT_STRATEGY: Literal["gcp", "local", "k8s"] = "local"
    ENVIRONMENT_STORE_STRATEGY: Literal["gcp", "local", "aws"] = "local"

    # Crypto
    CRYPTO_PROVIDER: Literal["gcloud-kms", "cryptography", "none"]
    CRYPTO_GCLOUD_KMS_KEY_NAME: str | None = None
    CRYPTO_CRYPTOGRAPHY_SECRET_KEY: SecretStr | None = None

    BOTS_ENABLED: bool = False

    BOTS_SLACK_ENABLED: bool = False
    BOTS_SLACK_SIGNING_SECRET: str | None = None
    BOTS_SLACK_CLIENT_SECRET: str | None = None
    BOTS_SLACK_SCOPES: List[str] | None = None
    # we can't set | None below because pydantic consider it's a complex field
    # and uses json.loads which believes the client id is then a float instead
    # of a string.
    # https://github.com/pydantic/pydantic-settings/issues/132
    BOTS_SLACK_CLIENT_ID: str = ""


class Settings(CommonSettings):  # type: ignore
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8"
    )

    CLI_RELIABLY_SERVICE_HOST: str | None = None
    CLI_RELIABLY_HOST: str | None = None
    CLI_RELIABLY_VERIFY_TLS: bool | None = None

    SESSION_SECRET_KEY: SecretStr = SecretStr(secret_value="secret")  # nosec

    # OAuth
    OAUTH_GITHUB_ENABLED: bool = False
    OAUTH_GITHUB_CLIENT_ID: str | None = None
    OAUTH_GITHUB_CLIENT_SECRET: SecretStr | None = None

    OAUTH_GOOGLE_ENABLED: bool = False
    OAUTH_GOOGLE_CLIENT_ID: str | None = None
    OAUTH_GOOGLE_CLIENT_SECRET: SecretStr | None = None

    OAUTH_OKTA_ENABLED: bool = False
    OAUTH_OKTA_CLIENT_ID: str | None = None
    OAUTH_OKTA_CLIENT_SECRET: SecretStr | None = None
    OAUTH_OKTA_BASE_URL: HttpUrl | None = None

    # Stripe
    STRIPE_API_KEY: SecretStr | None = None
    STRIPE_WEBHOOK_SECRET: SecretStr | None = None
    TEAM_PLAN_PRICE_ID: str | None = None
    STRIPE_START_PLAN_ID: SecretStr | None = None
    STRIPE_SCALE_PLAN_ID: SecretStr | None = None

    # ActiveCampaign
    ACTIVE_CAMPAIGN_URL: HttpUrl | None = None
    ACTIVE_CAMPAIGN_KEY: SecretStr | None = None
    ACTIVE_CAMPAIGN_NEW_USER_LIST_ID: str = "0"

    # Reliably GCP jobs
    CLOUDRUN_JOB_SA: str | None = None
    PLAN_SCHEDULER_SA: str | None = None
    GCP_LOCATION: str = "europe-west1"
    GCP_PROJECT_ID: str | None = None
    JOB_CONTAINER_IMAGE: str = "reliably/job:latest"

    # feat flags
    FEATURE_LOGIN_EMAIL: bool = False
    FEATURE_CONTAINER_DEPLOYMENT: bool = False
    FEATURE_CLOUD_DEPLOYMENT: bool = True
    FEATURE_K8S_JOB_DEPLOYMENT: bool = False


_current: Settings | None = None


def get_settings(env_file_path: str = ".env") -> Settings:  # pragma: no cover
    """
    Read settings from the default `.env` file or from the process
    environment variables.

    Only load it once, no matter the provided file path on subsequent calls.
    """
    global _current

    if not _current:
        _current = Settings(_env_file=env_file_path)  # type: ignore

    return _current
