from datetime import datetime
from typing import Any, Dict, List, Literal, Tuple

from pydantic import UUID4

from app.schemas import BaseSchema

__all__ = ["ExecutionBreakdownSeries"]


class ExperimentExecutionsDurationBreakdownItem(BaseSchema):  # noqa
    name: str
    data: List[float | None]
    kind: Literal["action", "probe"]
    loc: Literal["ssh-before", "ssh-after", "ssh-during", "method", "rollback"]
    stack: str | None
    status: List[str | None]
    tolerance_met: List[bool | None]


class ExperimentExecutionsDurationCollatedItem(BaseSchema):
    name: str
    data: List[float | None]
    stack: str | None


class ExperimentContributionsPerOrg(BaseSchema):
    data: List[int]


class ExecutionBreakdownSeries(BaseSchema):  # noqa
    labels: List[UUID4 | str]
    datasets: List[
        ExperimentExecutionsDurationBreakdownItem
        | ExperimentExecutionsDurationCollatedItem
        | ExperimentContributionsPerOrg
    ]


class ExperimentlExecutionsDistPerOrg(BaseSchema):
    data: Dict[str, Any]


class ExecutionsContributionOrgDistribution(BaseSchema):
    c: Dict[str, str]
    t: str | None
    x: List[Tuple[str, datetime]]


class ExecutionsContributionsOrgDistribution(BaseSchema):
    experiments: Dict[UUID4, ExecutionsContributionOrgDistribution]


# select experiment_id, jsonb_build_object('id', id, 'ts', dt),
# probe -> 'activity' ->> 'name', probe ->> 'duration'
# from (select experiment_id, id, result ->> 'start' as dt,
# jsonb_path_query(result, '$.steady_states.**.probes[*]') as probe from
# executions limit 3) as probes;
