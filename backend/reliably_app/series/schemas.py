from datetime import datetime
from typing import Any, Dict, Iterator, List, Literal, Tuple

from pydantic import UUID4, RootModel

from reliably_app.schemas import BaseSchema

__all__ = ["ExecutionBreakdownSeries"]


class ExperimentExecutionsDurationBreakdownItem(BaseSchema):  # noqa
    name: str
    data: List[float | None]
    kind: Literal["action", "probe"]
    loc: Literal["ssh-before", "ssh-after", "ssh-during", "method", "rollback"]
    stack: str | None = None
    status: List[str | None]
    tolerance_met: List[bool | None]


class ExperimentExecutionsDurationCollatedItem(BaseSchema):
    name: str
    data: List[float | None]
    stack: str | None = None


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
    t: str | None = None
    x: List[Tuple[str, datetime]]


class ExecutionsContributionsOrgDistribution(BaseSchema):
    experiments: Dict[UUID4, ExecutionsContributionOrgDistribution]


class OrgExecutionCalendarDay(BaseSchema):
    deviated: int = 0
    failed: int = 0
    completed: int = 0
    interrupted: int = 0
    aborted: int = 0
    total: int = 0


class OrgExecutionCalendar(RootModel):
    root: Dict[str, OrgExecutionCalendarDay]

    def __iter__(self) -> Iterator[str]:  # type: ignore
        return iter(self.root.keys())


class ExperimentScoreTrend(BaseSchema):
    score: float | None = None
    trend: List[tuple[UUID4, str, float]]


class ExecutionMetricsUserDistribution(BaseSchema):
    user_id: UUID4
    username: str
    per_day: int = 0
    per_week: int = 0
    per_month: int = 0


class ExecutionMetricsExecDistribution(BaseSchema):
    execution_id: UUID4
    title: str
    per_day: int = 0
    per_week: int = 0
    per_month: int = 0


class ExecutionMetricsDistribution(BaseSchema):
    per_user: List[ExecutionMetricsUserDistribution]
    per_execution: List[ExecutionMetricsExecDistribution]


class ExecutionMetrics(BaseSchema):
    distributions: ExecutionMetricsDistribution


# select experiment_id, jsonb_build_object('id', id, 'ts', dt),
# probe -> 'activity' ->> 'name', probe ->> 'duration'
# from (select experiment_id, id, result ->> 'start' as dt,
# jsonb_path_query(result, '$.steady_states.**.probes[*]') as probe from
# executions limit 3) as probes;
