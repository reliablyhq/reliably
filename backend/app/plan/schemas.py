from datetime import datetime
from typing import Literal, List

from pydantic import UUID4

from app.schemas import BaseSchema

__all__ = ["Plan", "PlanCreate", "Plans"]


class PlanGitHubEnvironment(BaseSchema):
    provider: Literal["github"] = "github"
    name: str


class PlanDeployment(BaseSchema):
    deployment_id: UUID4

    class Config:
        orm_mode = True


class PlanScheduleNow(BaseSchema):
    type: Literal["now"] = "now"


class PlanScheduleCron(BaseSchema):
    type: Literal["cron"] = "cron"
    pattern: str


class PlanBase(BaseSchema):  # pragma: no cover
    environment: PlanGitHubEnvironment
    deployment: PlanDeployment
    schedule: PlanScheduleNow | PlanScheduleCron


class Plan(BaseSchema):
    id: UUID4
    created_date: datetime
    definition: PlanBase

    class Config:
        orm_mode = True


class PlanCreate(PlanBase):
    pass


class Plans(BaseSchema):
    count: int
    items: List[Plan]
