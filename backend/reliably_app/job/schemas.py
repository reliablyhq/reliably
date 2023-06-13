from datetime import datetime
from typing import List, Literal

from pydantic import UUID4

from reliably_app.schemas import BaseSchema

__all__ = [
    "Job",
    "JobPlan",
    "JobCreate",
    "Jobs",
]


class JobPlan(BaseSchema):
    type: Literal["plan"] = "plan"
    plan_id: UUID4


class JobCreate(BaseSchema):
    user_id: UUID4
    pattern: str
    next_run_date: datetime | None
    definition: JobPlan


class Job(JobCreate):
    id: UUID4
    org_id: UUID4
    claimed: bool
    created_date: datetime

    class Config:
        orm_mode = True


class Jobs(BaseSchema):
    count: int
    items: List[Job]
