from datetime import datetime
from typing import Any, List, Literal

from pydantic import UUID4, ConfigDict, ValidationInfo, field_validator

from reliably_app.schemas import BaseSchema

__all__ = [
    "SnaphotResource",
    "SnaphotResourceMeta",
    "SnapshotResourceItem",
    "SnapshotState",
    "Snapshot",
    "SnapshotCreate",
    "Snapshots",
]


class SnapshotResourceItem(BaseSchema):
    argument_name: str | None = None
    type: Literal[
        "string", "number", "integer", "float", "boolean", "object"
    ] = "string"
    value: Any

    @field_validator("value")
    @classmethod
    def ensure_value_is_properly_typed(  # type: ignore
        cls, v: Any, info: ValidationInfo, **kwargs
    ) -> Any:
        value_type = info.data.get("type")
        match value_type:  # noqa
            case "string":
                if not isinstance(v, str):
                    raise ValueError("value should be a string")
            case "integer":
                if not isinstance(v, int):
                    raise ValueError("value should be an integer")
            case "number":
                if not isinstance(v, float):
                    raise ValueError("value should be a number")
            case "float":
                if not isinstance(v, float):
                    raise ValueError("value should be a float")
            case "boolean":
                if not isinstance(v, bool):
                    raise ValueError("value should be a boolean")
            case "object":
                if not (
                    v is None or isinstance(v, dict) or isinstance(v, list)
                ):
                    raise ValueError("value should be an object")
            case _:
                raise ValueError(f"unknown value type: {value_type}")
        return v


class ModuleScope(BaseSchema):
    mod: str
    func: str


class SnaphotResourceMeta(BaseSchema):
    ref: str
    type: str
    name: str
    scopes: List[ModuleScope] | None = None


class SnaphotResource(BaseSchema):
    meta: SnaphotResourceMeta
    spec: List[SnapshotResourceItem]


class SnapshotState(BaseSchema):
    provider: str
    collect_start_date: datetime
    collect_end_date: datetime
    collect_duration: float
    resources: List[SnaphotResource]


class SnapshotCreate(BaseSchema):
    agent_id: UUID4 | None = None
    snapshot: SnapshotState


class Snapshot(BaseSchema):
    model_config = ConfigDict(from_attributes=True)

    id: UUID4
    org_id: UUID4
    agent_id: UUID4 | None = None
    user_id: UUID4
    created_date: datetime
    snapshot: SnapshotState

    @field_validator("snapshot", mode="before")
    @classmethod
    def ensure_json_string(cls, v, **kwargs) -> SnapshotState:  # type: ignore
        if isinstance(v, dict):
            v = SnapshotState.model_validate(v)
        return v


class Snapshots(BaseSchema):
    count: int
    items: List[Snapshot]
