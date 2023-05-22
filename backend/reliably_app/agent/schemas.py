from datetime import datetime
from typing import List

from pydantic import UUID4

from reliably_app.schemas import BaseSchema

__all__ = [
    "Agent",
    "AgentCreate",
    "Agents",
    "AgentState",
]


class AgentBase(BaseSchema):  # pragma: no cover
    user_id: UUID4
    token_id: UUID4


class AgentState(BaseSchema):
    status: str
    scheduled_plans: int = 0
    received_time: datetime | None


class Agent(AgentBase):
    id: UUID4
    org_id: UUID4
    created_date: datetime
    state: AgentState | None

    class Config:
        orm_mode = True


class AgentCreate(AgentBase):
    sub: str


class Agents(BaseSchema):
    count: int
    items: List[Agent]
