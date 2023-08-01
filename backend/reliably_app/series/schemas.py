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
    root: List[OrgExecutionCalendarDay]

    def __iter__(self) -> Iterator[OrgExecutionCalendarDay]:  # type: ignore
        return iter(self.root)

    def __getitem__(self, item: int) -> OrgExecutionCalendarDay:
        return self.root[item]


class ExperimentScoreTrend(BaseSchema):
    score: float | None = None
    trend: List[tuple[UUID4, str, float]]


# select experiment_id, jsonb_build_object('id', id, 'ts', dt),
# probe -> 'activity' ->> 'name', probe ->> 'duration'
# from (select experiment_id, id, result ->> 'start' as dt,
# jsonb_path_query(result, '$.steady_states.**.probes[*]') as probe from
# executions limit 3) as probes;
