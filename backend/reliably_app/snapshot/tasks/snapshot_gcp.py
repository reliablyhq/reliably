import msgspec
from google.oauth2._service_account_async import Credentials
from lueur.models import Discovery
from lueur.platform.gcp import explore

from reliably_app.environment.schemas import Environment

__all__ = ["generate_snapshot"]


async def generate_snapshot(environment: Environment) -> Discovery | None:
    envvars = environment.envvars
    project_id = envvars.get("LUEUR_GOOGLE_PROJECT")
    if not project_id:
        return None

    region = envvars.get("LUEUR_GOOGLE_REGION")
    if not region:
        return None

    secrets = environment.secrets
    sa = secrets.get("LUEUR_GOOGLE_CREDENTIALS")
    if not sa:
        return None

    creds = msgspec.json.decode(sa)

    credentials = Credentials.from_service_account_info(
        creds,
        scopes=[
            "https://www.googleapis.com/auth/cloud-platform",
            "https://www.googleapis.com/auth/cloud-platform.read-only",
            "https://www.googleapis.com/auth/monitoring.read",
            "https://www.googleapis.com/auth/logging.read",
            "https://www.googleapis.com/auth/ndev.clouddns.readonly",
        ],
    )

    return await explore(project_id, region, creds=credentials)
