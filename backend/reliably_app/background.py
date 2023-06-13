import asyncio
import logging

from fastapi import FastAPI

from reliably_app.job.tasks import process_jobs

__all__ = ["run_background_tasks"]
logger = logging.getLogger("reliably_app")
event = asyncio.Event()
tasks: set[asyncio.Task] = set()


def run_background_tasks(app: FastAPI) -> None:
    @app.on_event("shutdown")
    async def stop_all() -> None:
        logger.info("Terminating background tasks")
        event.set()
        tasks.clear()

    @app.on_event("startup")
    async def start_all() -> None:
        logger.info("Starting background tasks")
        t = asyncio.create_task(process_jobs(event))
        tasks.add(t)
