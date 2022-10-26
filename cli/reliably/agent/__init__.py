from ..config import Settings
from .plan import schedule_plans

__all__ = ["agent_runner"]


async def agent_runner(settings: Settings) -> None:
    await schedule_plans(settings)
