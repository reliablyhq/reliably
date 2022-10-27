import anyio
import trio
from anyio.streams.memory import (
    MemoryObjectReceiveStream,
    MemoryObjectSendStream,
)

from reliably.client import reliably_client
from reliably.config import Settings
from reliably.log import logger
from reliably.oltp import oltp_span

from ..types import Plan
from .providers.github import schedule_plan as gh_schedule_plan

__all__ = ["fetch_plans", "process_plans"]


async def process_plans(
    settings: Settings, stream: MemoryObjectReceiveStream
) -> None:
    async with anyio.create_task_group() as tg:
        async with stream:
            async for plan in stream:
                if plan.definition.environment.provider == "github":
                    tg.start_soon(gh_schedule_plan, plan, settings)


async def fetch_plans(
    settings: Settings, stream: MemoryObjectSendStream
) -> None:
    async with anyio.create_task_group() as tg:
        while True:
            tg.start_soon(fetch_next_schedulable_plan, settings, stream)
            await trio.sleep(settings.plan.fetch_frequency)


###############################################################################
# Private
###############################################################################
def get_enabled_providers(settings: Settings) -> list[str]:
    enabled = []

    if settings.plan.providers.github.enabled:
        enabled.append("github")

    return enabled


async def fetch_next_schedulable_plan(
    settings: Settings, stream: MemoryObjectSendStream
) -> None:
    providers = get_enabled_providers(settings)

    for provider in providers:
        with oltp_span(
            "fetch-next-plan",
            settings=settings,
            attrs={"deployment_type": provider},
        ):
            async with reliably_client() as client:
                logger.debug(
                    f"Looking for next plan to schedule on '{provider}'"
                )
                r = await client.get(
                    "/plans/schedulables/next",
                    params={"deployment_type": provider},
                )
                plan = r.json()
                if plan is None:
                    logger.info(f"No plans to schedule on '{provider}'")
                    return

                plan = Plan.parse_obj(plan)
                await stream.send(plan)
