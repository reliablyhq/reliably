from reliably.agent.types import Plan
from reliably.config import Settings
from reliably.log import logger
from reliably.oltp import oltp_span

from . import fetch_deployment

__all__ = ["schedule_plan"]


async def schedule_plan(plan: Plan, settings: Settings) -> None:
    with oltp_span(
        "schedule-plan",
        settings=settings,
        attrs={"plan_id": str(plan.id), "deployment_type": "github"},
    ):
        logger.info(f"Schedule plan {plan.id} on GitHub")
        _ = await fetch_deployment(plan, settings)
