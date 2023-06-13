import uuid
from datetime import datetime, timezone

import pytest
from faker import Faker

from reliably_app import organization
from reliably_app.job import crud, schemas
from reliably_app.database import SessionLocal


@pytest.mark.anyio
async def test_create_jobs(stack_ready):
    org_id = uuid.uuid4()
    async with SessionLocal() as db:
        job = await crud.create_job(
            db,
            org_id,
            schemas.JobCreate(
                definition=schemas.JobPlan(
                    type="plan",
                    plan_id=uuid.uuid4()
                )
            )
        )

        assert job is not None


@pytest.mark.anyio
async def test_claim_job(stack_ready):
    org_id = uuid.uuid4()
    async with SessionLocal() as db:
        job = await crud.create_job(
            db,
            org_id,
            schemas.JobCreate(
                definition=schemas.JobPlan(
                    type="plan",
                    plan_id=uuid.uuid4()
                )
            )
        )

        assert job is not None

    job_id = await crud.claim_next_job(org_id)
   
    assert job_id is not None
    assert str(job_id) == str(job.id)
