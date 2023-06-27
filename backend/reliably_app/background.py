import asyncio
import logging

from fastapi import FastAPI

from reliably_app.config import Settings
from reliably_app.job.tasks import process_jobs
from reliably_app.onpremise import initialize_on_premise
from reliably_app.organization.tasks.usage import reset_resources_usage

__all__ = ["run_background_tasks"]
logger = logging.getLogger("reliably_app")
event = asyncio.Event()
tasks: set[asyncio.Task] = set()


def run_background_tasks(app: FastAPI, settings: Settings) -> None:
    @app.on_event("shutdown")
    async def stop_all() -> None:
        logger.info("Terminating background tasks")
        event.set()
        tasks.clear()

    @app.on_event("startup")
    async def start_all() -> None:
        logger.info("Starting background tasks")

        if settings.ON_PREMISE:
            tasks.add(asyncio.create_task(initialize_on_premise(settings)))
            tasks.add(asyncio.create_task(process_jobs(event)))
        else:
            tasks.add(asyncio.create_task(reset_resources_usage(event)))
