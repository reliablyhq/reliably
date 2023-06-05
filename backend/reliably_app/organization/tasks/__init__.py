import logging

from reliably_app.config import get_settings
from reliably_app.organization import models
from reliably_app.organization.tasks import gcp, local

__all__ = ["create_resources"]
logger = logging.getLogger("reliably_app")


async def create_resources(org: models.Organization) -> None:
    settings = get_settings()
    strategy = settings.DEPLOYMENT_STRATEGY

    logger.debug(f"Creating resources with strategy: {strategy}")

    match strategy:
        case "gcp":
            return await gcp.create_cloud_resources(org)
        case "local":
            return await local.create_local_resources(org)
