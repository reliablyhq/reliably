from authlib.integrations.starlette_client import OAuth

from reliably_app.config import Settings
from reliably_app.login import tasks  # noqa
from reliably_app.login.providers.github import GitHub
from reliably_app.login.providers.google import Google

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

    oauth.register(
        name="google",
        overwrite=True,
        client_id=settings.OAUTH_GOOGLE_CLIENT_ID,
        client_secret=settings.OAUTH_GOOGLE_CLIENT_SECRET,
        **Google.OAUTH_CONFIG,  # type: ignore
    )
