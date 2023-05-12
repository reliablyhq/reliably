import logging

from app.config import get_settings

from .. import schemas
from . import aws, gcp, local

__all__ = ["store_environment_secrets", "delete_environment_secrets"]
logger = logging.getLogger()


async def store_environment_secrets(environment: schemas.Environment) -> None:
    settings = get_settings()
    strategy = settings.ENVIRONMENT_STORE_STRATEGY

    logger.debug(f"Storing secret with strategy: {strategy}")

    match strategy:
        case "gcp":
            return await gcp.store_environment_secrets(environment)
        case "local":
            return await local.store_environment_secrets(environment)
        case "aws":
            return await aws.store_environment_secrets(environment)


async def delete_environment_secrets(environment: schemas.Environment) -> None:
    settings = get_settings()
    strategy = settings.ENVIRONMENT_STORE_STRATEGY

    logger.debug(f"Deleting stored secret with strategy: {strategy}")

    match strategy:
        case "gcp":
            return await gcp.delete_environment_secrets(environment)
        case "local":
            return await local.delete_environment_secrets(environment)
        case "aws":
            return await aws.delete_environment_secrets(environment)
