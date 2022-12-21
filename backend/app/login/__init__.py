from authlib.integrations.starlette_client import OAuth

from app.config import Settings

from .providers.github import GitHub

__all__ = ["oauth", "register_oauth_providers"]

oauth = OAuth()


def register_oauth_providers(settings: Settings) -> None:
    oauth.register(
        name="github",
        overwrite=True,
        client_id=settings.OAUTH_GITHUB_CLIENT_ID,
        client_secret=settings.OAUTH_GITHUB_CLIENT_SECRET,
        **GitHub.OAUTH_CONFIG,  # type: ignore
    )
