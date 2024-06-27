from typing import Any, List, Literal

from lueur.rules import iter_resource
from lueur.serializer import serialize
from pydantic import UUID4

from reliably_app.environment.schemas import Environment
from reliably_app.snapshot.schemas import Snapshot, SnapshotBase
from reliably_app.snapshot.tasks.snapshot_gcp import (
    generate_snapshot as generate_gcp_snapshot,
)

__all__ = ["generate_snapshot", "query_snapshot"]


async def generate_snapshot(
    target: Literal["gcp", "aws", "k8s"],
    environment: Environment,
    org_id: UUID4,
    user_id: UUID4,
    agent_id: UUID4 | None = None,
) -> SnapshotBase | None:
    match target:
        case "gcp":
            disco = await generate_gcp_snapshot(environment)
        case _:
            pass

    if not disco:
        return None

    return SnapshotBase(
        org_id=org_id, user_id=user_id, agent_id=agent_id, snapshot=disco
    )


def query_snapshot(snapshot: Snapshot, path: str) -> List[Any]:
    serialized = serialize(snapshot.snapshot)
    return list(m.value for m in iter_resource(serialized, path))
