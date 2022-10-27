import anyio

from ..config import Settings
from .plan import fetch_plans, process_plans

__all__ = ["agent_runner"]


async def agent_runner(settings: Settings) -> None:
    fetch_stream, process_stream = anyio.create_memory_object_stream()

    async with anyio.create_task_group() as tg:
        tg.start_soon(process_plans, settings, process_stream)
        tg.start_soon(fetch_plans, settings, fetch_stream)
