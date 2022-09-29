from typing import Any, Dict, cast

from starlette.requests import Request

from app import experiment
from app.database import SessionLocal

from .. import errors, schemas

__all__ = ["get_experiment", "get_experiment_direct_url"]


async def get_experiment(plan: schemas.Plan) -> Dict[str, Any]:  # noqa
    exp_id = plan.definition.experiments[0]

    async with SessionLocal() as db:
        x = await experiment.crud.get_experiment(db, exp_id)
        if not x:
            raise errors.PlanFailedError(
                str(plan.id), f"Experiment {exp_id} could not be found"
            )

        return cast(Dict, x.definition)


def get_experiment_direct_url(
    plan: schemas.Plan, org_id: str, request: Request
) -> str:
    exp_id = plan.definition.experiments[0]
    return request.url_for(
        "get_raw_experiment", exp_id=str(exp_id), org_id=org_id
    )
