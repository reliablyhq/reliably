from reliably_app.environment import schemas

__all__ = ["store_environment_secrets", "delete_environment_secrets"]


async def store_environment_secrets(environment: schemas.Environment) -> None:
    pass


async def delete_environment_secrets(environment: schemas.Environment) -> None:
    pass
