from datetime import datetime
from typing import Any, List, Literal

from pydantic import UUID4, ConfigDict, FieldValidationInfo, field_validator

from reliably_app.schemas import BaseSchema

__all__ = [
    "SnaphotService",
    "SnapshotServiceItem",
    "SnapshotState",
    "Snapshot",
    "SnapshotCreate",
    "Snapshots",
]


class SnapshotServiceItem(BaseSchema):
    name: str
    argument_name: str | None = None
    type: Literal["string", "int", "float", "mapping", "list"] = "string"
    value: Any

    @field_validator("value")
    @classmethod
    def ensure_value_is_properly_typed(  # type: ignore
        cls, v: Any, info: FieldValidationInfo, **kwargs
    ) -> Any:
        value_type = info.data.get("type")
        match value_type:  # noqa
            case "string":
                if not isinstance(v, str):
                    raise TypeError("value should be a string")
            case "int":
                if not isinstance(v, int):
                    raise TypeError("value should be an integer")
            case "float":
                if not isinstance(v, float):
                    raise TypeError("value should be a float")
            case "mapping":
                if not isinstance(v, dict):
                    raise TypeError("value should be a mapping")
            case "list":
                if not isinstance(v, list):
                    raise TypeError("value should be a sequence")
            case _:
                raise ValueError(f"unknown value type: {value_type}")
        return v


class SnaphotService(BaseSchema):
    service: str
    data: List[SnapshotServiceItem]


class SnapshotState(BaseSchema):
    provider: str
    collect_start_date: datetime
    collect_end_date: datetime
    collect_duration: float
    services: List[SnaphotService]


class SnapshotCreate(BaseSchema):
    agent_id: UUID4
    snapshot: SnapshotState


class Snapshot(BaseSchema):
    model_config = ConfigDict(from_attributes=True)

    id: UUID4
    org_id: UUID4
    agent_id: UUID4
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
