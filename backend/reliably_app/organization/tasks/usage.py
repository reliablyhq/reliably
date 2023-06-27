import asyncio
import logging
from datetime import datetime, timedelta, timezone

from reliably_app import billing, organization
from reliably_app.database import SessionLocal

logger = logging.getLogger("reliably_app")

__all__ = ["reset_resources_usage"]


async def reset_resources_usage(event: asyncio.Event) -> None:
    while not event.is_set():
        a_month_ago = datetime.now().astimezone(tz=timezone.utc) - timedelta(
            days=30
        )
        logger.debug(f"Checking resource usage since {a_month_ago.isoformat()}")

        try:
            async with SessionLocal() as db:
                billing_plans = (
                    await billing.crud.get_organizations_with_an_active_plan(db)
                )  # noqa

                for bp in billing_plans:
                    org = await organization.crud.get_org(db, str(bp.org_id))
                    if not org:
                        logger.warning(
                            f"Org {bp.org_id} doesn't exist but still has a "
                            f"plan for it {bp.id}"
                        )
                        continue

                    d = org.reset_date
                    if d is None:
                        org.consumed_minutes = 0  # type: ignore
                        org.reset_date = datetime.now().astimezone(
                            tz=timezone.utc
                        )  # type: ignore  # noqa

                    elif d <= a_month_ago:
                        org.consumed_minutes = 0  # type: ignore
                        org.reset_date = datetime.now().astimezone(
                            tz=timezone.utc
                        )  # type: ignore  # noqa
                        logger.debug(f"Resetting plan {bp.id} for org {org.id}")

                await db.commit()
        finally:
            await asyncio.sleep(86400)
