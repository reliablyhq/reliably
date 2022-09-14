from app import deployment

from .. import schemas

__all__ = ["execute_plan"]


async def execute_plan(
    plan: schemas.Plan, dep: deployment.schemas.Deployment
) -> None:  # noqa
    pass
