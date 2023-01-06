from datetime import datetime
from enum import Enum
from typing import List, Literal

from pydantic import UUID4

from app.schemas import BaseSchema

__all__ = ["Plan", "PlanCreate", "Plans", "PlanStatus", "PlanNewStatus"]


class PlanStatus(str, Enum):
    creating = "creating"
    created = "created"
    deleted = "deleted"
    deleting = "deleting"
    creation_error = "creation error"
    deletion_error = "deletion error"
    running = "running"
    running_error = "error"
    completed = "completed"
    iteration_completed = "iteration completed"


class PlanGitHubEnvironment(BaseSchema):
    provider: Literal["github"] = "github"
    name: str


class PlanGCPEnvironment(BaseSchema):
    provider: Literal["gcp"] = "gcp"


class PlanReliablyEnvironment(BaseSchema):
    provider: Literal["reliably_cloud"] = "reliably_cloud"
    id: UUID4


class PlanDeployment(BaseSchema):
    deployment_id: UUID4

    class Config:
        orm_mode = True


class PlanScheduleBase(BaseSchema):
    via_agent: bool = False


class PlanScheduleNow(PlanScheduleBase):
    type: Literal["now"] = "now"


class PlanScheduleCron(PlanScheduleBase):
    type: Literal["cron"] = "cron"
    pattern: str


class PlanBase(BaseSchema):  # pragma: no cover
    environment: PlanGitHubEnvironment | PlanReliablyEnvironment | PlanGCPEnvironment | None  # noqa
    deployment: PlanDeployment
    schedule: PlanScheduleNow | PlanScheduleCron
    experiments: List[UUID4]

    class Config:
        smart_union = True


class Plan(BaseSchema):
    id: UUID4
    created_date: datetime
    definition: PlanBase
    ref: str
    status: PlanStatus
    error: str | None

    class Config:
        orm_mode = True


class PlanCreate(PlanBase):
    pass


class Plans(BaseSchema):
    count: int
    items: List[Plan]


class PlanNewStatus(BaseSchema):
    status: PlanStatus
    error: str | None
