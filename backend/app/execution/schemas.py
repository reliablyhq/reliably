from datetime import datetime
from typing import Any, Dict, List, Literal

import orjson
from pydantic import UUID4, Json, conint, validator

from app.schemas import BaseSchema

__all__ = ["Execution", "ExecutionCreate", "Executions"]


class ExecutionTerminateState(BaseSchema):
    current: Literal["terminate"] = "terminate"
    skip_rollbacks: bool = False


class ExecutionPauseState(BaseSchema):
    current: Literal["pause"] = "pause"
    duration: conint(ge=0, le=3300, strict=True)  # type: ignore


class ExecutionResumeState(BaseSchema):
    current: Literal["resume"] = "resume"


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
    user_state: ExecutionTerminateState | ExecutionPauseState | ExecutionResumeState | None  # noqa

    class Config:
        orm_mode = True


class ExecutionCreate(ExecutionBase):
    plan_id: UUID4 | None
    result: Json[Dict[str, Any]]  # type: ignore
    log: str | None


class Executions(BaseSchema):
    count: int
    items: List[Execution]
