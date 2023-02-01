from datetime import datetime
from typing import List, Literal

from pydantic import UUID4

from app import environment
from app.schemas import BaseSchema

__all__ = [
    "Integration",
    "IntegrationCreate",
    "Integrations",
    "IntegrationFull",
]


class IntegrationBase(BaseSchema):
    name: str
    provider: Literal["opentelemetry", "slack"]
    vendor: Literal["dynatrace", "honeycomb", "gcp", "slack"] | None


class Integration(IntegrationBase):
    id: UUID4
    org_id: UUID4
    created_date: datetime
    environment_id: UUID4

    class Config:
        orm_mode = True


class IntegrationFull(IntegrationBase):
    id: UUID4
    environment: environment.schemas.Environment

    class Config:
        orm_mode = True


class IntegrationCreate(IntegrationBase):
    environment: environment.schemas.EnvironmentCreate


class Integrations(BaseSchema):
    count: int
    items: List[Integration]
