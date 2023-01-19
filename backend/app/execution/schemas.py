from datetime import datetime
from enum import Enum, unique
from typing import Any, Dict, List

import orjson
from pydantic import UUID4, Json, validator

from app.schemas import BaseSchema

__all__ = ["Execution", "ExecutionCreate", "Executions", "ExecutionUserState"]


@unique
class ExecutionState(str, Enum):
    create = "create"
    terminate = "terminate"
    pause = "pause"
    resume = "resume"
    delete = "delete"


class ExecutionBase(BaseSchema):  # pragma: no cover
    result: Json[Dict[str, Any]]  # type: ignore

    @validator("result", pre=True)
    def ensure_json_string(cls, v, **kwargs) -> Json:  # type: ignore
        if isinstance(v, dict):
            v = orjson.dumps(v)
        return v


class Execution(ExecutionBase):
    id: UUID4
    org_id: UUID4
    experiment_id: UUID4
    plan_id: UUID4 | None
    created_date: datetime
    state: ExecutionState | None

    class Config:
        orm_mode = True


class ExecutionCreate(ExecutionBase):
    plan_id: UUID4 | None
    result: Json[Dict[str, Any]]  # type: ignore
    log: str | None


class Executions(BaseSchema):
    count: int
    items: List[Execution]


class ExecutionUserState(BaseSchema):
    state: ExecutionState
