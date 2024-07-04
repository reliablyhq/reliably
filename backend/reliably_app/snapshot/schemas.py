from datetime import datetime, timezone
from typing import List

from lueur.models import Discovery
from pydantic import UUID4, ConfigDict

from reliably_app.schemas import BaseSchema

__all__ = [
    "SnapshotBase",
    "Snapshot",
    "SnapshotCreate",
    "Snapshots",
    "SnapshotSummaries",
]


def now() -> datetime:
    return datetime.now().astimezone(timezone.utc)


class SnapshotBase(BaseSchema):
    org_id: UUID4
    user_id: UUID4
    agent_id: UUID4 | None = None
    snapshot: Discovery


class Snapshot(SnapshotBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID4
    created_date: datetime


class SnapshotSummary(SnapshotBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID4
    created_date: datetime


class SnapshotCreate(BaseSchema):
    integration_id: UUID4
    agent_id: UUID4 | None = None


class Snapshots(BaseSchema):
    count: int
    items: List[Snapshot]


class SnapshotSummaries(BaseSchema):
    count: int
    items: List[SnapshotSummary]
