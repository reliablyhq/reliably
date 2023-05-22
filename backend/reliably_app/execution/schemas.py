from datetime import datetime, timezone
from typing import Any, Dict, List, Literal

import orjson
from pydantic import UUID4, Field, Json, conint, validator

from reliably_app.schemas import BaseSchema

__all__ = ["Execution", "ExecutionCreate", "Executions"]


class ExecutionPendingState(BaseSchema):
    current: Literal["pending"] = "pending"
    plan_id: UUID4 | None
    created_on: datetime = Field(
        default_factory=lambda: datetime.utcnow().replace(tzinfo=timezone.utc)
    )


class ExecutionRunningState(BaseSchema):
    current: Literal["running"] = "running"
    plan_id: UUID4 | None
    started_on: datetime = Field(
        default_factory=lambda: datetime.utcnow().replace(tzinfo=timezone.utc)
    )


class ExecutionFinishedState(BaseSchema):
    current: Literal["finished"] = "finished"
    plan_id: UUID4 | None
    finished_on: datetime = Field(
        default_factory=lambda: datetime.utcnow().replace(tzinfo=timezone.utc)
    )
    status: Literal["interrupted", "aborted", "completed", "failed"] | None
    deviated: bool = False


class ExecutionStateUser(BaseSchema):
    name: str
    id: UUID4


class ExecutionTerminateState(BaseSchema):
    current: Literal["terminate"] = "terminate"
    plan_id: UUID4 | None
    skip_rollbacks: bool = False
    user: ExecutionStateUser | None


class ExecutionPauseState(BaseSchema):
    current: Literal["pause"] = "pause"
    plan_id: UUID4 | None
    duration: conint(ge=0, le=3300, strict=True)  # type: ignore
    user: ExecutionStateUser | None


class ExecutionResumeState(BaseSchema):
    current: Literal["resume"] = "resume"
    plan_id: UUID4 | None
    user: ExecutionStateUser | None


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
    user_state: (
        ExecutionTerminateState
        | ExecutionPauseState
        | ExecutionPendingState
        | ExecutionRunningState
        | ExecutionFinishedState
        | ExecutionResumeState
        | None
    )

    class Config:
        orm_mode = True


class ExecutionCreate(ExecutionBase):
    plan_id: UUID4 | None
    result: Json[Dict[str, Any]]  # type: ignore
    log: str | None


class Executions(BaseSchema):
    count: int
    items: List[Execution]


class ExecutionStateSetter(BaseSchema):
    state: (
        ExecutionTerminateState
        | ExecutionPauseState
        | ExecutionPendingState
        | ExecutionRunningState
        | ExecutionFinishedState
        | ExecutionResumeState
    )


class ExecutionWithoutLogNorJournal(BaseSchema):
    id: UUID4
    org_id: UUID4
    experiment_id: UUID4
    plan_id: UUID4 | None
    created_date: datetime
    user_state: (
        ExecutionTerminateState
        | ExecutionPauseState
        | ExecutionPendingState
        | ExecutionRunningState
        | ExecutionFinishedState
        | ExecutionResumeState
        | None
    )

    class Config:
        orm_mode = True
