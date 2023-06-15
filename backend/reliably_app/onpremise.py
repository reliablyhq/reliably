import logging
from typing import List

from reliably_app import billing, organization, series
from reliably_app.config import Settings
from reliably_app.database import SessionLocal

__all__ = ["initialize_on_premise"]
logger = logging.getLogger("reliably_app")


async def initialize_on_premise(settings: Settings) -> None:
    default_orgs = settings.ON_PREMISE_ORGANIZATIONS
    if not default_orgs:
        raise ValueError(
            "you must specify at least one organization in your settings "
            "using the ON_PREMISE_ORGANIZATIONS key"
        )

    await create_default_organizations(default_orgs)


async def create_default_organizations(org_names: List[str]) -> None:
    for org_name in org_names:
        async with SessionLocal() as db:
            if (
                await organization.crud.has_name_been_already_taken(
                    db, org_name
                )
                is False
            ):
                logger.debug(f"Creating organization '{org_name}'")
                org = await organization.crud.create_org(
                    db, organization.schemas.OrganizationCreate(name=org_name)
                )

                billing_plan = billing.schemas.BillingPlanCreate(
                    org_id=org.id,  # type: ignore
                    active=True,
                    definition=billing.schemas.BillingPlanDefinition(
                        name="onpremise",
                        limits=billing.schemas.BillingOnPremisePlanLimits(),
                    ),
                )

                async with SessionLocal() as db:
                    await billing.crud.create_plan(db, billing_plan)

                async with SessionLocal() as db:
                    await series.crud.org.initialize_org_series(
                        org.id  # type: ignore
                    )
