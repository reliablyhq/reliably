import anyio
import trio

from reliably.client import reliably_client
from reliably.config import Settings
from reliably.log import logger
from reliably.oltp import oltp_span

__all__ = ["fetch_next_schedulable_plan"]


def get_enabled_providers(settings: Settings) -> list[str]:
    enabled = []

    if settings.plan.providers.github.enabled:
        enabled.append("github")

    return enabled


async def fetch_next_schedulable_plan(settings: Settings) -> None:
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
                if not plan:
                    logger.info(f"No plans to schedule on '{provider}'")
                    pass


async def schedule_plans(settings: Settings) -> None:
    async with anyio.create_task_group() as tg:
        while True:
            tg.start_soon(fetch_next_schedulable_plan, settings)
            await trio.sleep(settings.plan.fetch_frequency)
