import asyncio
import logging
from typing import Callable, Coroutine

from fastapi import FastAPI

from reliably_app.config import Settings
from reliably_app.job.tasks import process_jobs
from reliably_app.onpremise import initialize_on_premise
from reliably_app.organization.tasks.usage import reset_resources_usage

__all__ = [
    "run_background_tasks",
    "add_background_async_task",
    "add_background_task",
]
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


def add_background_async_task(
    coro: Coroutine, /, name: str | None = None
) -> None:
    task = asyncio.create_task(coro, name=name)
    task.add_done_callback(supervise_task)
    tasks.add(task)


def add_background_task(f: Callable, /, **kwargs) -> None:  # type: ignore
    coro = asyncio.to_thread(f, **kwargs)
    add_background_async_task(coro)


def supervise_task(task: asyncio.Task) -> None:
    # we cleanup here to prevent memory leaks
    task.remove_done_callback(supervise_task)
    try:
        tasks.remove(task)
    except KeyError:
        pass

    if task.done() or task.exception():
        try:
            r = task.result()
            logger.debug(f"Task '{task.get_name()}' completed normally: {r}")
        except asyncio.CancelledError:
            logger.debug(
                f"Task '{task.get_name()}' was cancelled before/while running"
            )
        except Exception:
            logger.debug(f"Task '{task.get_name()}' failed", exc_info=True)
